# Rim-anchored geometry & mesh design (v0.3-redux)

Case: `case/suddenExpansion/H2`. Supersedes the straight channel
(`case/twoD_channelFlashback/`) **for the L&vE onset comparison only** —
the straight-channel case and its v0.6 confined area-amplification result
are retained as a completed, valid finding (see docs/decisions_log.md,
2026-07-23).

Built and verified 2026-07-23 (blockMesh + checkMesh: Mesh OK).

## Why a new geometry

v0.6 established that a straight premixed channel cannot isolate classical
Lewis & von Elbe boundary-layer flashback: with no flame anchor, any
surviving flame spans the full height and area-amplifies. L&vE g_crit
describes a flame **anchored at a burner rim**, with only the near-wall
tongue free to advance. This geometry supplies that anchor.

## Configuration: symmetric sudden expansion

```
              approach channel                 expansion
              H_in = 3 mm                       H_out = 6 mm
   inlet  ┌───────────────────┐(15,4.5)┌──────────────────────┐ y=6
   ──────►│                   │        │   upper recirc        │
          │   (Poiseuille)    │········│························│ y=4.5  <- shear
          │                   │        │        core           │
          │                   │········│························│ y=1.5  <- shear
          │                   │(15,1.5)│   lower recirc        │
          └───────────────────┘        └──────────────────────┘ y=0
        x=0                  x=15                             x=35
```

- **Approach channel** H_in = 3 mm, x ∈ [0, 15], y ∈ [1.5, 4.5]. Same
  height as the straight channel, so the wall gradient control variable is
  unchanged: **g = 6·U_b/H_in = 2000·U_b**. This is where BLF happens.
- **Expansion** H_out = 6 mm (expansion ratio ER = 2, step s = 1.5 mm each
  side), x ∈ [15, 35]. The flame anchors in the corner recirculation behind
  the two steps.
- **The onset experiment (v0.6-redux):** ignite/anchor the flame at the
  steps, then sweep U_b **downward**. At high U_b the flame is pinned at the
  lip; as U_b drops below the critical value the near-wall tongue penetrates
  **upstream into the approach channel** along its wall — boundary-layer
  flashback into the burner. The threshold U_b gives the simulated g_crit,
  compared against S_L/d_p from the Cantera sweep.

## Design choices

- **ER = 2, not 3:** strong enough recirculation to anchor the flame while
  keeping the cell count moderate (66k vs ~108k at ER=3). Revisit if the
  anchor proves unstable.
- **Symmetric (two-sided) expansion, not a single backward-facing step:**
  preserves the top/bottom symmetry the project has exploited throughout
  (two identical walls, g equal on both), and gives two independent
  flashback observations per run.
- **Approach length 15 mm (5 H_in):** developed flow with a prescribed
  parabolic inlet (entrance length ≫ domain, as before — inlet BC prescribes
  the profile; only the profile origin moved from y=1.5 to y=3 mm).
- **Expansion length 20 mm:** room for the anchored flame plus venting
  through the waveTransmissive outlet.

## Mesh (66,000 cells, 4 blocks)

| Block | x-range | y-range | cells | grading |
|-------|---------|---------|-------|---------|
| approach channel | 0–15 | 1.5–4.5 | 300×60 | uniform x; symmetric two-sided y (first cell 17.76 µm) |
| middle expansion | 15–35 | 1.5–4.5 | 400×60 | same y-grading (fine toward shear layers) |
| lower step | 15–35 | 0–1.5 | 400×30 | fine at y=0 wall and y=1.5 shear |
| upper step | 15–35 | 4.5–6 | 400×30 | fine at y=6 wall and y=4.5 shear |

- Δx = 50 µm throughout (flame-thickness resolution, as v0.3).
- Approach-channel wall grading reused verbatim from v0.3 — first wall cell
  17.76 µm, ~18 cells in the 0.6 mm quenching layer.

## As-built verification (checkMesh)

- 66,000 cells, Mesh OK. Max aspect ratio 2.82 (same as v0.3 — grading
  well-behaved across the multi-block seams). Non-orthogonality max 0,
  max skewness ~1×10⁻¹². Max cell openness 2×10⁻¹⁶.
- Patches: inlet (60), outlet (120), walls (1460 = 300+300 approach +
  30+30 step faces + 400+400 expansion), frontAndBack (132000, empty).
- Multi-block seams (approach↔middle at x=15; step↔middle at y=1.5/4.5)
  matched conformally — cell counts align on every shared edge.

## Reuse from the straight-channel case

Copied unchanged (geometry-independent): all numerics dicts (fvSchemes,
fvSolution, controlDict, decomposeParDict), chemistry
(CanteraTorchProperties → H2_Li), constant/g + stubs, and the 0/ scalar
fields (T isothermal 300 K walls, p waveTransmissive outlet, species). Only
`0/U` (inlet profile origin) and `system/blockMeshDict` are new; the copied
fields had their `lowerWall`/`upperWall` patches merged into the single
`walls` patch. The +11% in-solver S_L mesh-bias calibration from the v0.5
1D study carries over (same Δx, same mechanism).
