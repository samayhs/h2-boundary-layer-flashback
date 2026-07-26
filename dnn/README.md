# v0.7 — DNN chemistry surrogate vs Cantera CVODE

Benchmarks the DeepFlame **DF-ODENet** neural-network chemistry model
(H2 / Burke2012, from AIS Square) against Cantera's stiff-ODE integration:
accuracy (species error) and wall-clock speedup.

## Two deliverables

### 1. Integration — the surrogate runs inside the CFD solver (done, local)
DeepFlame was rebuilt with libtorch (`configure.sh --libtorch_autodownload`,
CPU 1.11), and the shipped 1D freely-propagating premixed H2 flame was run
with `torch on` (the DNN replacing Cantera's per-cell CVODE call in the
solver). Confirmed working on CPU (`GPU off`; our hardware is AMD, no CUDA
— see docs/decisions_log). This proves the surrogate swap functions in the
real solver, not just in isolation.

### 2. Benchmark — accuracy + speedup (this folder)
`benchmark_dnn_vs_cvode.py` isolates the chemistry substep (exactly what the
DNN replaces) and compares it to Cantera CVODE on physically-real flame
states (a Cantera FreeFlame of the same mixture/mechanism). It sweeps batch
size (cell count) to show the scaling that governs the speedup. The same
code runs locally (CPU, validated) and on Colab (GPU).

**Local CPU validation (this machine):**
- Accuracy: max species error |ΔY| = 3.3e-5, mean ~3e-6 vs CVODE — the DNN
  matches stiff-ODE integration to ~5 significant figures.
- Speedup (CPU-DNN vs CPU-CVODE): ~2–4× (CVODE = 189 µs/cell). Modest, as
  expected for CPU-vs-CPU at small batch sizes.

## Getting the GPU speedup (Colab)

Our GPUs are AMD (no CUDA), so the headline GPU-vs-CPU number is measured on
Colab. `Colab_DNN_benchmark.ipynb` is **self-contained**: it installs
Cantera, downloads the model from AIS Square, runs the identical benchmark,
and plots speedup vs batch size.

1. Open `Colab_DNN_benchmark.ipynb` in Google Colab.
2. Runtime → Change runtime type → **T4 GPU**.
3. Runtime → **Run all**.

Speedup grows with batch size — the batched DNN amortizes on the GPU while
CVODE stays serial per-cell — so the large-cell-count regime (10⁵–10⁶) is
where the surrogate wins, matching the DNN-chemistry literature.

## Honest scope

- This is a **pre-trained** DF-ODENet model (Burke2012); the g_crit physics
  (v0.6-redux) used H2_Li. The benchmark is a self-consistent DNN-vs-CVODE
  comparison on the DNN's own mechanism — the accuracy/speed axis, separate
  from the flashback physics.
- Speedups here are for the isolated chemistry step (the standard way the
  literature reports them), not the full CFD wall-clock.

## Files
- `benchmark_dnn_vs_cvode.py` — the benchmark (local + Colab).
- `Colab_DNN_benchmark.ipynb` — turnkey Colab notebook (GPU).
- `DNN_model.pt`, `Burke2012_s9r23.yaml` — downloaded at run time (gitignored).
