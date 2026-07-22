#!/usr/bin/env python3
"""v0.4 cold-flow field visualization.

Renders the validated cold-flow solution as a four-panel figure:
  (a) streamwise velocity field u(x,y) over the whole channel
  (b) velocity profiles at three stations vs. the analytic solution
  (c) wall velocity gradient g(x) on both walls vs. theory
  (d) centreline pressure drop p(x), with the implied mixture viscosity

Run inside WSL with the deepflame conda env's python (has matplotlib):
  /root/miniforge3/envs/deepflame/bin/python3 viz_v04_coldflow.py <runDir> <outPng>

Reads the latest written time in <runDir>. Mesh coordinates are read from
constant/polyMesh/points, fields from the time dir (ascii, optionally .gz).
"""
import gzip, os, re, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUN = sys.argv[1] if len(sys.argv) > 1 else "/root/runs/twoD_channelFlashback/H2"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/v04_coldflow_fields.png"
NXC, NYC = 600, 60
H, UB, UMAX = 0.003, 3.0, 4.5
A = UMAX / (H / 2) ** 2

# colors consistent with the portfolio page
BLUE, INK2, GRID = "#2a78d6", "#52514e", "#e1e0d9"

def _read(path):
    fh = gzip.open(path + ".gz", "rt") if os.path.exists(path + ".gz") else open(path)
    return fh.read()

def latest_time(run):
    ts = []
    for d in os.listdir(run):
        try:
            t = float(d)
            if t > 0:
                ts.append((t, d))
        except ValueError:
            pass
    return sorted(ts)[-1][1]

def parse_scalar(txt, n):
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n(\d+)\s*\n\(", txt)
    assert m and int(m.group(1)) == n
    vals = txt[m.end():].split(")", 1)[0].split()
    return np.array([float(v) for v in vals[:n]])

def parse_vector_x(txt, n):
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n(\d+)\s*\n\(", txt)
    assert m and int(m.group(1)) == n
    vals = re.findall(r"\(([-0-9.eE+ ]+)\)", txt[m.end():])[:n]
    return np.array([float(v.split()[0]) for v in vals])

def mesh_nodes(run):
    txt = _read(os.path.join(run, "constant/polyMesh/points"))
    lines = txt.splitlines()
    for i, ln in enumerate(lines):
        if ln.strip().isdigit() and lines[i + 1].strip() == "(":
            n, start = int(ln.strip()), i + 2
            break
    xs, ys = set(), set()
    for ln in lines[start:start + n]:
        x, y, _ = ln.strip().lstrip("(").rstrip(")").split()
        xs.add(round(float(x), 12)); ys.add(round(float(y), 12))
    return np.array(sorted(xs)), np.array(sorted(ys))

tdir = latest_time(RUN)
xn, yn = mesh_nodes(RUN)                     # 601, 61 nodes [m]
xc = 0.5 * (xn[:-1] + xn[1:])
yc = 0.5 * (yn[:-1] + yn[1:])
U = parse_vector_x(_read(os.path.join(RUN, tdir, "U")), NXC * NYC).reshape(NYC, NXC)
P = parse_scalar(_read(os.path.join(RUN, tdir, "p")), NXC * NYC).reshape(NYC, NXC)

fig = plt.figure(figsize=(12.5, 7.2), dpi=150)
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.35], hspace=0.42, wspace=0.33,
                      left=0.06, right=0.965, top=0.93, bottom=0.09)
for spine_ax in []:
    pass

# ---- (a) full-channel velocity field -----------------------------------
ax = fig.add_subplot(gs[0, :])
pc = ax.pcolormesh(xn * 1000, yn * 1000, U, cmap="Blues", vmin=0, vmax=4.6,
                   rasterized=True)
cb = fig.colorbar(pc, ax=ax, pad=0.01, aspect=12)
cb.set_label("u [m/s]", fontsize=9, color=INK2)
cb.ax.tick_params(labelsize=8, colors=INK2)
ax.set_xlabel("x [mm]", fontsize=9, color=INK2)
ax.set_ylabel("y [mm]", fontsize=9, color=INK2)
ax.set_title(f"(a)  streamwise velocity u(x, y) at t = {tdir} s  —  y stretched ~4:1 for visibility",
             fontsize=10, color="#1a1a19", loc="left")

# ---- (b) profiles at three stations ------------------------------------
ax = fig.add_subplot(gs[1, 0])
ya = np.linspace(0, H, 241)
ax.plot((UMAX - A * (ya - H / 2) ** 2), ya * 1000, "--", color=INK2, lw=1.4,
        label="analytic", zorder=3)
for x_mm, mk in ((1.0, "o"), (15.0, "s"), (29.0, "^")):
    i = int(np.argmin(np.abs(xc - x_mm / 1000)))
    ax.plot(U[:, i], yc * 1000, mk, ms=3.2, mfc=BLUE, mec="none", ls="none",
            label=f"x = {x_mm:g} mm", alpha=0.75)
ax.set_xlabel("u [m/s]", fontsize=9, color=INK2)
ax.set_ylabel("y [mm]", fontsize=9, color=INK2)
ax.legend(fontsize=7.5, frameon=False, loc="center left")
ax.set_title("(b)  profiles at 3 stations", fontsize=10, color="#1a1a19", loc="left")

# ---- (c) wall gradient along the channel -------------------------------
ax = fig.add_subplot(gs[1, 1])
g_lo = U[0, :] / yc[0]
g_hi = U[-1, :] / (H - yc[-1])
ax.plot(xc * 1000, g_lo, color=BLUE, lw=1.6, label="lower wall")
ax.plot(xc * 1000, g_hi, color="#eb6834", lw=1.2, ls=":", label="upper wall")
ax.axhline(6000, color=INK2, ls="--", lw=1.2, label="theory 6·Ub/H")
ax.axhline(5982.2, color=INK2, ls=":", lw=1.0, label="discrete-consistent")
ax.set_ylim(5900, 6100)
ax.set_xlabel("x [mm]", fontsize=9, color=INK2)
ax.set_ylabel("g = du/dy|wall [1/s]", fontsize=9, color=INK2)
ax.legend(fontsize=7.5, frameon=False)
ax.set_title("(c)  wall velocity gradient g(x)", fontsize=10, color="#1a1a19", loc="left")

# ---- (d) centreline pressure drop --------------------------------------
ax = fig.add_subplot(gs[1, 2])
p_mid = 0.5 * (P[NYC // 2 - 1, :] + P[NYC // 2, :])
dp = p_mid - p_mid[-1]
# implied dynamic viscosity from the fitted slope: dp/dx = -12 mu Ub / H^2
slope, icpt = np.polyfit(xc, dp, 1)               # Pa/m
mu = -slope * H ** 2 / (12 * UB)
ax.plot(xc * 1000, dp, color=BLUE, lw=1.0, alpha=0.45,
        drawstyle="steps-mid", label="written field (1 Pa precision)")
ax.plot(xc * 1000, slope * xc + icpt, "--", color="#1a1a19", lw=1.4,
        label="least-squares fit")
ax.legend(fontsize=7.5, frameon=False)
ax.annotate(f"fit slope → μ = {mu*1e5:.2f}e-5 Pa·s\n(lit. H2/air ≈ 1.8–2.0e-5)\n"
            "steps = write quantization,\nnot physics (2.4 Pa drop vs 1 Pa res.)",
            xy=(0.35, 0.52), xycoords="axes fraction", fontsize=7.5, color=INK2)
ax.set_xlabel("x [mm]", fontsize=9, color=INK2)
ax.set_ylabel("p − p_outlet [Pa]", fontsize=9, color=INK2)
ax.set_title("(d)  centreline pressure drop", fontsize=10, color="#1a1a19", loc="left")

for a in fig.axes:
    a.tick_params(labelsize=8, colors=INK2)
    for s in a.spines.values():
        s.set_color(GRID)
    a.grid(True, color=GRID, lw=0.6, alpha=0.7)

fig.savefig(OUT, facecolor="white", bbox_inches="tight")
print("wrote", OUT)
print(f"implied viscosity mu = {mu:.4e} Pa s   (dp/dx = {slope:.3f} Pa/m)")
