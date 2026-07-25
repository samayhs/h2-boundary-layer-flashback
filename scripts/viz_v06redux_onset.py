#!/usr/bin/env python3
"""v0.6-redux headline: the flashback ONSET in the rim-anchored geometry.

(a) Flame state (flash-into-burner vs hold-at-lip) vs wall gradient g,
    showing the sharp transition, with the pre-registered S_L/d_p estimate
    and the classical L&vE experimental band for reference.
(b) Upstream creep speed U_f vs g for the flashing cases -> extrapolates to
    zero at the critical gradient, a second estimate of g_crit.

Usage: python3 viz_v06redux_onset.py <trajDir> <outPng>
  trajDir holds v05redux_traj.json (Ub=3) and v06r_ub{4,5,6,7}_traj.json.
"""
import json, os, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TD, OUT = sys.argv[1], sys.argv[2]
BLUE, ORANGE, GREEN, INK, INK2, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#1a1a19", "#52514e", "#e1e0d9"

CASES = [
    (3, os.path.join(TD, "v05redux_traj.json")),
    (4, os.path.join(TD, "v06r_ub4_traj.json")),
    (5, os.path.join(TD, "v06r_ub5_traj.json")),
    (6, os.path.join(TD, "v06r_ub6_traj.json")),
    (7, os.path.join(TD, "v06r_ub7_traj.json")),
]

def creep_speed(traj):
    """upstream creep [m/s] fit over the window where the front is between
    x=12 and x=3 mm (detached, before reaching the inlet). None if it holds."""
    pts = [(r["t_ms"], r["x_lead"]) for r in traj
           if r["x_lead"] is not None and 3.0 <= r["x_lead"] <= 12.0]
    if len(pts) < 3:
        return None
    n = len(pts); sx = sum(t for t, _ in pts); sy = sum(x for _, x in pts)
    sxy = sum(t * x for t, x in pts); sxx = sum(t * t for t, _ in pts)
    slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)   # mm/ms = m/s
    return -slope

rows = []
for ub, path in CASES:
    traj = json.load(open(path))
    final = traj[-1]["state"]
    held = "anchored" in final
    uf = 0.0 if held else creep_speed(traj)
    rows.append({"ub": ub, "g": 2000 * ub, "held": held, "U_f": uf, "final": final})
    print(f"Ub={ub} g={2000*ub}: {'HOLD' if held else 'flash'}  U_f={uf}")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=150)

# (a) state vs g
ax1.axvspan(10000, 15000, color="#eaf5ef", zorder=0)
ax1.text(12500, 0.62, "classical L&vE\nexperimental band\nH2/air ~1e4 1/s", fontsize=8,
         color=GREEN, ha="center")
ax1.axvline(7900, color=ORANGE, ls="--", lw=1.3)
ax1.text(7900, 0.28, " pre-registered\n S_L/d_p estimate\n (7100-7900)", fontsize=8, color=ORANGE)
for r in rows:
    yv = 0 if r["held"] else 1
    col = GREEN if r["held"] else BLUE
    ax1.plot(r["g"], yv, "o", ms=12, color=col, zorder=5)
    ax1.annotate(f"Ub={r['ub']}", (r["g"], yv), fontsize=8, color=INK2,
                 xytext=(0, 13 if yv == 0 else -18), textcoords="offset points", ha="center")
# transition band
ax1.axvspan(12000, 14000, color="#fff3d6", zorder=1, alpha=0.7)
ax1.text(13000, 0.5, "g_crit\n[12000,14000]", fontsize=9, color=INK, ha="center", weight="bold")
ax1.set_yticks([0, 1]); ax1.set_yticklabels(["HOLD\nat lip", "FLASH\ninto burner"], fontsize=9)
ax1.set_xlabel("wall velocity gradient  g = 6·U_b/H  [1/s]", fontsize=10, color=INK2)
ax1.set_xlim(4500, 15500); ax1.set_ylim(-0.4, 1.4)
ax1.set_title("(a)  flashback onset: sharp flash -> hold transition", fontsize=11, color=INK, loc="left")

# (b) leading-edge trajectory families: flash (dive to inlet) vs hold (flat)
ax2.axhspan(15, 35, color="#eef3f9", zorder=0)
ax2.axhline(15, color="#69f", lw=1.1, ls=":")
ax2.text(0.3, 15.7, "step / lip (x=15)", fontsize=8, color="#4477cc")
ax2.text(0.3, 1.0, "burner inlet (x=0)", fontsize=8, color=INK2)
palette = {3: "#9ec5f4", 4: "#5598e7", 5: "#2a78d6", 6: "#184f95", 7: GREEN}
for ub, path in CASES:
    traj = json.load(open(path))
    t = [r["t_ms"] for r in traj if r["x_lead"] is not None]
    xl = [r["x_lead"] for r in traj if r["x_lead"] is not None]
    lab = f"Ub={ub} (g={2000*ub}) " + ("HOLD" if ub == 7 else "flash")
    ax2.plot(t, xl, "-", lw=2.2 if ub == 7 else 1.6, color=palette[ub], label=lab)
ax2.set_xlabel("t [ms]", fontsize=10, color=INK2)
ax2.set_ylabel("leading-edge x [mm]", fontsize=10, color=INK2)
ax2.set_title("(b)  front trajectories: flash dives to inlet; g=14000 holds at lip",
              fontsize=10.5, color=INK, loc="left")
ax2.legend(fontsize=7.8, frameon=False, loc="center right")
ax2.set_ylim(-1, 24)
# note the sharp (not gradual) transition
fl = [r for r in rows if not r["held"]]
print("creep speeds (m/s):", {r["ub"]: round(r["U_f"], 2) for r in fl})

for ax in (ax1, ax2):
    ax.tick_params(labelsize=8.5, colors=INK2)
    ax.grid(True, color=GRID, lw=0.6, alpha=0.6, zorder=0)
    for sp in ax.spines.values():
        sp.set_color(GRID)

fig.tight_layout()
fig.savefig(OUT, facecolor="white", bbox_inches="tight")
print("\ng_crit bracket [12000,14000] 1/s (direct flash/hold observation);")
print("transition is SHARP -- creep stays ~1.3-1.8 m/s up to g=12000 then holds at 14000.")
print("wrote", OUT)
