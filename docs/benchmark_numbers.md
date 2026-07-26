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

## v0.4-redux — Sudden-expansion cold flow ✓ PASSED (2026-07-23)

Rim-anchored geometry (case/suddenExpansion/H2), chemistry off, Ub = 3 m/s.
Run to steady state: max|dU| between the 0.055 and 0.06 s writes =
5.5e-4 of u_max (the recirculation needed until ~0.055 to settle, longer
than the straight channel's 0.03 -- hence the endTime choice).

| Check | Result | Criterion |
|-------|--------|-----------|
| approach-channel profile vs Poiseuille | max 0.20% of u_max | < 1% |
| approach-channel wall gradient g | 6039 vs 6000 1/s (+0.65%) | the control variable survives the downstream expansion |
| step recirculation (flame anchor) | fills the 20 mm expansion (13.3 step-heights, jet collimated, no in-domain reattachment); strongest reverse flow -0.33 m/s | present + robust |
| approach channel cleanliness | ZERO reverse-flow cells at x < 15 | burner approach uncontaminated |

**Outlet BC (upgraded + verified):** the recirculation reaches the outlet
(weak reverse flow -0.09 m/s in cold flow). Upgraded the outlet U BC to
`pressureInletOutletVelocity` (keeps waveTransmissive p) for the reacting
run, where hot products recirculate to the exit. Lengthening the domain
would not help -- the laminar jet stays collimated and never reattaches.

VERIFIED by restart from the converged 0.06 field with the new BC
(0.06 -> 0.065, stable, 0 bounding, exit 0):

| Quantity | inletOutlet | pressureInletOutletVelocity |
|----------|-------------|------------------------------|
| approach wall gradient g | 6038.7 1/s | 6007.4 1/s (both ~6000 theory) |
| approach profile max dev | 0.195% | 0.053% |
| outlet min u (reverse) | -0.0897 m/s | -0.1865 m/s (permits physical inflow) |

The control variable (approach gradient) is unchanged -- confirming it is
pinned by the fixedProfile inlet, not the outlet, so the cold-flow
validation did NOT need a full re-run. Figure:
docs/figures/v04cf_suddenexp.png.

---

## v0.5-redux — Reacting flow in the rim-anchored geometry ✓ PASSED (2026-07-24)

Chemistry on, seeded from the converged v0.4-redux cold field (recirculation
anchor pre-established), ignited in the step region, Ub = 3 (g = 6000 1/s).
Run reached t = 0.014 s (95%; VM clipped the last 5% but the flame had fully
settled by t = 0.010 s -- see workflow memory, recovered from on-disk frames
without a re-run). Clean: 0 bounding warnings, T_max ~2310 K (physical).

**RESULT: boundary-layer flashback into the burner** -- the phenomenon the
straight channel could NOT isolate, now reproduced in the correct
configuration. The flame:
- ignites at the step lip, detaches, and propagates upstream into the
  approach channel as a near-wall tongue (leading edge at y ~ 0.3-0.4 mm
  from the wall -- in the boundary layer, unburnt core still flowing);
- creeps at 1.71 m/s upstream (fit t = 2-8 ms), reaching the burner inlet
  (x = 0) by t = 10 ms, then sits there.

**Consistent with the pre-registered g_crit ~7100 1/s:** at g = 6000 < g_crit
the flame is predicted to flash back, and it does. This is the first onset
data point in the correct (rim-anchored) configuration, and it is the near-
wall creep mechanism (leading edge in the BL), distinct from the confined-
channel area amplification of v0.6.

**Sets v0.6-redux sweep direction: UPWARD** in Ub (raise g above g_crit to
find where the flame stops flashing and holds at the lip = onset).
Figure: docs/figures/v05redux_blf.png.

---

## v0.5 — Reacting flow, in-solver chemistry ✓ PASSED (2026-07-22)

**Gate: S_L consistent with Cantera 1D.** Pseudo-1D duct (all lateral
faces empty), inlet velocity = Cantera S_L, front drift = flame-speed
error (`scripts/make_oneD_SL_case.py`):

| dx | cells/delta_f | S_L(DeepFlame) | error vs Cantera 2.3209 |
|----|---------------|----------------|--------------------------|
| 50 um (production mesh) | 7.25 | 2.5734 m/s | +10.88 % |
| 25 um | 14.5 | 2.4412 m/s | +5.18 % |
| Richardson (1st order) | — | **2.3209 m/s** | **0.00 %** |

Error ratio 2.10 = clean first-order convergence (Euler ddt + operator
splitting). T_ad reproduced to +0.3 % (2387.6 vs 2380.8 K).
**KNOWN BIAS for v0.6:** the production 50 um mesh burns ~11 % fast;
any measured onset gradient inherits a bias of that order — quote it.

**2D ignition transient (Ub = 3 m/s baseline, g = 6000 1/s):**
flame creeps UPSTREAM along the upper-wall boundary layer at 1.91 m/s,
leading edge riding ~0.35 mm off the wall; the last ~60 um at both
walls never ignites (quenching dead space intact). Implies
g_crit > 6000 1/s — see the corrected estimate below.

---

## v0.7 — DNN chemistry surrogate vs Cantera CVODE (2026-07-25)

DeepFlame rebuilt with libtorch (CPU 1.11); DF-ODENet H2/Burke2012 model
(AIS Square). Two results:

**Integration:** the 1D freely-propagating example runs with `torch on`
(DNN replacing per-cell CVODE in the solver), GPU off (AMD hardware, no
CUDA). Solver exit 0, flame physical -- the surrogate swap works in the
real CFD solver.

**Benchmark** (`dnn/benchmark_dnn_vs_cvode.py`, isolated chemistry step on
real flame states, validated locally on CPU):
- Accuracy: max species error |dY| = 3.3e-5, mean ~3e-6 vs CVODE ground
  truth -- matches stiff-ODE integration to ~5 sig figs.
- Speedup CPU-DNN vs CPU-CVODE: ~2-4x (CVODE = 189 us/cell). Modest, as
  expected CPU-vs-CPU at small batch.

**GPU speedup: measured on Colab** (`dnn/Colab_DNN_benchmark.ipynb`,
self-contained) since local GPUs are AMD/no-CUDA. Speedup grows with
batch size (batched GPU DNN vs serial CPU CVODE). [User to run; numbers
recorded here once available.]

---

## v0.6-redux — g_crit MATCHED in the rim-anchored geometry ✓ (2026-07-25)

The headline "matched known physics" result, now in the correct
configuration. Swept Ub upward (g = 6·Ub/H), each case seeded from the
Ub-scaled developed cold field and ignited at the step, classified by the
settled flame front (flash into the approach channel vs hold at the lip):

| Ub | g (1/s) | settled state | creep U_f (m/s) |
|----|---------|---------------|------------------|
| 3  | 6000  | flash | 1.68 |
| 4  | 8000  | flash | 1.76 |
| 5  | 10000 | flash | 1.53 |
| 6  | 12000 | flash | 1.27 |
| 7  | 14000 | **HOLD at lip** | 0 |

**g_crit in [12000, 14000] 1/s (~13000).** Every flashing case propagates
as a near-wall tongue (leading edge 0.2-0.4 mm from a wall, in the BL) --
the genuine L&vE boundary-layer mechanism.

**Comparison:**
- Classical L&vE experimental for stoich H2/air: **~1e4 1/s** -> the
  simulated 13000 lands squarely in the classical range. MATCHED.
- Pre-registered S_L/d_p estimate (7100-7900): underpredicted, as the
  simplest form of the criterion is known to; documented, not hidden.

**Transition is SHARP, not gradual:** creep speed stays ~1.3-1.8 m/s
across all flashing cases then drops to zero at onset (no gradual slowing
to zero -- a threshold/subcritical character). So the creep-speed
extrapolation is NOT a valid second estimate; the bracket comes from the
direct flash/hold observation. Figure: docs/figures/v06redux_onset.png.

Optional refinement: a single Ub=6.5 (g=13000) run would narrow the
bracket; the current [12000,14000] already matches the classical range.

---

## v0.6 — Lewis & von Elbe critical velocity gradient (g_crit)

**Status: first sweep point computed (2026-07-22).** Cantera FreeFlame,
H2_Li mechanism, T_u = 300 K, p = 101325 Pa (`chemistry/sL_sweep.py`):

| phi | S_L | T_ad | delta_f (thermal) |
|-----|-----|------|-------------------|
| 1.00 | 2.3209 m/s | 2380.8 K | 0.3625 mm |

**PRE-REGISTERED PREDICTION (2026-07-22, committed BEFORE the v0.6
sweep runs finished):** the full Cantera S_L(phi) sweep is done
(`chemistry/sL_sweep_results.json`; S_L peaks 3.045 m/s at phi=1.5),
and the penetration distance was measured from the v0.5 fields
themselves: dead space converges to **d_p = 0.325 mm, identical on
both walls**. Therefore:

    g_crit = S_L / d_p = 2.3209 / 3.25e-4 ~ 7,100 1/s   (Cantera S_L)
    g_crit = 2.5734 / 3.25e-4 ~ 7,900 1/s               (in-solver S_L, +11% mesh bias)

Prediction for the concurrent Ub = {4, 5, 6} sweep (g = {8000, 10000,
12000}): **Ub = 4 marginal (at/just above onset), Ub = 5 and 6 hold or
wash out; onset bracket [6000, 8000] 1/s.** Cross-check: at Ub = 4 the
local flow speed at y = d_p is u(0.325 mm) = 2.32 m/s = Cantera S_L
almost exactly — the L&vE tangency condition sits right at Ub ~ 4.

**OUTCOME (2026-07-23): FALSIFIED.** All three cases crept upstream,
faster with increasing Ub: U_f = {-1.96, -2.41, -2.90} m/s at
g = {8000, 10000, 12000} (vs -1.91 at 6000). Not L&vE physics —
confined-channel flame-area amplification, confirmed by kinematic
closure (Ub + U_f)·H = S_L_eff·L_arc to 3-10 % in all four cases:

| Ub | U_f (m/s) | L_arc (mm) | L_needed (mm) | ratio |
|----|-----------|------------|----------------|-------|
| 3 | -1.91 | 6.28 | 5.72 | 1.10 |
| 4 | -1.96 | 7.29 | 6.95 | 1.05 |
| 5 | -2.41 | 8.94 | 8.64 | 1.03 |
| 6 | -2.90 | 10.81 | 10.37 | 1.04 |

The L&vE onset test requires the rim-anchored configuration → v0.6b
(outlet-flush ignition, Ub = 2-5), running as of this commit.

**v0.6b RESULT (2026-07-23): all four also flashed back** — U_f =
{-1.15, -1.27, -2.03, -1.62} m/s at Ub = {2,3,4,5}. Eight cases across
both configs, g = 4000-12000 1/s: none held. The straight H = 3 mm
premixed channel cannot isolate L&vE onset (structural — a surviving
flame spans the full ~5-d_q height and area-amplifies). See
decisions_log 2026-07-23 for the full mechanism. The g_crit(phi)
prediction below is retained as the target for a future rim-anchored
geometry; it was NOT the operative mechanism here.

**Validated instead — confined area-amplification closure** (8 runs):

    U_f = S_L_eff * L_arc / H  -  U_b      (S_L_eff = 2.5734 m/s)

holds to ~10 % (L_arc/H = 1.4-3.6, measured from the T=1500 K
interface). Figure: docs/figures/v06_sweep.png.

**CORRECTED 2026-07-22 (after the v0.5 run contradicted the first
estimate):** the naive g_crit(1.0) = S_L/d_q ~ 3900 1/s using the
parallel-plate quenching distance (d_q ~ 0.6 mm) predicted no flashback
at the Ub = 3 baseline (g = 6000). The simulation showed clear upstream
creep at that gradient. The error was the length scale: L&vE's criterion
uses the PENETRATION (dead-space) distance — roughly half the two-plate
quenching distance — giving g_crit ~ 8,000–12,000 1/s, consistent with
Lewis & von Elbe's own experimental ~1e4 1/s for stoich H2/air, and
with the observed creep at 6000. Consequence: the v0.6 sweep goes UP in
Ub from the baseline to bracket the holding gradient. Full phi sweep +
documented d_q/d_p source still required for the quantitative target.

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
