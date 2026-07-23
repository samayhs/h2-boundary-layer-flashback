#!/usr/bin/env python3
"""v0.6 headline figure: flashback across the gradient sweep.

(a) Front creep speed U_f vs wall gradient g, both ignition configs, with
    the pre-registered L&vE onset bracket shaded — showing every case
    flashes back (no zero crossing, i.e. no onset in range).
(b) Area-amplification closure: measured front arc length L_arc vs the
    kinematic requirement (Ub + U_f)*H / S_L_eff, with the 1:1 line.

Usage: python3 viz_v06_sweep.py <closure_all.json> <outPng>
"""
import json, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = sys.argv[1]
OUT = sys.argv[2]
BLUE, ORANGE, INK, INK2, GRID = "#2a78d6", "#eb6834", "#1a1a19", "#52514e", "#e1e0d9"

with open(DATA) as f:
    rows = json.load(f)

a = [r for r in rows if r["cfg"] == "a" and r.get("U_f") is not None]
b = [r for r in rows if r["cfg"] == "b" and r.get("U_f") is not None]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=150)

# ---- (a) creep speed vs gradient ----
ax1.axhspan(-10, 0, color="#f3f7fc", zorder=0)
ax1.axhline(0, color=INK2, lw=1.2, ls="-")
ax1.text(4300, 0.12, "HOLD / blow-off (never observed)", fontsize=8, color=INK2)
ax1.text(4300, -0.32, "upstream flashback (all 8 cases)", fontsize=8.5, color=BLUE, weight="bold")
# pre-registered onset bracket
ax1.axvspan(6000, 8000, color="#fbeee6", zorder=0)
ax1.text(7000, -2.75, "pre-registered\nL&vE onset\nbracket", fontsize=7.5, color=ORANGE,
         ha="center", va="center")
for grp, col, mk, lab in ((a, BLUE, "o", "config a — mid-channel ignition"),
                          (b, ORANGE, "s", "config b — outlet-anchored ignition")):
    g = [r["g"] for r in grp]; uf = [r["U_f"] for r in grp]
    ax1.plot(g, uf, mk, ms=7, color=col, ls="none", label=lab, zorder=5)
ax1.set_xlabel("wall velocity gradient  g = 6·U_b/H  [1/s]", fontsize=10, color=INK2)
ax1.set_ylabel("front speed  U_f  [m/s]   (negative = upstream)", fontsize=10, color=INK2)
ax1.set_title("(a)  every gradient flashes back — no onset in range",
              fontsize=11, color=INK, loc="left")
ax1.set_ylim(-3.2, 0.5)
ax1.legend(fontsize=8.5, frameon=False, loc="lower left")

# ---- (b) area-amplification closure ----
allr = a + b
xmax = max(max(r["L_need"] for r in allr), max(r["L_arc"] for r in allr)) * 1.08
ax2.plot([2, xmax], [2, xmax], "--", color=INK2, lw=1.2, label="1:1 (perfect closure)")
for grp, col, mk, lab in ((a, BLUE, "o", "config a"), (b, ORANGE, "s", "config b")):
    xn = [r["L_need"] for r in grp]; yn = [r["L_arc"] for r in grp]
    ax2.plot(xn, yn, mk, ms=7, color=col, ls="none", label=lab, zorder=5)
    for r in grp:
        ax2.annotate(f"Ub={r['Ub']}", (r["L_need"], r["L_arc"]), fontsize=7,
                     color=INK2, xytext=(4, -9), textcoords="offset points")
ax2.set_xlabel("kinematic requirement  (U_b + U_f)·H / S_L,eff  [mm]", fontsize=10, color=INK2)
ax2.set_ylabel("measured front arc length  L_arc  [mm]", fontsize=10, color=INK2)
ax2.set_title("(b)  area-amplification closure holds to ~10%", fontsize=11, color=INK, loc="left")
ax2.legend(fontsize=8.5, frameon=False, loc="upper left")

for ax in (ax1, ax2):
    ax.tick_params(labelsize=8.5, colors=INK2)
    ax.grid(True, color=GRID, lw=0.6, alpha=0.7, zorder=1)
    for s in ax.spines.values():
        s.set_color(GRID)

fig.tight_layout()
fig.savefig(OUT, facecolor="white", bbox_inches="tight")
print("wrote", OUT)
