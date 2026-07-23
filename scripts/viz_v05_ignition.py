#!/usr/bin/env python3
"""v0.5 ignition/creep visualization.

Panels:
  (a-c) temperature fields at three times: ignition, creep onset, late creep
  (d)   flame-front x(t): global leading edge, centreline, and the leading
        edge height above the wall (dead space evidence)

Usage (WSL, deepflame conda env python):
  python3 viz_v05_ignition.py <runDir> <trajectory.json> <outPng>
"""
import gzip, json, os, re, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUN = sys.argv[1]
TRAJ = sys.argv[2]
OUT = sys.argv[3]
NXC, NYC = 600, 60
BLUE, ORANGE, INK2, GRID = "#2a78d6", "#eb6834", "#52514e", "#e1e0d9"

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def parse_scalar(txt, n):
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n(\d+)\s*\n\(", txt)
    vals = txt[m.end():].split(")", 1)[0].split()
    return np.array([float(v) for v in vals[:n]])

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

xn, yn = mesh_nodes(RUN)
with open(TRAJ) as f:
    traj = json.load(f)

FRAMES = ["0.0005", "0.004", "0.0095"]
LABELS = ["(a)  t = 0.5 ms — ignition established", "(b)  t = 4 ms — upstream creep begins",
          "(c)  t = 9.5 ms — boundary-layer creep along the upper wall"]

fig = plt.figure(figsize=(12.5, 9.0), dpi=150)
gs = fig.add_gridspec(4, 1, height_ratios=[1, 1, 1, 1.5], hspace=0.55,
                      left=0.06, right=0.94, top=0.95, bottom=0.07)

for k, (tdir, lab) in enumerate(zip(FRAMES, LABELS)):
    ax = fig.add_subplot(gs[k])
    T = parse_scalar(_read(os.path.join(RUN, tdir, "T")), NXC * NYC).reshape(NYC, NXC)
    pc = ax.pcolormesh(xn * 1000, yn * 1000, T, cmap="inferno", vmin=300, vmax=2400,
                       rasterized=True)
    cb = fig.colorbar(pc, ax=ax, pad=0.01, aspect=8)
    cb.set_label("T [K]", fontsize=8, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    ax.set_ylabel("y [mm]", fontsize=8.5, color=INK2)
    if k == 2:
        ax.set_xlabel("x [mm]", fontsize=8.5, color=INK2)
    ax.set_title(lab, fontsize=10, color="#1a1a19", loc="left")
    ax.tick_params(labelsize=8, colors=INK2)

# ---- (d) trajectory ----
ax = fig.add_subplot(gs[3])
t = [r["t_ms"] for r in traj]
ax.plot(t, [r["x_global"] for r in traj], "-o", ms=3, color=BLUE, label="leading edge (near upper wall)")
ax.plot(t, [r["x_centre"] for r in traj], "-s", ms=3, color=ORANGE, label="centreline front")
# fitted creep speed over 4-10 ms
tt = np.array([r["t_ms"] for r in traj if r["t_ms"] >= 4])
xx = np.array([r["x_global"] for r in traj if r["t_ms"] >= 4])
m, b = np.polyfit(tt, xx, 1)
ax.plot(tt, m * tt + b, "--", color="#1a1a19", lw=1.2,
        label=f"fit: {-m:.2f} m/s upstream")
ax.annotate("flame never enters the last ~0.06 mm at either wall\n(quenching dead space intact throughout)",
            xy=(0.03, 0.13), xycoords="axes fraction", fontsize=8.5, color=INK2)
ax.set_xlabel("t [ms]", fontsize=9, color=INK2)
ax.set_ylabel("front x [mm]", fontsize=9, color=INK2)
ax.set_title("(d)  flame-front trajectory: upstream creep at the U_b = 3 m/s baseline (g = 6000 s⁻¹)",
             fontsize=10, color="#1a1a19", loc="left")
ax.legend(fontsize=8, frameon=False, loc="upper right")
ax.grid(True, color=GRID, lw=0.6, alpha=0.7)
ax.tick_params(labelsize=8, colors=INK2)
for s in ax.spines.values():
    s.set_color(GRID)

fig.savefig(OUT, facecolor="white", bbox_inches="tight")
print("wrote", OUT)
