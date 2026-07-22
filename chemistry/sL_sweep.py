#!/usr/bin/env python3
"""Laminar flame speed sweep for H2/air — the project's chemistry ground truth.

For each equivalence ratio phi: solve a freely-propagating adiabatic premixed
flame (Cantera FreeFlame) and record S_L, adiabatic flame temperature, and
thermal flame thickness delta_f = (T_ad - T_u)/max(dT/dx).

These numbers are the reference for:
  - v0.5: DeepFlame in-solver chemistry consistency
  - v0.6: g_crit(phi) = S_L(phi)/d_q(phi) flashback onset prediction
    (d_q source chosen at v0.6 — see docs/benchmark_numbers.md)

Usage (WSL, deepflame conda env python):
  python3 sL_sweep.py <mechanism.yaml> <phi1> [phi2 ...] [--out results.json]

Conditions fixed at the case operating point: T_u = 300 K, p = 101325 Pa.
"""
import json
import sys

import cantera as ct

TU, P = 300.0, 101325.0

def solve_flame(mech, phi):
    gas = ct.Solution(mech)
    gas.set_equivalence_ratio(phi, "H2", "O2:1.0, N2:3.76")
    gas.TP = TU, P
    f = ct.FreeFlame(gas, width=0.05)
    f.set_refine_criteria(ratio=3, slope=0.06, curve=0.12)
    f.solve(loglevel=0, auto=True)
    T = f.T
    x = f.grid
    dTdx = max((T[i+1] - T[i]) / (x[i+1] - x[i]) for i in range(len(x) - 1))
    return {
        "phi": phi,
        "S_L": float(f.velocity[0]),          # m/s
        "T_ad": float(T[-1]),                 # K
        "delta_f": float((T[-1] - TU) / dTdx),  # m, thermal thickness
        "n_grid": len(x),
    }

def main():
    args = [a for a in sys.argv[1:]]
    out = "sL_results.json"
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    mech, phis = args[0], [float(p) for p in args[1:]]
    results = []
    for phi in phis:
        r = solve_flame(mech, phi)
        results.append(r)
        print(f"phi={phi:5.2f}  S_L={r['S_L']:.4f} m/s  T_ad={r['T_ad']:7.1f} K  "
              f"delta_f={r['delta_f']*1000:.4f} mm  ({r['n_grid']} pts)")
    with open(out, "w") as f:
        json.dump({"mechanism": mech, "T_u": TU, "p": P, "results": results}, f, indent=1)
    print("wrote", out)

if __name__ == "__main__":
    main()
