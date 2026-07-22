# DeepFlame v2.0 case conventions (v0.2 study)

Documented 2026-07-22 from the two closest structural analogs to our
premixed-channel case, read in `/root/deepflame-dev/examples/`:

- **A.** `dfLowMachFoam/pytorch/oneD_freelyPropagation/H2` — 1D freely
  propagating premixed H2 flame (fuel-variant subdir layout: `C2H4/`, `H2/`)
- **B.** `dfLowMachFoam/notorch/twoD_tripleFlame/H2` — 2D lifted partially
  premixed H2 triple flame (the `notorch` lane we mirror)

Also cross-referenced: `df0DFoam/zeroD_cubicReactor/H2/cvodeIntegrator`
(run for v0.1 verification).

## 1. Directory layout & run scripts

```
caseName/
├── 0/                  # gz-compressed fields; species by NAME (H2, O2, N2, …) + T, U, p, Ydefault
├── constant/
│   ├── CanteraTorchProperties      # DeepFlame chemistry config (THE key dict)
│   ├── combustionProperties        # combustionModel laminar;
│   ├── thermophysicalProperties    # EMPTY STUB — Cantera owns all thermo in v2.0
│   └── turbulenceProperties        # simulationType laminar;
├── system/             # controlDict, blockMeshDict, fvSchemes, fvSolution, decomposeParDict [, probes/sample]
├── <mechanism>.yaml    # SYMLINK → ../../../../../mechanisms/<fuel>/<file>.yaml
├── Allrun
└── Allclean
```

- **Allrun** is minimal and uniform: source `$WM_PROJECT_DIR/bin/tools/RunFunctions`,
  then `runApplication blockMesh` → `runApplication decomposePar` →
  `runApplication mpirun -np 4 --allow-run-as-root <solver> -parallel`.
  Each step logs to `log.<app>`.
- **Allclean**: `rm log.*`, `rm -r processor*`, `rm -r constant/polyMesh`.
  (Time dirs not cleaned in these examples.)
- The pytorch 1D case's Allrun additionally wgets a DNN model zip from
  AIS Square, which also delivers `Burke2012_s9r23.yaml` — the notorch
  path never needs this.
- Case B carries unused `system/funkySetFieldsDict` / `funkySetBoundaryDict`
  (swak4Foam) that Allrun never invokes — leftovers, not a convention to copy.

## 2. constant/CanteraTorchProperties — the DeepFlame dict

```
chemistry            on;
CanteraMechanismFile "ES80_H2-7-16.yaml";   // resolved relative to case root
transportModel       "Mix";                 // Cantera: "Mix" | "Multi" | "UnityLewis"
odeCoeffs { "relTol" 1e-6; "absTol" 1e-10; }   // CVODE tolerances
inertSpecie          "N2";
splittingStrategy    off;
TorchSettings        { torch off; }         // notorch lane: this line is the ENTIRE difference
loadbalancing        { active true; log false; algorithm allAverage; }  // alt: headTail
```

- Torch variant adds inside `TorchSettings`: `GPU`, `log`, `torchModel`,
  `frozenTemperature` (cells below this skip DNN → direct integration),
  `inferenceDeltaTime`, `coresPerNode`. Nothing outside that block changes.
- `transportModel "Mix"` = Cantera mixture-averaged → **per-species
  diffusivities, so preferential diffusion of H2 is captured natively**
  (answers CLAUDE.md's v0.5 open question; `UnityLewis` also available
  for sensitivity checks; `Multi` for full multicomponent).
- Runtime error `Chemical mechanism "X" doesn't exist!` almost always
  means the mechanism symlink dangles (see §4).

## 3. Solver & numerics conventions (dfLowMachFoam, laminar premixed)

- **controlDict** (1D): `deltaT 1e-6; adjustTimeStep off; endTime 0.002;`
  `writeControl adjustableRunTime; writeInterval 1e-4; writeCompression on;`
  solver = `dfLowMachFoam`.
- **fvSchemes**: `Euler` ddt; `Gauss linear` grad; div: `limitedLinearV 1`
  for U, `limitedLinear01 1` for species (`div(phi,Yi)`, `div(phi,Yi_h)`),
  `limitedLinear 1` for h/ha/K/k/epsilon; `div(hDiffCorrFlux) Gauss cubic`
  (DeepFlame-specific enthalpy diffusion-correction term); laplacian/snGrad
  `orthogonal` (fine for rectilinear blockMesh meshes).
- **fvSolution**: `rho.*` diagonal; `p` PCG/DIC (tol 1e-6, relTol 0.01);
  `U|h|k|epsilon` and `Yi` PBiCGStab/DILU; `*Final` variants with relTol 0
  (YiFinal tightened to 1e-7). PIMPLE: `momentumPredictor yes;
  nOuterCorrectors 1; nCorrectors 2; nNonOrthogonalCorrectors 0;` (≈PISO).
- **decomposeParDict**: `method scotch; numberOfSubdomains 4;`

## 4. Mechanism files

- Format: **Cantera 2.6 YAML** (`ctml2yaml` output): `phases:` block declaring
  species list, `thermo: ideal-gas`, `transport: mixture-averaged`,
  `kinetics: gas`; species as NASA7 polynomials; then `reactions:` list.
- Shipped in repo `mechanisms/<fuel>/`, **symlinked into cases with a
  relative link** — `cp -r` of a case breaks it (v0.1 lesson: use `cp -rL`).
- `mechanisms/H2/` inventory: `ES80_H2-7-16.yaml` (7 species/16 rxn reduced —
  what both analog cases run), `H2_Li.yaml` (Li et al. 2004), `H2_Ja.yaml`
  (Jachimowski), `H2_AR.yaml`, plus `libtorchDNN/`.
- **v0.5 note:** Burke et al. 2012 (CLAUDE.md's default) is NOT in-repo;
  it arrives only via the AIS-Square DNN bundle (`Burke2012_s9r23.yaml`,
  9 species / 23 rxn). In-repo `H2_Li.yaml` is the well-validated
  alternative if we want to avoid that download; decide at v0.5.

## 5. Mesh & fields conventions

- **blockMesh only**, `convertToMeters 0.001` (dimensions in mm).
- Pseudo-1D/2D via `empty` patch type on the out-of-plane (and 1D lateral)
  faces. 1D flame: 40 mm, `(880 1 1)` cells, two-zone streamwise
  `simpleGrading` (55 % of length at ratio 0.625, then 45 % at ratio 2 —
  fine cells clustered where the flame sits). 2D triple flame: three
  stacked blocks `(500×110/80/110)`, vertices generated by `#codeStream`.
- **Initial fields are pre-baked** nonuniform lists in `0/` (an already-
  computed flame profile: T ramps 500 → 2485.8 K; species profiles match) —
  no setFields step. Our channel case will need its own ignition strategy
  (patched hot slab via setFields, or map a 1D solution).
- Species fields exist per species name + `Ydefault` (fallback for
  unlisted species, uniform 0).
- **BC pattern (1D flame):** inlet `fixedValue` U (5.36 m/s ≈ holds flame
  against S_L) + `fixedValue` T/species + `zeroGradient` p; outlet
  `zeroGradient` U/T/species + **`waveTransmissive` p (gamma 1.4,
  101325)** — non-reflecting, the low-Mach standard here.

## 6. Direct implications for our channel case (v0.3+)

1. Copy case skeleton + Allrun/Allclean shape from the **notorch 2D case**;
   keep the empty `thermophysicalProperties` stub, `combustionModel laminar`,
   `simulationType laminar`.
2. `CanteraTorchProperties` = §2 with `torch off`, `transportModel "Mix"`.
3. Mechanism: symlink (in-tree) or hard copy (out-of-tree runs) from
   `mechanisms/H2/`; candidate default `H2_Li.yaml` pending v0.5 decision.
4. blockMesh in mm; channel = single hex block, `empty` front/back;
   wall-normal `simpleGrading` both walls (2D analog of the 1D case's
   streamwise grading); walls become `type wall` patches (neither analog
   has walls — our BL resolution/y+ work is new ground, per v0.4).
5. Numerics: adopt §3 wholesale as the starting point; revisit
   `orthogonal`→`corrected` only if we ever leave rectilinear meshes.
6. Cold-flow (v0.4) can reuse the same case with `chemistry off;`.
