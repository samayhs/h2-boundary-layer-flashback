#!/usr/bin/env python3
"""v0.5-redux: boundary-layer flashback into the burner (rim-anchored).

Four T-field snapshots (multi-block -> scatter) showing the flame detaching
from the lip and creeping up the approach channel in the wall boundary layer,
plus the leading-edge trajectory x_lead(t).

Usage: python3 viz_v05redux.py <runDir> <ccTimeDir> <traj.json> <outPng>
"""
import gzip, json, os, re, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUN, CCDIR, TRAJ, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
BLUE, INK, INK2, GRID = "#2a78d6", "#1a1a19", "#52514e", "#e1e0d9"

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def scalar(path):
    txt = _read(path)
    m = re.search(r"nonuniform\s+List<scalar>\s*\n([0-9]+)\s*\n\(", txt)
    return [float(v) for v in txt[m.end():].split(")", 1)[0].split()][:int(m.group(1))]

x = [c * 1000 for c in scalar(os.path.join(RUN, CCDIR, "Cx"))]
y = [c * 1000 for c in scalar(os.path.join(RUN, CCDIR, "Cy"))]
traj = json.load(open(TRAJ))

FRAMES = [("0.0005", "t = 0.5 ms — ignition at the step lip"),
          ("0.003",  "t = 3 ms — detached, creeping upstream"),
          ("0.007",  "t = 7 ms — mid approach channel (in the wall BL)"),
          ("0.013",  "t = 13 ms — reached the burner inlet")]

fig = plt.figure(figsize=(12.5, 8.6), dpi=150)
gs = fig.add_gridspec(5, 1, height_ratios=[1, 1, 1, 1, 1.5], hspace=0.6,
                      left=0.07, right=0.94, top=0.955, bottom=0.07)

for k, (tdir, lab) in enumerate(FRAMES):
    ax = fig.add_subplot(gs[k])
    T = scalar(os.path.join(RUN, tdir, "T"))
    sc = ax.scatter(x, y, c=T, s=2, cmap="inferno", vmin=300, vmax=2350,
                    linewidths=0, rasterized=True)
    ax.axvline(15, color="#69f", lw=0.9, ls=":")
    cb = fig.colorbar(sc, ax=ax, pad=0.01, aspect=6)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    ax.set_ylabel("y [mm]", fontsize=8.5, color=INK2)
    ax.set_title(lab, fontsize=10, color=INK, loc="left")
    ax.tick_params(labelsize=8, colors=INK2)
    ax.set_aspect("equal")
    if k == 3:
        ax.set_xlabel("x [mm]  (step at x=15, dotted; approach channel x<15)", fontsize=8.5, color=INK2)

# trajectory
ax = fig.add_subplot(gs[4])
t = [r["t_ms"] for r in traj]
xl = [r["x_lead"] for r in traj]
ax.axhspan(15, 35, color="#eef3f9", zorder=0)
ax.axhline(15, color="#69f", lw=1.2, ls=":")
ax.text(0.3, 15.6, "step / lip (x=15)", fontsize=8, color="#4477cc")
ax.text(0.3, 1.2, "burner inlet (x=0)", fontsize=8, color=INK2)
ax.plot(t, xl, "-o", ms=3.5, color=BLUE)
# creep speed fit over the steady propagation window
seg = [(r["t_ms"], r["x_lead"]) for r in traj if 2 <= r["t_ms"] <= 8]
n = len(seg); sx = sum(a for a, _ in seg); sy = sum(b for _, b in seg)
sxy = sum(a * b for a, b in seg); sxx = sum(a * a for a, _ in seg)
m = (n * sxy - sx * sy) / (n * sxx - sx * sx)
ax.text(8.5, 10, f"creep {-m:.2f} m/s upstream\n(leading edge in wall BL,\ny ~ 0.3-0.4 mm from wall)", fontsize=9, color=INK)
ax.set_xlabel("t [ms]", fontsize=9.5, color=INK2)
ax.set_ylabel("leading-edge x [mm]", fontsize=9.5, color=INK2)
ax.set_title("flame-front trajectory: BLF into the burner at Ub=3 (g=6000 1/s < g_crit ~7100)",
             fontsize=10.5, color=INK, loc="left")
ax.grid(True, color=GRID, lw=0.6, alpha=0.7)
ax.tick_params(labelsize=8, colors=INK2)
for sp in ax.spines.values():
    sp.set_color(GRID)

fig.savefig(OUT, facecolor="white", bbox_inches="tight")
print("wrote", OUT)
