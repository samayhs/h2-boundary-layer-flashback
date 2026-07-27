# 2D Boundary-Layer Flashback (H2/air, sudden expansion)

A rim-anchored premixed hydrogen/air flame that undergoes **boundary-layer
flashback (BLF)** — propagating upstream into the burner along the wall
boundary layer. BLF is one of the most-cited obstacles to hydrogen-capable
gas turbines: H2's high flame speed and low Lewis number let the flame creep
back through the slow near-wall flow into premixing hardware.

## Geometry

Symmetric sudden expansion (single blockMesh, 4 blocks, 66k cells):

```
        approach channel            expansion
        H_in = 3 mm                 H_out = 6 mm
  ────►┌──────────────┐(15,4.5)┌────────────────────┐ y=6
       │  premixed    │········│  upper recirc      │ y=4.5
       │  H2/air jet  │        │       core         │
       │              │········│                    │ y=1.5
  x=0  └──────────────┘(15,1.5)└────────────────────┘ y=0
                     x=15                          x=35 mm
```

The flame anchors in the corner recirculation behind the two steps; the
near-wall tongue is then free to creep upstream into the approach channel —
the configuration the classical Lewis & von Elbe critical-velocity-gradient
criterion describes. The approach-channel wall gradient is `g = 6*Ub/H_in`.

## What it demonstrates

At the shipped operating point (Ub = 3 m/s, g = 6000 1/s, below the critical
gradient) the flame **flashes back**: it detaches from the step lip and
propagates upstream as a near-wall tongue (leading edge ~0.3-0.4 mm from the
wall, unburnt core still flowing), reaching the burner inlet in ~10 ms.

To find the flashback onset, raise the inlet velocity (edit `0/U` — both the
`internalField` scale and the `fixedProfile` inlet `u_max`/coefficient) and
re-run: the flame holds at the lip once g exceeds the critical gradient. In
this configuration the transition brackets to g_crit ≈ 12000–13000 1/s
(flash at 12000; holds at 13000 and 14000). That is the correct order of
magnitude (O(10⁴)) but ~30–50% ABOVE the experimental stoichiometric H2/air
value of ~8000–9000 1/s (Kalantari & McDonell, Prog. Energy Combust. Sci.
61 (2017), Fig. 32; original data von Elbe & Mentser). This case is a
mechanism-capturing proof of concept, not a quantitatively calibrated
flashback predictor.

## Numerics

- Solver: `dfLowMachFoam` (low-Mach reacting flow), Cantera CVODE chemistry.
- Mechanism: `H2_Li.yaml` (Li et al. 2004, 9 species) — mixture-averaged
  transport (`transportModel "Mix"`), so H2 preferential diffusion is
  captured.
- Isothermal 300 K walls (the quenching heat sink the L&vE mechanism needs);
  `pressureInletOutletVelocity` outlet (the recirculation reaches the exit);
  `waveTransmissive` pressure outlet.

## Initial condition

`0/` ships a **pre-developed cold-flow field** (`U`, `p`) so the step
recirculation that anchors the flame is already established; `T` and species
start ambient. `Allrun` calls `setFields` to ignite a slab of
complete-combustion products (T_ad ~ 2380 K) at the step lip, then runs.

## Run

```
./Allrun          # blockMesh -> setFields -> decomposePar -> solver -> reconstruct
./Allclean        # reset
```

~15 ms of physics; on 4 cores expect a few hours. Post-process the flame
front (upstream-most cell with T > 1500 K) vs. time to see the creep.
