# Decisions Log

Running log of project decisions that changed course or corrected the
record. Newest entries at the top.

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
