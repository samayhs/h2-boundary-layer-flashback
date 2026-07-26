#!/usr/bin/env python3
"""DNN chemistry surrogate vs Cantera CVODE: accuracy + wall-clock speedup.

Benchmarks the DeepFlame DNN chemistry model (AIS-Square DF-ODENet, H2/
Burke2012) against Cantera's stiff-ODE integration on physically-real flame
states. This is the chemistry substep in isolation -- exactly what the DNN
replaces in the CFD solver -- which is how the DNN-chemistry literature
reports speedup, and lets us sweep batch size (cell count) to show the
scaling that matters (GPU wins grow with problem size).

Runs the SAME code locally (CPU, for validation) and on Colab (GPU). On a
CUDA device it reports GPU-DNN vs CPU-CVODE (the headline comparison);
on CPU it reports CPU-DNN vs CPU-CVODE.

Files needed alongside this script (from the DeepFlame pytorch example):
  DNN_model.pt          (AIS-Square DF-ODENet H2 model)
  Burke2012_s9r23.yaml  (its mechanism, 9 species)

Usage:  python3 benchmark_dnn_vs_cvode.py
"""
import time

import numpy as np
import torch
import cantera as ct

# ------------------------------------------------------------------ config
MODEL = "DNN_model.pt"
MECH = "Burke2012_s9r23.yaml"
LAMBDA = 0.1              # Box-Cox exponent (matches inference.py)
DELTA_T = 1e-6           # inferenceDeltaTime (s)
FROZEN_T = 510.0         # frozenTemperature (K): below this, no reaction
TU, P0 = 300.0, ct.one_atm
BATCHES = [100, 1000, 10000, 100000, 1000000]
DEVICE = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"device: {DEVICE}  ({torch.cuda.get_device_name(0) if DEVICE.type=='cuda' else 'CPU'})")

gas = ct.Solution(MECH)
NS = gas.n_species                     # 9 (H,H2,O,OH,H2O,O2,HO2,H2O2,N2)
print(f"mechanism {MECH}: {NS} species {gas.species_names}")


# ------------------------------------------------------------------ model
class NN_MLP(torch.nn.Module):
    def __init__(self, layer_info):
        super().__init__()
        self.net = torch.nn.Sequential()
        n = len(layer_info) - 1
        for i in range(n - 1):
            self.net.add_module(f"linear_layer_{i}", torch.nn.Linear(layer_info[i], layer_info[i + 1]))
            self.net.add_module(f"gelu_layer_{i}", torch.nn.GELU())
        self.net.add_module(f"linear_layer_{n-1}", torch.nn.Linear(layer_info[n - 1], layer_info[n]))

    def forward(self, x):
        return self.net(x)


# weights_only=False: the checkpoint stores numpy normalization arrays;
# the model is the trusted AIS-Square/DeepFlame DF-ODENet checkpoint.
try:
    sd = torch.load(MODEL, map_location="cpu", weights_only=False)
except TypeError:               # older torch (<2.0) has no weights_only kwarg
    sd = torch.load(MODEL, map_location="cpu")
Xmu = torch.tensor(sd["data_in_mean"]).unsqueeze(0).to(DEVICE)
Xstd = torch.tensor(sd["data_in_std"]).unsqueeze(0).to(DEVICE)
Ymu = torch.tensor(sd["data_target_mean"]).unsqueeze(0).to(DEVICE)
Ystd = torch.tensor(sd["data_target_std"]).unsqueeze(0).to(DEVICE)
layers = [NS + 2, 1600, 800, 400, 1]
models = []
for i in range(NS - 1):                 # 8 models, one per reactive species
    m = NN_MLP(layers)
    m.load_state_dict(sd[f"net{i}"])
    m.eval().to(DEVICE)
    models.append(m)
print(f"loaded {len(models)} sub-models, layers {layers}")


def dnn_step(vec):
    """vec: (N, 2+NS+1) = [T, P_atm, Y(NS), rho]. Returns new Y (N, NS).
    Replicates examples/.../inference.py preprocessing exactly."""
    vec = np.abs(vec.reshape(-1, 3 + NS)).copy()
    vec[:, 1] *= P0                      # P: atm -> Pa
    x = torch.from_numpy(vec).double().to(DEVICE)
    inY = x[:, 2:-1].clone()             # (N, NS) input mass fractions
    bct = x[:, 0:-1].clone()             # (N, NS+2) = [T, P, Y...]
    bct[:, 2:] = (bct[:, 2:] ** LAMBDA - 1) / LAMBDA
    xin = ((bct - Xmu) / Xstd).float()
    outs = [models[i](xin) for i in range(NS - 1)]
    out = torch.cat(outs, dim=1)         # (N, NS-1) normalized
    obct = out * Ystd + Ymu + bct[:, 2:-1]           # residual in BCT space
    outY = inY.clone()
    outY[:, :-1] = (LAMBDA * obct + 1) ** (1 / LAMBDA)
    outY[:, :-1] = outY[:, :-1] / torch.sum(outY[:, :-1], dim=1, keepdim=True) * (1 - outY[:, -1:])
    return outY.detach().cpu().numpy()


def cvode_step(vec):
    """Ground truth: advance each cell delta_t with Cantera (const-P)."""
    vec = vec.reshape(-1, 3 + NS)
    out = np.empty((vec.shape[0], NS))
    for k in range(vec.shape[0]):
        gas.TPY = vec[k, 0], vec[k, 1] * P0, vec[k, 2:2 + NS]
        r = ct.IdealGasConstPressureReactor(gas)
        net = ct.ReactorNet([r])
        net.advance(DELTA_T)
        out[k] = gas.Y
    return out


# ---------------------------------------------- build real flame states
def flame_states():
    g = ct.Solution(MECH)
    g.set_equivalence_ratio(1.0, "H2", "O2:1, N2:3.76")
    g.TP = TU, P0
    f = ct.FreeFlame(g, width=0.03)
    f.set_refine_criteria(ratio=3, slope=0.06, curve=0.12)
    f.solve(loglevel=0, auto=True)
    n = f.grid.size
    vec = np.zeros((n, 3 + NS))
    for k in range(n):
        g.TPY = f.T[k], P0, f.Y[:, k]
        vec[k, 0] = f.T[k]
        vec[k, 1] = 1.0                  # P in atm
        vec[k, 2:2 + NS] = f.Y[:, k]
        vec[k, -1] = g.density
    # keep only reacting cells (T > frozen) for a fair chemistry comparison
    vec = vec[vec[:, 0] > FROZEN_T]
    print(f"flame: {n} grid pts, {vec.shape[0]} reacting (T>{FROZEN_T:.0f}K)")
    return vec


def tile_to(vec, N):
    reps = int(np.ceil(N / vec.shape[0]))
    big = np.tile(vec, (reps, 1))[:N].copy()
    big[:, 0] += np.random.uniform(-5, 5, N)           # small T jitter
    return big


base = flame_states()

# ------------------------------------------------------------ accuracy
print("\n=== ACCURACY (DNN vs Cantera CVODE, on real flame states) ===")
y_dnn = dnn_step(base)
y_cv = cvode_step(base)
# per-species max/mean relative error on the reactive species
err = np.abs(y_dnn - y_cv)
denom = np.maximum(np.abs(y_cv), 1e-6)
rel = err / denom
for i, sp in enumerate(gas.species_names):
    print(f"  {sp:5s}: mean|dY|={err[:,i].mean():.3e}  max|dY|={err[:,i].max():.3e}")
# temperature reconstructed from enthalpy conservation is a fuller check;
# here report the mass-fraction agreement as the primary accuracy metric
print(f"  overall: mean abs dY = {err.mean():.3e}, max abs dY = {err.max():.3e}")

# ------------------------------------------------------------ speedup
print("\n=== SPEEDUP (DNN batch vs CVODE per-cell) ===")
# CVODE per-cell time from a moderate sample (it is ~linear in N)
sample = tile_to(base, 2000)
t0 = time.time(); cvode_step(sample); t_cv_per = (time.time() - t0) / 2000
print(f"  CVODE: {t_cv_per*1e6:.1f} us/cell (CPU)")
print(f"  {'N cells':>10} {'DNN time':>12} {'CVODE (est)':>14} {'speedup':>10}")
results = {"device": str(DEVICE), "N": [], "dnn_ms": [], "cvode_s": [], "speedup": [],
           "accuracy_mean_dY": float(err.mean()), "accuracy_max_dY": float(err.max())}
for N in BATCHES:
    big = tile_to(base, N)
    # warm up + time DNN (sync for CUDA)
    dnn_step(big)
    if DEVICE.type == "cuda":
        torch.cuda.synchronize()
    t0 = time.time()
    dnn_step(big)
    if DEVICE.type == "cuda":
        torch.cuda.synchronize()
    t_dnn = time.time() - t0
    t_cv = t_cv_per * N
    print(f"  {N:>10} {t_dnn*1e3:>10.1f}ms {t_cv:>12.2f}s {t_cv/t_dnn:>9.1f}x")
    results["N"].append(N); results["dnn_ms"].append(t_dnn * 1e3)
    results["cvode_s"].append(t_cv); results["speedup"].append(t_cv / t_dnn)

import json
with open("dnn_benchmark_results.json", "w") as fh:
    json.dump(results, fh, indent=1)

# optional speedup plot (skipped if matplotlib absent)
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=140)
    ax.loglog(results["N"], results["speedup"], "o-", color="#2a78d6", lw=2, ms=7)
    ax.axhline(1, color="#888", ls="--", lw=1)
    ax.set_xlabel("number of cells (chemistry batch size)")
    ax.set_ylabel(f"speedup: CVODE(CPU) / DNN({DEVICE.type.upper()})")
    ax.set_title(f"DNN chemistry surrogate speedup vs Cantera CVODE ({DEVICE.type.upper()})")
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout(); fig.savefig("dnn_speedup.png", facecolor="white")
    print("wrote dnn_speedup.png")
except ImportError:
    pass

print("\nNote: on CPU this is CPU-DNN vs CPU-CVODE; on Colab GPU it is")
print("GPU-DNN vs CPU-CVODE (the headline). Speedup grows with N as the")
print("batched DNN amortizes while CVODE stays serial per-cell.")
