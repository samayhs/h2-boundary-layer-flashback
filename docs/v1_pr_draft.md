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
  g_crit ~ 12000-14000 1/s, matching the classical Lewis & von Elbe
  experimental range for stoichiometric H2/air (~1e4 1/s).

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

## Open questions to confirm before submitting
- **Author identity:** the PR opens publicly under the samayhs GitHub
  account. OK?
- **Mechanism:** ship `H2_Li.yaml` as a symlink (convention) vs. in-case copy
  (self-contained). Recommend symlink for the PR.
- **Operating point:** ship the flashing case (Ub=3, demonstrates BLF) vs. a
  holding case the user perturbs. Recommend the flashing case (shows the
  phenomenon immediately).
