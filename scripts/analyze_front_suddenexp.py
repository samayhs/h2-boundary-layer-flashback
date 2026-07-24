#!/usr/bin/env python3
"""Flame-front tracking for the rim-anchored sudden-expansion geometry.

Multi-block mesh -> work in physical space via cell centres (Cx/Cy from a
single writeCellCentres call; the mesh is static so the cell ordering is the
same in every reconstructed time directory).

For each written time, reports the flame's upstream-most (minimum-x) cell with
T > 1500 K and its height, and classifies the state relative to the step at
x = 15 mm:
  x_lead < 14.5  -> FLASHED into the approach channel (BLF into the burner)
  14.5..16       -> ANCHORED at the lip
  x_lead > 16    -> pushed downstream (blow-off tendency)

Usage: python3 analyze_front_suddenexp.py <runDir> <ccTimeDir> <out.json>
  <ccTimeDir> is a time dir that contains Cx/Cy (run writeCellCentres first).
"""
import gzip, json, os, re, sys

RUN = sys.argv[1]
CCDIR = sys.argv[2]
OUT = sys.argv[3]
XSTEP = 15.0
TF = 1500.0

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def scalar(path, n=None):
    txt = _read(path)
    m = re.search(r"nonuniform\s+List<scalar>\s*\n([0-9]+)\s*\n\(", txt)
    if not m:
        u = re.search(r"internalField\s+uniform\s+([-0-9.eE+]+)", txt)
        return None if u is None or n is None else [float(u.group(1))] * n
    k = int(m.group(1))
    return [float(v) for v in txt[m.end():].split(")", 1)[0].split()][:k]

Cx = scalar(os.path.join(RUN, CCDIR, "Cx"))
Cy = scalar(os.path.join(RUN, CCDIR, "Cy"))
x = [c * 1000 for c in Cx]
y = [c * 1000 for c in Cy]
N = len(x)

times = []
for d in os.listdir(RUN):
    try:
        t = float(d)
        if t > 0 and os.path.isdir(os.path.join(RUN, d)) and os.path.exists(os.path.join(RUN, d, "T")) or os.path.exists(os.path.join(RUN, d, "T.gz")):
            if t > 0 and os.path.isdir(os.path.join(RUN, d)):
                times.append((t, d))
    except ValueError:
        pass
times = sorted(set(times))

def classify(xl):
    if xl is None:
        return "no-flame"
    if xl < 14.5:
        return "FLASHED-into-approach"
    if xl <= 16.0:
        return "anchored-at-lip"
    return "downstream"

out = []
for t, d in times:
    T = scalar(os.path.join(RUN, d, "T"), N)
    if T is None:
        continue
    xl, yl = None, None
    for i in range(N):
        if T[i] > TF:
            if xl is None or x[i] < xl:
                xl, yl = x[i], y[i]
    # how far into the approach channel (min x of any burning cell with x<15)
    appr = [x[i] for i in range(N) if T[i] > TF and x[i] < XSTEP]
    rec = {"t_ms": t * 1000, "x_lead": xl, "y_lead": yl,
           "x_min_in_approach": (min(appr) if appr else None),
           "T_max": max(T), "state": classify(xl)}
    out.append(rec)
    fx = f"{xl:6.2f}" if xl is not None else "  none"
    fa = f"{min(appr):.2f}" if appr else "  -"
    print(f"t={rec['t_ms']:6.2f} ms  x_lead={fx} mm (y={yl if yl else 0:.2f})  "
          f"into-approach={fa}  Tmax={rec['T_max']:7.1f}  {rec['state']}")

with open(OUT, "w") as f:
    json.dump(out, f)
# summary
last = out[-1] if out else {}
print(f"\nFINAL ({last.get('t_ms',0):.1f} ms): {last.get('state','?')}, "
      f"x_lead={last.get('x_lead')}")
print("wrote", OUT)
