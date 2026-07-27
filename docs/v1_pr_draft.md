# v1.0 upstream PR — prepared draft (NOT yet submitted)

Target: `deepmodeling/deepflame-dev` (the active fork carrying all releases).
No CONTRIBUTING.md or PR template exists in the repo; standard OSS etiquette
applies. Searched issues + PRs for "flashback"/"boundary layer" — none exist,
so this is a novel contribution.

## Proposed PR title
`Add 2D boundary-layer flashback tutorial (H2/air, sudden expansion)`

## Proposed PR body

---
### What

A new `dfLowMachFoam` tutorial: **boundary-layer flashback (BLF)** of a
premixed H2/air flame in a rim-anchored sudden-expansion geometry.

Path: `examples/dfLowMachFoam/notorch/twoD_boundaryLayerFlashback/H2`

### Why

BLF — a premixed flame propagating upstream into the burner along the wall
boundary layer — is one of the most-cited obstacles to hydrogen-capable gas
turbines, and DeepFlame currently ships no example of it. This case fills
that gap with a compact (66k-cell, single-block-per-region) tutorial.

### What it demonstrates

At the shipped operating point (Ub = 3 m/s, wall gradient g = 6000 1/s) the
flame anchors at the expansion lip, then flashes back as a near-wall tongue
into the approach channel — reaching the inlet in ~10 ms. Raising Ub moves
the case through the flashback onset: the flame holds at the lip once g
exceeds the critical gradient.

### Validation

- **Laminar flame speed:** the in-solver S_L is grid-consistent with Cantera
  (Richardson-extrapolated to the Cantera value; the shipped 50 um mesh runs
  ~11% fast, first-order convergent — documented).
- **Flashback onset:** sweeping Ub, the critical gradient brackets to
  g_crit ~ 12000-13000 1/s (flash <=12000, holds >=13000). This is the
  correct order of magnitude (O(1e4)) but ~30-50% ABOVE the experimental
  stoichiometric H2/air value (~8000-9000 1/s; Kalantari & McDonell,
  Prog. Energy Combust. Sci. 61 (2017) Fig. 32; original data von Elbe &
  Mentser). A mechanism-capturing proof of concept, not a calibrated
  predictor.

### How tested

Runs end-to-end via `./Allrun` (blockMesh -> setFields -> decomposePar ->
dfLowMachFoam -> reconstructPar) and resets via `./Allclean`. Uses the
in-repo `H2_Li.yaml` mechanism (mixture-averaged transport) and Cantera
CVODE chemistry (notorch lane).
---

## Files added (relative to repo root)
```
examples/dfLowMachFoam/notorch/twoD_boundaryLayerFlashback/H2/
  0/{U,p,T,H2,O2,N2,H2O,Ydefault}   # U,p pre-developed cold flow; rest ambient
  constant/{CanteraTorchProperties,combustionProperties,thermophysicalProperties,
            turbulenceProperties,g,sprayCloudProperties}
  system/{blockMeshDict,setFieldsDict,controlDict,fvSchemes,fvSolution,decomposeParDict}
  H2_Li.yaml            # -> replace with a symlink to ../../../../../mechanisms/H2/H2_Li.yaml to match convention
  Allrun  Allclean  ReadMe.md
```

## Submission steps (each is an EXTERNAL action — awaiting explicit go-ahead)

1. `gh repo fork deepmodeling/deepflame-dev --clone=false` (creates a public
   fork under samayhs).
2. Clone the fork, `git checkout -b add-boundary-layer-flashback-tutorial`.
3. Copy the example into `examples/dfLowMachFoam/notorch/twoD_boundaryLayerFlashback/`,
   swap the in-case `H2_Li.yaml` for the relative symlink.
4. Gzip the `0/` fields to match the other examples (they ship `*.gz`).
5. Commit, push to the fork.
6. `gh pr create --repo deepmodeling/deepflame-dev` with the title/body above.

## PR REQUIREMENTS (verified 2026-07-26)

**Formal requirements: essentially none.** No CONTRIBUTING.md, CLA, DCO,
sign-off, issue/PR templates, or code of conduct anywhere in the repo. It
is a research-group repo; external contributors (varied usernames) get
merged readily.

**Target branch: `master`** (the default branch; NOT `main`/`master` — it
is literally `master`). CI (`CPU_inferencce_validation.yml`) triggers on PRs
to `master`.

**CI does NOT gate this example.** The workflow runs on a self-hosted GPU
runner `if: github.repository_owner == 'deepmodeling'`, so it does not run on
forks. It builds DeepFlame and runs the `test/` ctest suite — NOT all
examples. New examples are not registered in CI, so ours won't be
auto-validated (nor blocked) by it.

**The de-facto structure — from merged PR #584 "Add H2 EVO case in notorch"
(the near-exact analog, +843/-0, 27 files, merged with 1 review / 0
comments / EMPTY body):**
- `examples/dfLowMachFoam/notorch/<caseName>/H2/`
- `0/*.gz` — fields shipped **gzip-compressed** (we currently ship
  uncompressed -> gzip them to match).
- `constant/` + `system/` dicts — same set we have.
- Mechanism yaml shipped as a **real in-case file** (Burke2012_s9r23.yaml),
  NOT a symlink. => our in-case `H2_Li.yaml` copy is CORRECT (resolves the
  earlier symlink-vs-copy question: copy, matching #584).
- `Allrun` + `Allclean`. **No ReadMe** in #584 — ours is a value-add, not
  required.

**How our prepared example measures up:** structure matches #584 exactly.
- (1) `0/` fields gzipped ✓ (done 2026-07-26, U 1.8MB->0.6MB).
- (2) mechanism as in-case real file ✓ — #584 shipped Burke2012_s9r23.yaml
  the same way, so the copy is CORRECT, not an open item (earlier
  symlink-vs-copy question resolved: copy).
- (3) target `master` — set at PR time (not yet done).
- (4) fresh-checkout `./Allrun` convergence ✓ verified (ran to 0.015,
  flashed to inlet x=0.28mm, allrun_exit=0).
- (5) ReadMe + thorough body kept as positive differentiators.

**VALIDATION HONESTY (updated 2026-07-26 after reading Fig 32).** The
simulated onset g_crit ~12000-13000 1/s OVERPREDICTS the experimental
stoichiometric H2/air value (~8000-9000 1/s, Fig 32) by ~30-50% and sits
at/above the experimental peak (~11000 at phi=1.59). Correct order of
magnitude, NOT a quantitative match. The PR body must state this honestly
(see the revised wording below) -- do NOT claim "matched known physics".

## Open questions to confirm before submitting
- **Author identity:** the PR opens publicly under the samayhs GitHub
  account. OK?
- **Mechanism:** ship `H2_Li.yaml` as a symlink (convention) vs. in-case copy
  (self-contained). Recommend symlink for the PR.
- **Operating point:** ship the flashing case (Ub=3, demonstrates BLF) vs. a
  holding case the user perturbs. Recommend the flashing case (shows the
  phenomenon immediately).
