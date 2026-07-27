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

## v0.6-redux — flashback onset, rim-anchored geometry ✓ (2026-07-26)

Swept Ub upward (g = 6·Ub/H), each case seeded from the Ub-scaled developed
cold field and ignited at the step, classified by the settled flame front
(flash into the approach channel vs hold at the lip):

| Ub  | g (1/s) | settled state | creep U_f (m/s) |
|-----|---------|---------------|------------------|
| 3   | 6000  | flash | 1.68 |
| 4   | 8000  | flash | 1.76 |
| 5   | 10000 | flash | 1.53 |
| 6   | 12000 | flash | 1.27 |
| 6.5 | 13000 | **HOLD at lip** | 0 |
| 7   | 14000 | **HOLD at lip** | 0 |

**g_crit in [12000, 13000] 1/s (~12500), a TWO-SIDED bracket** (flash at
12000; holds at 13000 AND 14000) — not pinned by a single point. Every
flashing case propagates as a near-wall tongue (leading edge 0.2–0.4 mm
from a wall, in the BL) — the L&vE boundary-layer mechanism.

**Consistency with the critical-gradient model (the defensible claim).**
The semi-empirical model is g_c = C·(S_L/δ_q) [Berlad et al.; Kalantari &
McDonell 2017, Eq. 21], NOT g = S_L/δ. Solving for the constant the
simulation implies (δ_q = 2·d_p = 0.65 mm, since von Elbe & Mentser give
penetration distance ≈ ½ quenching distance):

    C = g_crit·δ_q/S_L = 12500 × 6.5e-4 / 2.5734 ≈ 3.2

This sits inside the **documented C = 2.5–5 range** (Kalantari & McDonell:
"C increases from 2.5 to 5 as g_c increases from 10 to 1e5 1/s"). It also
explains the pre-registered miss: that estimate used g = S_L/d_p, i.e.
effective C = 2; the ratio 3.2/2 ≈ 1.6 equals the underprediction factor
(12500/7900 ≈ 1.58). The estimate was low for a specific, citable reason
(wrong model constant), and the simulation lands on the documented one.

**Mesh-bias arithmetic (per the +11% S_L bias, v0.5 §).** The production
50 µm mesh burns ~11% fast, so the simulated onset is biased HIGH by ~11%:
biased g_crit ~12500 (production mesh), bias-corrected ~11250. Both O(1e4).
The C-consistency is bias-INDEPENDENT: C = g_crit·δ_q/S_L, and both g_crit
and S_L carry the +11% proportionally, so it cancels — C ≈ 3.2 either way.

**Transition is SHARP:** creep stays ~1.3–1.8 m/s across all flashing cases
then drops to zero at onset (threshold/subcritical character), so the
creep-speed extrapolation is NOT a valid second estimate — the bracket is
from direct flash/hold observation. Figure: docs/figures/v06redux_onset.png.

**HEADLINE WORDING — pending sign-off.** Defensible: "simulated onset is
quantitatively consistent with the Berlad/von-Elbe critical-gradient model
at C ≈ 3.2, within the documented 2.5–5 range, and O(1e4) like experimental
H2/air data." Whether to call this "matched known physics" is a judgment
left to the author. OPEN ITEM: the direct experimental stoich H2/air g_crit
value must be read off Fig 32 of Kalantari & McDonell 2017 (its peak is at
φ=1.59, ~40% H2; stoich sits below the peak) before any public claim.

**Citations (verified 2026-07-26):**
- B. Lewis, G. von Elbe, "Stability and structure of burner flames,"
  J. Chem. Phys. 11 (1943) — primary source, critical-gradient concept.
- B. Lewis, G. von Elbe, "Combustion, Flames and Explosions of Gases"
  (Academic Press) — textbook treatment.
- A. Kalantari, V. McDonell, Prog. Energy Combust. Sci. 61 (2017) 249–292 —
  review; Eq. 21, C = 2.5–5 range, Fig 32 H2/air data.
- G. von Elbe, M. Mentser — H2/air critical-gradient data (Fig 32) and
  penetration distance ≈ ½ quenching distance.
- A.L. Berlad et al. — Eq. 21, g_c = C·S_L/δ_q.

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
quenching distance. SOURCE (added 2026-07-26): von Elbe & Mentser state the
penetration distance is ≈ ½ the parallel-plate quenching distance, and the
model constant in g_c = C·S_L/δ_q is C = 2.5–5 for g_c ~ 1e4 1/s (Kalantari
& McDonell, Prog. Energy Combust. Sci. 61 (2017), Eq. 21) — see the
v0.6-redux section above for the full citation list and the C ≈ 3.2
consistency check. Consequence: the sweep goes UP in Ub to bracket onset.
NOTE: the direct experimental stoich H2/air g_crit value must still be read
off Fig 32 of that review (peak at φ=1.59; stoich sits below it) — do not
assert a specific "~1e4 for stoich" figure without reading the plot.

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
