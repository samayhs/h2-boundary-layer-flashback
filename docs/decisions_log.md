# Decisions Log

Running log of project decisions that changed course or corrected the
record. Newest entries at the top.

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
