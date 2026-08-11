# Hydrogen Boundary-Layer Flashback — Reacting-Flow CFD

A from-scratch computational study of **boundary-layer flashback (BLF)** in a
premixed hydrogen/air flame — the failure mode where a flame propagates
*upstream* through the slow near-wall flow into a burner's premixing zone.
BLF is one of the most-cited obstacles to hydrogen-capable gas turbines: H2's
high flame speed and low Lewis number make it far more prone to flashback
than natural gas.

Built on a **C++** reacting-flow CFD stack (OpenFOAM + Cantera + DeepFlame)
compiled from source on Linux, with a **Python** pipeline for chemistry
sweeps, validation, mesh/field analysis, and visualization.

> **Status: proof of concept.** This captures the BLF *mechanism* and lands
> the right order of magnitude for the onset gradient — it is **not** a
> quantitatively calibrated flashback predictor (see *Results & honest
> limitations* below). Figures and numbers here are from this project's own
> runs.

---

## Tech stack

| Layer | Tool |
|-------|------|
| Flow solver | OpenFOAM 7 (`dfLowMachFoam`, low-Mach reacting) |
| Chemistry | Cantera (finite-rate, CVODE stiff-ODE integration) |
| Framework | DeepFlame v2.0 (OpenFOAM + Cantera + libtorch) |
| Surrogate | DF-ODENet DNN chemistry model (PyTorch / libtorch) |
| Analysis | Python (NumPy, Matplotlib, Cantera-Python) |
| Env | WSL2 Ubuntu, MPI (4-rank), Git |

## What was done

1. **Toolchain from zero** — built OpenFOAM 7 + Cantera + DeepFlame (with
   libtorch) from source, resolving the gcc/ABI/dependency issues of a
   2019-era stack on a 2026 OS (`docs/install_notes.md`).
2. **Geometry & mesh** — block-structured hexahedral meshes with wall-normal
   grading resolving the near-wall boundary layer (`docs/mesh_design*.md`).
3. **Staged verification & validation** — each stage gated behind a
   quantitative check before adding physics: cold-flow Poiseuille validation
   → laminar flame speed vs Cantera → flashback onset.
4. **Two geometries** — a straight premixed channel (which, it turned out,
   *cannot* isolate classical onset — a characterized negative result) and a
   rim-anchored sudden expansion (which can).
5. **DNN chemistry benchmark** — the neural-net surrogate vs Cantera CVODE
   for accuracy and speedup (`dnn/`).

## Results & honest limitations

**Validated:**
- **Cold flow** matches the analytical Poiseuille solution to **within 0.1%**
  wall velocity gradient — the control variable the onset comparison rests on.
- **Laminar flame speed** in-solver is grid-consistent with Cantera
  (Richardson-extrapolates to the exact value; the production 50 µm mesh runs
  ~11% fast, first-order convergent — a documented bias).
- **Kinematic flame-propagation closure** predicts net upstream propagation to
  **within ~10% across 8 reacting runs** at wall gradients 4,000–12,000 s⁻¹.
- **DNN surrogate** matches CVODE chemistry to **~5 significant figures**
  (max species error 3×10⁻⁵).

**The onset comparison — where the honesty matters:**
- In the rim-anchored geometry the flashback onset brackets to
  **g_crit ≈ 12,000–13,000 s⁻¹** (flash below, hold above — a two-sided
  bracket).
- This is the **correct order of magnitude** (O(10⁴)) but **overpredicts the
  experimental stoichiometric H2/air value (~8,000–9,000 s⁻¹) by ~30–50%**
  (Kalantari & McDonell 2017, Fig. 32; original data von Elbe & Mentser).
- The gap is a **modeling-fidelity** limitation (2D confined sudden-expansion
  vs experimental axisymmetric tubes, isothermal walls, no curvature) — *not*
  a chemistry-solver error. Both CVODE and the DNN surrogate are accurate; the
  simplified geometry is the approximation.

**Scope:** single-phase, multi-component (9-species) reacting gas flow. No
sprays/multiphase, no turbulence (laminar by design), no swirl.

## Repository layout

```
case/
  twoD_channelFlashback/H2       # straight channel (confined-flashback study)
  suddenExpansion/H2             # rim-anchored geometry (onset comparison)
  contrib/twoD_boundaryLayerFlashback/H2   # packaged as a DeepFlame example
chemistry/   sL_sweep.py         # Cantera laminar-flame-speed sweeps
dnn/         benchmark + Colab notebook (DNN vs CVODE)
scripts/     mesh/field analysis + all figure generators
docs/        install notes, mesh design, decisions log, benchmark numbers,
             figures/  (validation figures, flash-vs-hold animation)
```

## Reproducing

**Prerequisite:** a working DeepFlame v2.0 build (OpenFOAM 7 + Cantera +
libtorch). This is a multi-hour source build — recipe and the 7 build quirks
are in `docs/install_notes.md`. Everything runs inside WSL2 Ubuntu; OpenFOAM
rejects paths with spaces, so copy cases to a space-free path first.

Run the packaged example case:
```bash
source /root/OpenFOAM-7/etc/bashrc
source /root/miniforge3/etc/profile.d/conda.sh && conda activate deepflame
source /root/deepflame-dev/bashrc
cp -rL case/contrib/twoD_boundaryLayerFlashback/H2 /root/runs/blf && cd /root/runs/blf
./Allrun     # blockMesh → setFields → decomposePar → dfLowMachFoam → reconstruct (~4 h, 4 cores)
```

The DNN accuracy/speedup benchmark is self-contained (`dnn/README.md`); the
GPU version runs turnkey on Colab (`dnn/Colab_DNN_benchmark.ipynb`).

## Relationship to DeepFlame

This project **uses** DeepFlame (open-source, GPL-3.0). The case in
`case/contrib/` is **prepared as a potential upstream example contribution**
— it is **not** a submitted or accepted DeepFlame contribution. See
`docs/v1_pr_draft.md`.

## References

- B. Lewis, G. von Elbe, *Stability and structure of burner flames*,
  J. Chem. Phys. **11** (1943); and *Combustion, Flames and Explosions of
  Gases* (Academic Press).
- A. Kalantari, V. McDonell, *Boundary layer flashback of non-swirling
  premixed flames*, Prog. Energy Combust. Sci. **61** (2017) 249–292.
- DeepFlame — https://github.com/deepmodeling/deepflame-dev

*Detailed decision history and validation numbers: `docs/decisions_log.md`,
`docs/benchmark_numbers.md`.*
