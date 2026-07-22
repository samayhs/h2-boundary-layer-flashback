# Channel geometry & mesh design (v0.3)

Case: `case/twoD_channelFlashback/H2` — straight 2D planar premixed
channel, single blockMesh hex block. Built and verified 2026-07-22
(OpenFOAM-7 blockMesh, `checkMesh -allTopology -allGeometry`: Mesh OK).

## Design-basis numbers

These are literature estimates used only to *size the domain*; the
project's actual S_L / d_q values come from the Cantera sweep (see
`docs/benchmark_numbers.md`) and supersede these for any validation
claim.

| Quantity | Value | Note |
|---|---|---|
| S_L (stoich H2/air) | ~2 m/s | literature estimate |
| d_q quenching distance | ~0.6 mm | literature estimate |
| g_crit = S_L/d_q range | ~2,000–10,000 1/s | over phi range of interest |
| nu unburnt mix | ~2.1e-5 m2/s | H2/air phi=1, 300 K |
| Flame thermal thickness | ~0.35 mm | stoich; thicker when lean |

## Geometry: H = 3 mm, L = 30 mm (10 H), z = 0.1 mm (empty)

**Channel height H = 3 mm.** Plane Poiseuille wall velocity gradient is
g = 6·U_b/H = 2000·U_b. So sweeping bulk velocity U_b = 1–5 m/s sweeps
g = 2,000–10,000 1/s — bracketing the entire Lewis & von Elbe critical
range — while Re_H = U_b·H/nu stays ≤ ~700, safely laminar. A wider
channel would need faster (transitional) flow to reach g_crit; a much
narrower one approaches the ~0.6 mm quenching gap. H = 5·d_q keeps the
flame comfortably clear of full-channel quenching.

**Length L = 30 mm.** Room for a flame held downstream plus upstream
creep observation. NOTE the laminar entrance length at Re ~700 is
~0.05·Re·H ≈ 100 mm > L, so **the v0.4 inlet BC must prescribe the
fully-developed parabolic profile** (uniform inlet would never develop
inside the domain). This is a deliberate consequence of keeping the
domain small, not an oversight.

**z = 0.1 mm, 1 cell, `empty` front/back** — standard OpenFOAM pseudo-2D;
thickness chosen same order as dx/dy so aspect ratios stay near 1.

## Resolution (600 × 60 × 1 = 36,000 cells)

**Streamwise: 600 cells, uniform 50 µm** → ~7 cells across the stoich
flame thermal thickness (lean cases: more). Same order as the shipped 1D
freely-propagating example (~45 µm average). Uniform because the flame
root travels the full length during flashback — no preferred station to
cluster on.

**Wall-normal: 60 cells, symmetric two-sided grading**, single block
using blockMesh multi-grading (verified working in OpenFOAM-7):

```
simpleGrading ( 1 ( (0.5 0.5 6) (0.5 0.5 0.16666667) ) 1 )
```

i.e. each half-channel expands from wall to centre with centre/wall cell
ratio 6.

## As-built verification (from polyMesh points audit)

| Quantity | Design intent | As built |
|---|---|---|
| dx | 50 µm uniform | 50.00 µm (min = max) |
| first wall cell dy | ~18 µm | 17.76 µm (identical both walls) |
| centre cell dy | ~106 µm | 106.57 µm |
| cells within d_q (0.6 mm) of wall | ~20 | 18 |
| max aspect ratio | < 3 | 2.815 |
| non-orthogonality / skewness | 0 (rectilinear) | 0 / 7e-13 |

checkMesh (`-allTopology -allGeometry`): all checks OK, 2 solution
directions (1 1 0), patches inlet / outlet / lowerWall / upperWall
(type wall) / frontAndBack (empty).

## Run workflow constraint (discovered here, applies to all versions)

OpenFOAM `fileName` validation **rejects paths containing spaces**, and
this project's Windows path (`...\Flashback Deep Flame\...`) has one.
Cases therefore cannot run in place under `/mnt/c`. Pattern adopted:

1. Case source-of-truth lives in the repo (`case/...`), edited on Windows.
2. To run: `cp -rL` the case to `/root/runs/<caseName>` inside WSL and
   execute there (`-L` because mechanism symlinks arrive at v0.5).
3. Generated outputs (polyMesh, time dirs, logs) stay in `/root/runs`;
   only files worth keeping get copied back into the repo explicitly.

`constant/polyMesh/` is gitignored — the mesh is fully reproducible from
`system/blockMeshDict`.
