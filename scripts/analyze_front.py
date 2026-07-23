#!/usr/bin/env python3
"""Flame-front trajectory extraction for the channel flashback case.

For every written time in a run directory: the upstream-most x where
T > 1500 K (global leading edge + its height), the centreline front, max T,
and mean H2O. Prints a table and writes JSON. Front creep speed is fitted
over the second half of the transient.

Usage:  python3 analyze_front.py <runDir> <out.json>
Mesh coordinates are read from the run's own constant/polyMesh/points.
"""
import gzip, json, os, re, sys

RUN = sys.argv[1]
OUT = sys.argv[2]
NXC, NYC = 600, 60
T_FRONT = 1500.0

def _read(p):
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    return fh.read()

def parse_scalar(txt, n):
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n(\d+)\s*\n\(", txt)
    if not m:
        u = re.search(r"internalField\s+uniform\s+([-0-9.eE+]+)", txt)
        return [float(u.group(1))] * n
    vals = txt[m.end():].split(")", 1)[0].split()
    return [float(v) for v in vals[:n]]

def mesh_centres(run):
    lines = _read(os.path.join(run, "constant/polyMesh/points")).splitlines()
    for i, ln in enumerate(lines):
        if ln.strip().isdigit() and lines[i + 1].strip() == "(":
            npts, start = int(ln.strip()), i + 2
            break
    xs, ys = set(), set()
    for ln in lines[start:start + npts]:
        x, y, _ = ln.strip().lstrip("(").rstrip(")").split()
        xs.add(round(float(x), 12)); ys.add(round(float(y), 12))
    xn, yn = sorted(xs), sorted(ys)
    xc = [(xn[i] + xn[i+1]) / 2 for i in range(len(xn) - 1)]
    yc = [(yn[j] + yn[j+1]) / 2 for j in range(len(yn) - 1)]
    return xc, yc

xc, yc = mesh_centres(RUN)

times = []
for d in os.listdir(RUN):
    try:
        t = float(d)
        if t > 0 and os.path.isdir(os.path.join(RUN, d)):
            times.append((t, d))
    except ValueError:
        pass
times.sort()

out = []
for t, d in times:
    T = parse_scalar(_read(os.path.join(RUN, d, "T")), NXC * NYC)
    H2O = parse_scalar(_read(os.path.join(RUN, d, "H2O")), NXC * NYC)
    gx, gy = None, None
    for i in range(NXC):
        hits = [j for j in range(NYC) if T[i + NXC * j] > T_FRONT]
        if hits:
            gx = xc[i] * 1000
            gy = yc[hits[len(hits) // 2]] * 1000
            break
    cx = None
    for i in range(NXC):
        if T[i + NXC * 29] > T_FRONT or T[i + NXC * 30] > T_FRONT:
            cx = xc[i] * 1000
            break
    rec = {"t_ms": t * 1000, "x_global": gx, "y_global": gy, "x_centre": cx,
           "T_max": max(T), "H2O_mean": sum(H2O) / len(H2O)}
    out.append(rec)
    fmt = lambda v: f"{v:7.2f}" if v is not None else "   none"
    print(f"t={rec['t_ms']:6.2f} ms  global={fmt(gx)} mm  centre={fmt(cx)}  "
          f"Tmax={rec['T_max']:7.1f}  H2O={rec['H2O_mean']:.4f}")

# creep speed: fit over t >= half of covered span, only frames with a front
have = [r for r in out if r["x_global"] is not None]
speed = None
if len(have) >= 4:
    t0 = have[-1]["t_ms"] / 2
    fit = [(r["t_ms"], r["x_global"]) for r in have if r["t_ms"] >= t0]
    n = len(fit)
    sx = sum(t for t, _ in fit); sy = sum(x for _, x in fit)
    sxy = sum(t * x for t, x in fit); sxx = sum(t * t for t, _ in fit)
    speed = (n * sxy - sx * sy) / (n * sxx - sx * sx)   # mm/ms, downstream +
    print(f"\nfront velocity (fit t>={t0:.1f} ms): {speed:+.3f} m/s "
          f"({'UPSTREAM CREEP' if speed < -0.05 else 'DOWNSTREAM/WASHOUT' if speed > 0.05 else 'HOLDING'})")

with open(OUT, "w") as f:
    json.dump({"run": RUN, "front_speed_m_s": speed, "frames": out}, f)
print("wrote", OUT)
