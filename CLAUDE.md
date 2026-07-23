# H2 Backstep Flashback — DeepFlame Edition

## What this project is
Modeling flashback in a premixed H2/air backward-facing-step flame using
DeepFlame (OpenFOAM + Cantera + PyTorch), with the end goal of comparing
DeepFlame's native Cantera-CVODE chemistry against a trained neural-network
chemistry surrogate (accuracy + wall-clock speed), and packaging the whole
case as a contributed example for the DeepFlame project.

This is a NEW project, distinct from an earlier SU2/pysu2-based attempt at
the same physical problem. Do not reuse or reference that project's configs
or assumptions — this one is built on DeepFlame/OpenFOAM conventions from
scratch.

GEOMETRY DECISION (superseding the earlier backward-facing-step plan):
this project targets a portfolio proof-of-concept, not scientific fidelity
to a real swirl combustor. Given that goal, the geometry is a straight 2D
premixed channel (no step, no recirculation zone) — a Poiseuille-developing
flow with a flame held somewhere downstream, watched for upstream creep
through the near-wall boundary layer. This isolates the single mechanism
("boundary-layer flashback") cleanly, avoids conflating it with
shear-layer/recirculation transport the way a backstep would, is simpler
to mesh (one block, no seam-matching), and has a much stronger validation
target available (see below). The Cantera S_L(phi) sweep work is unchanged
and reused as-is.

## Current status — READ BEFORE DOING ANYTHING
Nothing has been built or run yet. DeepFlame is not installed. No mesh, no
case files exist. Start from zero.

## Repo / environment facts (verified, not guessed)
- Real upstream for contributions: `deepmodeling/deepflame-dev`. PRs go here.
  CORRECTED 2026-07-21 (was previously recorded backwards): verified via
  GitHub API that `deepflameCFD/deepflame-dev` is the ORIGINAL 2022 repo,
  frozen since 2022-11-14 at v0.1.0 with no releases/tags. Active
  development moved to the `deepmodeling/deepflame-dev` fork, which carries
  every release (v1.x through v2.0.0, published 2026-01-28) and was last
  pushed 2026-06-04. The old "deepflameCFD is upstream, deepmodeling is a
  mirror" note was genealogically true but development-wise backwards.
- License: GPL-3.0 — relevant for anything eventually contributed upstream.
- Latest release as of project start: v2.0 (Jan 28 2026). Confirm current
  version when actually installing, since this moves.
- Stack: OpenFOAM (flow) + Cantera (chemistry, via native SUNDIALS CVODE)
  + PyTorch/libtorch (DNN chemistry surrogate, optional/later stage).
- Relevant native solvers: `df0DFoam` (0D reactor chemistry — this is the
  native equivalent of the custom per-cell Cantera coupling the old SU2
  project had to hand-build via the python wrapper; DeepFlame does this
  natively, no custom glue code needed), `dfLowMachFoam` (low-Mach reacting
  flow, likely the main solver for this case), `dfSteadyFoam` (steady
  compressible, useful for cold-flow validation).
- DNN chemistry surrogate tooling: DFODE-kit (training), DF-ODENet (model
  architecture/checkpoint available via AIS Square). This is the native
  path for the v1.0 PINN-vs-Cantera comparison — no custom training loop
  needs to be built from scratch, though it may need adapting to H2/this
  case's conditions.

## Industry relevance
"Boundary Layer Flashback" (BLF) is the actual named industry term for
this failure mode — a flame propagating upstream along the burner wall
boundary layer, into the premixing zone, damaging components not built to
withstand that heat load. It is one of the most frequently cited stability
and safety problems in gas turbine combustor design, and a top concern in
current OEM efforts to make gas turbines hydrogen-capable, since H2's
higher flame speed and low Lewis number make BLF more severe than with
conventional hydrocarbon fuels.

Real industry validation follows the same structure this project follows:
simplified rig -> semi-empirical model -> applied to commercial hardware.
TU Delft built a BLF model on earlier TU Munich work (incorporating
laminar flame speed, boundary layer profile, Lewis number, and adverse
pressure gradient effects), validated first against academic rig data,
then applied to a scaled version of GE's Flamesheet(TM) combustor. A
separate model from the Paul Scherrer Institute (PSI) was applied to the
same combustor and correlated well against test data. Both build on the
classical Lewis & von Elbe critical-velocity-gradient framework used as
this project's v0.6 validation target. Testing simplified, atmospheric,
"removed from engine" rigs — exactly what this project does — is itself
standard industry validation practice, not an academic shortcut; e.g. one
published flashback design tool was validated against a commercial 65 kW
microturbine's combustor tested both atmospherically outside the engine
and running normally inside it.

KNOWN LIMITATION (state explicitly in any portfolio writeup): the
dominant real combustor geometry is swirl-stabilized, and swirl
combustors have a related but distinct failure mode — centerbody thermal
runaway, where the centerbody heats past a threshold and triggers
flashback via autoignition rather than pure boundary-layer creep — which
a straight channel cannot capture. Also worth noting: micromix combustor
designs (used in real H2 turbine programs, e.g. Kawasaki) are explicitly
engineered to avoid BLF altogether by design rather than mitigate it —
the industry's other major response to this problem, and the opposite
strategy from what this project studies.

SECOND KNOWN LIMITATION (discovered empirically at v0.6, 2026-07-23):
the straight premixed channel cannot isolate classical Lewis & von Elbe
boundary-layer flashback ONSET. At H = 3 mm (~5 quenching distances)
any surviving flame spans the full height, tilts, and its arc-length
(area) amplification drives net upstream propagation at every gradient
tested (g = 4000-12000 1/s, 8 runs both ignition configs, zero holds).
The kinematic closure U_f = S_L_eff*L_arc/H - Ub holds to ~10%. L&vE
g_crit describes a RIM-ANCHORED flame with only a near-wall tongue free
to move; a fully-premixed confined duct has no anchor. This is why real
BLF rigs use rim-anchored burners. Consequence: v0.6's deliverable is
the validated area-amplification model + this characterized negative
result, NOT the originally-planned g_crit match. The Cantera
g_crit(phi) table stands as the prediction for a future rim-anchored
geometry. Full record: docs/decisions_log.md (2026-07-23),
docs/benchmark_numbers.md.

## Version roadmap

**v0.1 — Local install & build verification**
Clone `deepflameCFD/deepflame-dev`, run `install.sh`/`Allwmake`, confirm
OpenFOAM + Cantera + DeepFlame build cleanly. Run one of the shipped
example cases (e.g. 1D Freely Propagating Premixed Flame) unmodified to
confirm the toolchain actually works before writing anything custom.

**v0.2 — Study analog example cases**
Read through the 1D Freely Propagating Premixed Flame and 2D Lifted
Partially Premixed Triple Flame example cases in detail — these are the
closest structural analogs to what we're building. Document their
case-directory conventions (Allrun/Allclean structure, dictionary file
layout, mechanism file format) before writing our own case.

**v0.3 — Geometry & mesh**
Straight 2D planar premixed channel (no step). Single block, wall-normal
grading on both walls for boundary-layer resolution, uniform streamwise
spacing. Built with OpenFOAM's blockMesh directly — no gmsh import needed
given the simpler topology, though gmsh remains an option if blockMesh's
grading syntax proves awkward.

**v0.4 — Cold flow validation**
No chemistry. Confirm the channel develops a proper Poiseuille-like
velocity profile and correct near-wall y+ before adding any reacting
physics. No longer targeting the Gartling backstep benchmark (geometry no
longer matches it) — instead confirm profile shape and centerline
velocity against the analytical fully-developed channel flow solution as
the pass criterion. Do not proceed to v0.5 until this passes.

**v0.5 — Reacting flow, native df0DFoam chemistry**
Real species, real finite-rate kinetics via Cantera's CVODE, using
DeepFlame's native per-cell 0D reactor coupling — this replaces the
custom pysu2 operator-split wrapper the old project needed to hand-build.
Mechanism: start with a validated small H2/O2 mechanism (Burke et al. 2012
is a reasonable default -- small, well-validated; Keromnes et al. 2013 is
the alternative if higher-pressure fidelity matters more). Confirm which
mechanism file format DeepFlame/Cantera expects and whether preferential
diffusion (Le different per species) is available in this path -- check,
don't assume.

**v0.6 — Flashback demonstration**
Perturb bulk velocity / equivalence ratio from the v0.5 baseline. Track
flame root x-position vs. time. Deliverable: onset condition + local
flow-speed-vs-flame-speed comparison near the wall.
VALIDATION TARGET: Lewis & von Elbe boundary-layer flashback theory gives
a critical velocity gradient g_crit near the wall, a function of S_L and
quenching distance, below which flashback occurs. Compute g_crit from the
existing Cantera S_L(phi) sweep and compare against the simulated onset
condition — this is the headline "matched known physics" result for the
portfolio writeup, replacing the earlier Gartling-benchmark framing.

**v0.7 — DNN chemistry surrogate**
Use DFODE-kit to train a neural-network chemistry surrogate on this case's
conditions (or adapt an existing DF-ODENet checkpoint if applicable).
Swap it in for the Cantera CVODE call in the same solver. Benchmark
accuracy (species/T error vs. Cantera ground truth) and wall-clock
speedup -- same framing as the original StateNet2 comparison.

**v1.0 — Upstream contribution**
Package the finished case as a new DeepFlame example (H2 backstep
flashback), following the Allrun/Allclean and case-directory conventions
learned in v0.2. Check `.github/` and `docs/` for CONTRIBUTING.md and PR
template before opening a PR against `deepmodeling/deepflame-dev`. Check
open issues/Discussions first in case this has already been requested or
attempted.

## Working agreement
- Prove each version's pass criterion before moving to the next.
- Verify DeepFlame/OpenFOAM/Cantera config keywords and API details
  against the actual installed docs, not assumption or memory -- this
  project follows the same discipline as the earlier one on that point.
- Commit at version boundaries.
- Treat v1.0 as a real open-source contribution: code quality, commit
  hygiene, and documentation should meet the bar of an actual PR to
  someone else's project, not just a personal script.
