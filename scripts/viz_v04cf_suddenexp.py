#!/usr/bin/env python3
"""v0.4-redux cold-flow validation of the sudden-expansion geometry.

Validates two things the rim-anchored onset experiment depends on:
  1. the approach channel still develops the correct Poiseuille profile and
     wall gradient g = 6*Ub/H (the control variable), and
  2. the step recirculation zones (the flame anchor) -- their reattachment
     length, measured from near-wall streamwise velocity sign change.

Multi-block mesh -> work in physical space using cell centres. Run
`postProcess -func writeCellCentres -latestTime` first so Cx/Cy exist.

Usage: python3 viz_v04cf_suddenexp.py <runDir> <latestTimeDir> <outPng>
"""
import gzip, json, os, re, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUN = sys.argv[1]
TDIR = sys.argv[2]
OUT = sys.argv[3]
H_IN, YC, UB, UMAX = 0.003, 0.003, 3.0, 4.5
A = UMAX / (H_IN / 2) ** 2
BLUE, ORANGE, INK, INK2, GRID = "#2a78d6", "#eb6834", "#1a1a19", "#52514e", "#e1e0d9"

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def scalar(name):
    txt = _read(os.path.join(RUN, TDIR, name))
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n(\d+)\s*\n\(", txt)
    if not m:
        u = re.search(r"internalField\s+uniform\s+([-0-9.eE+]+)", txt)
        n = int(re.search(r"List<scalar>\s*\n?(\d+)?", txt).group(1) or 0)
        return None
    vals = txt[m.end():].split(")", 1)[0].split()
    return np.array([float(v) for v in vals])

def vector_x(name):
    txt = _read(os.path.join(RUN, TDIR, name))
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n(\d+)\s*\n\(", txt)
    vals = re.findall(r"\(([-0-9.eE+ ]+)\)", txt[m.end():])
    n = int(m.group(1))
    return np.array([float(v.split()[0]) for v in vals[:n]])

Cx = scalar("Cx"); Cy = scalar("Cy")
U = vector_x("U")
assert Cx is not None and len(Cx) == len(U), "need Cx/Cy from writeCellCentres"
x = Cx * 1000; y = Cy * 1000   # mm

# ---- 1. approach-channel profile at x = 13 mm (just before the step) ----
band = (x > 12.75) & (x < 13.25) & (y > 1.5) & (y < 4.5)
ys = y[band]; us = U[band]
order = np.argsort(ys)
ys, us = ys[order], us[order]
ana = UMAX - A * ((ys / 1000) - YC) ** 2
prof_err = np.max(np.abs(us - ana)) / UMAX
# wall gradient from the near-wall cell (approach channel lower wall y=1.5)
nearlo = band & (y < 1.6)
if nearlo.any():
    yy = y[nearlo].min()
    ii = np.argmin(np.abs(y - yy) + (~nearlo) * 1e9)
    g_wall = U[ii] / ((y[ii] - 1.5) / 1000)
else:
    g_wall = float("nan")

# ---- 2. recirculation extent on the lower expansion wall (y ~ 0) ----
# near-wall band just above y=0, x in [15,35]. Reattachment = downstream-most
# x with reverse flow (not the first sign change -- a positive blip sits right
# at the step corner). If it reaches the outlet the jet stayed collimated and
# the recirculation fills the expansion (no in-domain reattachment).
wallband = (y < 0.08) & (x > 15.0)
xw = x[wallband]; uw = U[wallband]
o = np.argsort(xw); xw, uw = xw[o], uw[o]
rev = xw[uw < 0]
if len(rev):
    reattach_x = float(rev.max())
    recirc_len = reattach_x - 15.0
    fills_domain = reattach_x > 34.5
else:
    reattach_x, recirc_len, fills_domain = None, float("nan"), False

# ---- figure ----
fig = plt.figure(figsize=(12.5, 7.0), dpi=150)
gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], width_ratios=[1.5, 1],
                      hspace=0.42, wspace=0.28, left=0.07, right=0.96, top=0.93, bottom=0.09)

# (a) u field with recirculation
ax = fig.add_subplot(gs[0, :])
sc = ax.scatter(x, y, c=U, s=2, cmap="RdBu_r", vmin=-1.5, vmax=4.6, linewidths=0, rasterized=True)
cb = fig.colorbar(sc, ax=ax, pad=0.01, aspect=10); cb.set_label("u [m/s]", fontsize=9, color=INK2)
cb.ax.tick_params(labelsize=8, colors=INK2)
ax.axvline(15, color=INK2, lw=0.8, ls=":")
if reattach_x is not None:
    note = (f"recirc fills expansion ({recirc_len:.0f} mm = {recirc_len/1.5:.1f} step-h,\n"
            "no in-domain reattachment) -> robust flame anchor"
            if fills_domain else f"reattach ~{recirc_len:.1f} mm")
    ax.annotate(note, (16, 0.35), fontsize=8.5, color=INK)
ax.set_xlabel("x [mm]", fontsize=9, color=INK2); ax.set_ylabel("y [mm]", fontsize=9, color=INK2)
ax.set_title("(a)  cold-flow u(x,y): approach jet + step recirculation (blue = reverse flow)",
             fontsize=10.5, color=INK, loc="left")
ax.set_aspect("equal")

# (b) approach profile vs analytic
ax = fig.add_subplot(gs[1, 0])
ax.plot(ana, ys, "--", color=INK2, lw=1.5, label="analytic Poiseuille")
ax.plot(us, ys, "o", ms=3, mfc=BLUE, mec="none", ls="none", label="simulated (x=13 mm)")
ax.set_xlabel("u [m/s]", fontsize=9, color=INK2); ax.set_ylabel("y [mm]", fontsize=9, color=INK2)
ax.set_title(f"(b)  approach channel: max dev {prof_err*100:.2f}% u_max", fontsize=10, color=INK, loc="left")
ax.legend(fontsize=8, frameon=False)

# (c) near-wall u along lower expansion wall
ax = fig.add_subplot(gs[1, 1])
ax.axhline(0, color=INK2, lw=1)
ax.plot(xw, uw, "-", color=ORANGE, lw=1.6)
ax.set_xlabel("x [mm]", fontsize=9, color=INK2)
ax.set_ylabel("near-wall u [m/s]", fontsize=9, color=INK2)
ax.set_title("(c)  reattachment (u sign change)", fontsize=10, color=INK, loc="left")

for a in fig.axes[:1] + fig.axes[2:]:
    a.tick_params(labelsize=8, colors=INK2)
    for sp in a.spines.values():
        sp.set_color(GRID)
    a.grid(True, color=GRID, lw=0.5, alpha=0.6)

fig.savefig(OUT, facecolor="white", bbox_inches="tight")
res = {"prof_err_rel": float(prof_err), "g_wall": float(g_wall),
       "g_theory": 6 * UB / H_IN, "recirc_len_mm": float(recirc_len),
       "recirc_over_step": float(recirc_len / 1.5) if reattach_x else None,
       "fills_domain": bool(fills_domain)}
print(json.dumps(res, indent=1))
print("wrote", OUT)
