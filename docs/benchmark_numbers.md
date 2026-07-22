# Benchmark Numbers

Validation targets this project must hit, with their sources. A target
only gets a number here once it has actually been computed or measured —
no invented placeholders.

---

## v0.6 — Lewis & von Elbe critical velocity gradient (g_crit)

**Status: numeric value NOT YET COMPUTED** — requires the Cantera
S_L(phi) sweep (chemistry work stream) to be run first.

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
