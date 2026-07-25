# Decisions Log

Running log of project decisions that changed course or corrected the
record. Newest entries at the top.

---

## 2026-07-25 — v0.6-redux: g_crit MATCHED (headline result)

The rim-anchored sudden-expansion geometry delivered the "matched known
physics" result the straight channel could not. Ub swept upward, settled
flash/hold classification: g = 6000-12000 all flash into the burner
(near-wall creep), g = 14000 holds at the lip. g_crit in [12000, 14000]
1/s (~13000), matching the classical L&vE experimental ~1e4 1/s for
stoich H2/air. The pre-registered S_L/d_p estimate (7100-7900)
underpredicted (known limitation of the simplest criterion form); the
sim, blind to that, matched the real experimental range. Transition is
sharp (creep ~1.3-1.8 m/s up to onset then holds), so no valid
creep-extrapolation g_crit; the bracket is from direct observation.
Full data: benchmark_numbers.md; figure v06redux_onset.png.

---

## 2026-07-23 — RETROSPECTIVE: why the geometry mismatch wasn't caught at framing

The v0.6 finding (straight premixed channel can't isolate L&vE onset) was
a FRAMING-level error made at D1, catchable before any code — not a
meshing or numerics bug. Recording it explicitly so the process gap is
part of the record, not just the physics.

**What was missed:** L&vE g_crit assumes a RIM-ANCHORED flame (held at a
burner port, products venting, only a near-wall tongue free to advance).
The straight premixed channel has no anchor, so a surviving flame spans
the full height and area-amplifies. The physical-parameter checks against
the theory (S_L, quenching distance, cold walls, preferential diffusion)
were all done carefully — but the CONFIGURATION/boundary-condition
assumptions of the validation experiment were never checked against our
setup. Verified the keywords, missed the configuration.

**Why it survived to v0.6:** every earlier gate passed on its own terms
(mesh OK, cold flow = Poiseuille, S_L = Cantera) — none tested
geometry-against-theory-configuration, which is invisible until the
flashback experiment actually runs. Additionally, at v0.5 there was a
weak early signal (baseline flashed back when predicted not to) that was
rationalized by correcting the g_crit ESTIMATE instead of questioning the
configuration; the unambiguous tell (creep speeding up with gradient)
needed the v0.6 sweep to see.

**Process fix adopted going forward:** for every validation target, add a
framing-stage check that the experimental CONFIGURATION (anchoring,
boundary conditions, what is held vs free) matches what the theory
assumes — not just the physical parameters. One sentence at v0.0 ("L&vE
assumes a rim-anchored flame; our channel has none") would have caught
this before any mesh was built.

**Decision:** redirect to a rim-anchored SUDDEN-EXPANSION geometry
(v0.3-redux). All prior results are RETAINED — the confined-channel
area-amplification model (8 runs) stands as a completed, valid finding in
its own right; the new geometry is additive (new case dir
case/suddenExpansion/, new docs), not a replacement.

---

## 2026-07-23 — v0.6a prediction FALSIFIED; experiment redesigned (v0.6b)

The pre-registered prediction (commit 7a76150: onset bracket
[6000, 8000] 1/s, Ub=4 marginal, Ub=5,6 hold) was wrong in an
instructive way: ALL of Ub={4,5,6} crept upstream, and FASTER with
increasing Ub (-1.96, -2.41, -2.90 m/s vs -1.91 at Ub=3). Rising creep
speed with rising wall gradient is backwards from L&vE onset behaviour,
so a different mechanism dominates.

**Mechanism identified and quantitatively confirmed:** confined-channel
flame-area amplification. The tilted front's consumption scales with its
arc length; faster flow tilts it longer; a global kinematic balance
(Ub + U_f)·H = S_L_eff·L_arc closes to 3-10 % across all four cases
(L_arc measured from the T=1500 K interface, S_L_eff = 2.5734 the
validated in-solver value). Full-width ignition INSIDE a confined
channel therefore measures area-amplified flashback — not the
rim-anchored near-wall competition that the L&vE g_crit describes.
Classical g_crit experiments hold the flame at an open port with the
burnt side venting; onset concerns only the boundary-layer edge.

**Redesign (v0.6b):** ignition slab moved flush against the outlet
(x = 27.5-30 mm). Products vent through the waveTransmissive outlet,
the front washes against the exit and can only re-enter through the
wall boundary layer — the rim-stabilized configuration the theory is
about. Sweep relaunched at Ub = {2, 3, 4, 5} (g = 4000-10000 1/s).

**v0.6b OUTCOME (2026-07-23): also all flashback.** The redesign did not
change the result — Ub = {2,3,4,5} all crept upstream (U_f = -1.15,
-1.27, -2.03, -1.62 m/s), same area-amplification closure. Eight cases
total (both configs, g = 4000-12000 1/s): zero holds, zero blow-offs.

**FINAL v0.6 CONCLUSION — the geometry cannot isolate L&vE onset.** Root
cause is structural, not a setup bug: H = 3 mm is only ~5 quenching
distances, so any flame that survives spans the full channel height.
A full-span front in confined flow tilts, and its arc length L_arc
(hence total burning rate) always exceeds the channel height — the
kinematic balance U_f = S_L_eff*L_arc/H - Ub then forces net upstream
propagation at every tested Ub, because L_arc/H measured 1.4-3.6 across
the sweep and never approaches 1. Holding would require a near-flat
front (L_arc/H ~ 1), which the two-sided wall quenching never permits.
The classical L&vE g_crit describes a flame ANCHORED at an open burner
rim with only a near-wall tongue free to advance; a fully-premixed
confined duct has no such anchor and measures confined/ducted flashback
instead. This is a known reason real BLF rigs use rim-anchored burners,
not premixed channels.

**What v0.6 delivers (revised from "match g_crit"):**
1. A validated quantitative model of confined-channel area-amplified
   flashback: the closure U_f = S_L_eff*L_arc/H - Ub holds to ~10 % over
   8 independent runs (viz_v06_sweep.py panel b).
2. A characterized negative result with mechanism: why a straight
   premixed channel cannot reproduce classical BLF onset.
3. The Cantera S_L(phi) + g_crit(phi) table stands as the prediction
   that WOULD apply to a rim-anchored v0.7+ geometry, if pursued.

Portfolio framing: a pre-registered prediction, falsified twice, each
time diagnosed to a specific physical cause, ending in a quantitative
model of the actual mechanism — stronger evidence of real capability
than a clean match would have been.

---

## 2026-07-22 — g_crit length scale corrected by the v0.5 simulation

The pre-run flashback estimate used g_crit = S_L/d_q with d_q = the
parallel-plate quenching distance (0.6 mm), predicting no flashback at
the Ub = 3 m/s baseline (g = 6000 > 3900). The v0.5 ignition transient
showed sustained upstream boundary-layer creep at exactly that
condition — with the wall dead space intact, so not a quenching-model
artifact. Root cause: L&vE's criterion is built on the *penetration
distance* (dead-space thickness, ~half the two-plate quenching
distance), giving g_crit ~ 8,000–12,000 1/s — consistent with both the
classical experimental ~1e4 1/s for stoich H2/air and the simulated
creep. The v0.6 sweep therefore brackets onset by *increasing* Ub.
Recorded because a validation-target estimate was revised after (and
because of) a simulation result — the revision is theory-side, and the
classical experimental number was never in conflict.

---

## 2026-07-22 — v0.5 mechanism: H2_Li (Li et al. 2004)

CLAUDE.md's default suggestion was Burke et al. 2012. Chosen instead:
**H2_Li.yaml** (Li et al. 2004, 9 species), because (a) it ships in-repo
with DeepFlame — Burke 2012 arrives only inside the AIS-Square DNN
bundle download; (b) it is a classic, widely validated H2/O2 mechanism;
(c) Burke's advantage is high-pressure fidelity, irrelevant at this
project's 1 atm operating point. ES80_H2-7-16 (the reduced mechanism the
shipped examples run) was rejected for validation work due to less
standard provenance. Revisit only if v0.7 DNN checkpoints turn out to be
mechanism-locked to something else.

Ground truth computed with it (Cantera FreeFlame, phi=1, 300 K, 1 atm):
S_L = 2.3209 m/s, T_ad = 2380.8 K, delta_f = 0.3625 mm — confirming the
v0.3 mesh design assumptions (S_L ~ 2, delta_f ~ 0.35).

---

## 2026-07-21 — Upstream repo target corrected: `deepmodeling/deepflame-dev`

**What changed:** CLAUDE.md originally recorded `deepflameCFD/deepflame-dev`
as the real upstream for builds and PRs, explicitly *not* the
`deepmodeling/deepflame-dev` "mirror/fork". This was backwards, and
CLAUDE.md has been corrected.

**Evidence (GitHub API, checked 2026-07-21):**

| Repo | Last push | Releases / tags | Fork flag |
|------|-----------|-----------------|-----------|
| `deepflameCFD/deepflame-dev` | 2022-11-14 | none | `false` (original) |
| `deepmodeling/deepflame-dev` | 2026-06-04 | v1.1–v2.0.0 (v2.0.0 published 2026-01-28) | `true` |

**Interpretation:** `deepflameCFD` is the *genealogical* original (2022,
frozen at v0.1.0), but active development moved to the `deepmodeling`
fork, which carries every release including the v2.0 this project
targets. The original note was likely misled by GitHub's fork label.

**Consequences:**
- Local build uses `deepmodeling/deepflame-dev` at tag `v2.0.0`
  (cloned to `/root/deepflame-dev` in the WSL2 Ubuntu distro).
- The v1.0 upstream-contribution PR targets `deepmodeling/deepflame-dev`.
- A first clone of the frozen `deepflameCFD` repo (v0.1.0, README still
  pinned to OpenFOAM-7/Cantera 2.6/Torch 1.11 from 2022) was discarded.
