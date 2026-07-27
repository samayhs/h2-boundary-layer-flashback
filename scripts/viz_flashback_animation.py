#!/usr/bin/env python3
"""Tier-1 flashback animation: flash (below g_crit) vs hold (above g_crit).

Renders synchronized temperature-field frames for two runs stacked vertically
(flash on top, hold below) and writes PNG frames for ffmpeg to encode. This is
the g_crit result as a movie: at g=6000 the flame creeps up the approach
channel; at g=14000 it stays pinned at the step lip.

Usage:
  python3 viz_flashback_animation.py <flashRun> <holdRun> <outFrameDir>
"""
import gzip, os, re, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FLASH, HOLD, FRAMEDIR = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(FRAMEDIR, exist_ok=True)

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def scalar(run, tdir, name):
    txt = _read(os.path.join(run, tdir, name))
    m = re.search(r"nonuniform\s+List<scalar>\s*\n([0-9]+)\s*\n\(", txt)
    if not m:
        u = re.search(r"internalField\s+uniform\s+([-0-9.eE+]+)", txt)
        return None
    return [float(v) for v in txt[m.end():].split(")", 1)[0].split()][:int(m.group(1))]

def centres(run):
    # Cx/Cy live in whichever time dir writeCellCentres was run; find one.
    for d in sorted(os.listdir(run)):
        if os.path.exists(os.path.join(run, d, "Cx")) or os.path.exists(os.path.join(run, d, "Cx.gz")):
            return ([c * 1000 for c in scalar(run, d, "Cx")],
                    [c * 1000 for c in scalar(run, d, "Cy")])
    raise SystemExit("no Cx/Cy found")

def times(run):
    ts = []
    for d in os.listdir(run):
        try:
            t = float(d)
            if t > 0 and os.path.isdir(os.path.join(run, d)) and \
               (os.path.exists(os.path.join(run, d, "T")) or os.path.exists(os.path.join(run, d, "T.gz"))):
                ts.append((t, d))
        except ValueError:
            pass
    return sorted(ts)

xf, yf = centres(FLASH)
xh, yh = centres(HOLD)
tf = times(FLASH)
th = {round(t, 8): d for t, d in times(HOLD)}
common = [(t, d, th[round(t, 8)]) for t, d in tf if round(t, 8) in th]
print(f"{len(common)} common frames")

INK, INK2 = "#1a1a19", "#52514e"
for k, (t, df, dh) in enumerate(common):
    Tf = scalar(FLASH, df, "T")
    Th = scalar(HOLD, dh, "T")
    if Tf is None or Th is None:
        continue
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9.5, 4.6), dpi=120)
    for ax, x, y, T, lab in ((a1, xf, yf, Tf, "U$_b$=3  (g=6000 s$^{-1}$, below g$_{crit}$)  → FLASH"),
                             (a2, xh, yh, Th, "U$_b$=7  (g=14000 s$^{-1}$, above g$_{crit}$)  → HOLD")):
        sc = ax.scatter(x, y, c=T, s=3, cmap="inferno", vmin=300, vmax=2400,
                        linewidths=0, rasterized=True)
        ax.axvline(15, color="#4aa3ff", lw=0.8, ls=":")
        ax.set_xlim(0, 35); ax.set_ylim(0, 6); ax.set_aspect("equal")
        ax.set_ylabel("y [mm]", fontsize=8, color=INK2)
        ax.set_title(lab, fontsize=10, color=INK, loc="left")
        ax.tick_params(labelsize=7, colors=INK2)
    a2.set_xlabel("x [mm]   (approach channel x<15, step lip at dotted line, burner inlet x=0)",
                  fontsize=8, color=INK2)
    fig.suptitle(f"H2/air boundary-layer flashback   t = {t*1000:.2f} ms",
                 fontsize=11, color=INK, y=0.99)
    cax = fig.add_axes([0.92, 0.12, 0.015, 0.76])
    cb = fig.colorbar(sc, cax=cax); cb.set_label("T [K]", fontsize=8, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    fig.subplots_adjust(left=0.06, right=0.9, top=0.9, bottom=0.11, hspace=0.35)
    fig.savefig(os.path.join(FRAMEDIR, f"frame_{k:03d}.png"), facecolor="white")
    plt.close(fig)
print(f"wrote {len(common)} frames to {FRAMEDIR}")
