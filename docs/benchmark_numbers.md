# Benchmark Numbers

Validation targets this project must hit, with their sources. A target
only gets a number here once it has actually been computed or measured —
no invented placeholders.

---

## v0.4 — Cold-flow Poiseuille validation ✓ PASSED (2026-07-22)

**Setup.** dfLowMachFoam, chemistry off, stoich H2/air mixture at 300 K /
101325 Pa, Ub = 3 m/s prescribed as the analytic parabolic profile at the
inlet (`fixedProfile` polynomial; entrance length ≈ 100 mm > L makes
in-domain development impossible by design — see docs/mesh_design.md).
Run to t = 0.03 s (3 flow-throughs); steady to 2.2e-6 of u_max between
the 0.02 and 0.025 s writes.

**Pass criterion:** profile shape and centerline velocity vs. analytical
fully-developed channel solution u(y) = 4.5 − 2e6·(y − 0.0015)² m/s.

| Quantity | Simulated | Reference | Deviation |
|---|---|---|---|
| profile max error (outlet col) | — | — | 4.2e-4 of u_max |
| profile L2 error (outlet col) | — | — | 1.6e-4 of u_max |
| centreline u (mid-row height) | 4.4962 m/s | 4.4943 m/s | +0.04 % |
| wall gradient g, lower wall | 5996.1 1/s | 6000 (theory) / 5982.2 (discrete) | −0.07 % / +0.23 % |
| wall gradient g, upper wall | 5996.1 1/s | same | identical to lower — symmetric |
| max transverse velocity | 1.2e-4 m/s | 0 | 2.8e-5 of u_max |
| bulk velocity in → out | 3.0003 → 3.0009 m/s | 3.0 | +0.03 % |

The wall-gradient agreement matters most: g = du/dy|wall is the exact
quantity the v0.6 flashback onset comparison is built on, and the solver
reproduces it to 0.1 % on the flashback-resolution mesh.

---

## v0.6 — Lewis & von Elbe critical velocity gradient (g_crit)

**Status: first sweep point computed (2026-07-22).** Cantera FreeFlame,
H2_Li mechanism, T_u = 300 K, p = 101325 Pa (`chemistry/sL_sweep.py`):

| phi | S_L | T_ad | delta_f (thermal) |
|-----|-----|------|-------------------|
| 1.00 | 2.3209 m/s | 2380.8 K | 0.3625 mm |

Implications locked in: mesh gives 7.25 cells across delta_f (50 um
streamwise); with the d_q ~ 0.6 mm literature estimate,
g_crit(1.0) ~ 3900 1/s < 6000 1/s at the Ub = 3 m/s baseline, so the
baseline is predicted NOT to flash back. Full phi sweep + documented
d_q source: v0.6.

**The target.** Classical Lewis & von Elbe boundary-layer flashback
theory: a premixed flame flashes back along a wall when the local wall
velocity gradient falls below a critical value

    g_crit = S_L / d_q

where `S_L` is the laminar flame speed of the mixture and `d_q` is the
quenching (penetration) distance. If the flow's near-wall velocity
gradient g = du/dy|_wall < g_crit, the flame propagates upstream through
the boundary layer (flashback); above it, the wall quenching outruns the
flame and it holds or blows off.

**How the number will be produced.**
1. Run the Cantera S_L(phi) sweep for H2/air at this case's operating
   pressure and unburnt temperature (reusing the sweep methodology
   carried over per CLAUDE.md).
2. Obtain quenching distance d_q per phi — either from Cantera flame
   thickness/quenching correlations or published H2/air quenching data
   (source to be documented here when chosen).
3. Tabulate g_crit(phi) = S_L(phi) / d_q(phi) over the sweep range.

**How it will be used (pass criterion).** The v0.6 flashback
demonstration perturbs bulk velocity / equivalence ratio from the v0.5
baseline and tracks the flame-root x-position over time. The simulated
onset condition (the wall velocity gradient at which upstream creep
begins) must be compared against g_crit(phi) from the table above.
Agreement within a documented tolerance is the headline "matched known
physics" result for the portfolio writeup.

**Context.** The same L&vE critical-velocity-gradient framework
underlies the TU Delft and PSI boundary-layer-flashback models applied
to GE's Flamesheet(TM) combustor (see CLAUDE.md, "Industry relevance").
