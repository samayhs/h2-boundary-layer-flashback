#!/usr/bin/env python3
"""Scale a seeded 0/U field (from the Ub=3 converged cold flow) to a new Ub,
and update the fixedProfile inlet to match. Laminar developed flow scales
linearly with Ub, so (Ub/3) * (Ub=3 field) is a near-exact IC for the new Ub
-- avoids a startup transient (and the hysteresis risk of a flame flashing
during it).

Usage: python3 scale_seed.py <runDir> <Ub>
"""
import gzip, os, re, sys

RUN = sys.argv[1]
UB = float(sys.argv[2])
f = UB / 3.0
umax = 1.5 * UB
coeff = umax / (0.0015 ** 2)

gz = f"{RUN}/0/U.gz"
plain = f"{RUN}/0/U"
src = gz if os.path.exists(gz) else plain
s = gzip.open(src, "rt").read() if src.endswith(".gz") else open(src).read()

# scale internalField nonuniform vector list
m = re.search(r"(internalField\s+nonuniform\s+List<vector>\s*\n[0-9]+\s*\n\()", s)
start = m.end()
depth = 1
i = start
while depth:
    if s[i] == "(":
        depth += 1
    elif s[i] == ")":
        depth -= 1
    i += 1
body = s[start:i - 1]

def scale_vec(mo):
    x, y, z = (float(v) for v in mo.group(1).split())
    return f"({x*f:.7g} {y*f:.7g} {z*f:.7g})"

new_body = re.sub(r"\(([-0-9.eE+ ]+)\)", scale_vec, body)
s = s[:start] + new_body + s[i - 1:]

# update inlet fixedProfile polynomial: constant term = umax (exponent 0 0 0),
# x^2 term = -coeff (exponent 2 0 0). Whitespace-robust regex (OpenFOAM may
# rewrite the spacing when it saves the seeded field).
s, n0 = re.subn(r"\(\(\s*[-0-9.eE+]+\s+0\s+0\)\s*\(\s*0\s+0\s+0\)\)",
                f"(({umax:g} 0 0) (0 0 0))", s)
s, n2 = re.subn(r"\(\(\s*[-0-9.eE+]+\s+0\s+0\)\s*\(\s*2\s+0\s+0\)\)",
                f"((-{coeff:.7g} 0 0) (2 0 0))", s)
assert n0 == 1 and n2 == 1, f"inlet profile update failed: matched {n0} umax, {n2} coeff terms"

# write plain, drop gz so the scaled field is the one read
open(plain, "w").write(s)
if os.path.exists(gz):
    os.remove(gz)
print(f"scaled 0/U by {f:.4f} for Ub={UB}; inlet umax={umax:g} coeff={coeff:.7g}")
