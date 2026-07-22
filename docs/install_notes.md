# DeepFlame v2.0.0 install notes (v0.1) — WSL2 Ubuntu 26.04

Verified working 2026-07-22. Everything lives in the WSL2 `Ubuntu` distro
(user `root`), on the native filesystem for build speed.

## What's installed where

| Component | Location | Notes |
|-----------|----------|-------|
| OpenFOAM-7 (source build) | `/root/OpenFOAM-7` (+ `/root/ThirdParty-7`) | built with gcc-11, `WM_MPLIB=SYSTEMOPENMPI` |
| DeepFlame v2.0.0 | `/root/deepflame-dev` | clone of `deepmodeling/deepflame-dev` @ tag `v2.0.0`, built `--libcantera_dir`, **no libtorch** (deferred to v0.7) |
| LibCantera 2.6.0 + SUNDIALS CVODE 5.7 | conda env `deepflame` (`/root/miniforge3/envs/deepflame`) | plus `eigen=3.4` (pinned!), `libboost-headers`, pybind11, pkg-config |
| gcc-11 shim | `/root/gcc11/bin` (gcc/g++/cc/c++/gfortran → *-11) | prepend to PATH for ALL OF/DF compiles |

## Environment to source before any run

```bash
export PATH="$HOME/gcc11/bin:$PATH"          # only needed when compiling
source /root/OpenFOAM-7/etc/bashrc
source /root/miniforge3/etc/profile.d/conda.sh && conda activate deepflame
source /root/deepflame-dev/bashrc            # DF_ROOT, solvers on PATH, CANTERA_DATA
```

## Quirks discovered (each cost a build cycle — do not rediscover)

1. **Ubuntu 26.04's default gcc-15 is too new for OpenFOAM-7 (2019).**
   gcc-9/10 don't exist in 26.04's apt; gcc-11 does and works for the
   entire OF-7 + ThirdParty + DeepFlame stack. The shim dir forces wmake
   (which hardcodes `gcc`/`g++`) onto gcc-11.
2. **gcc-11's bundled dev `libstdc++.so` lacks `GLIBCXX_3.4.30`,** which
   conda's ICU (via libcantera) demands at link time. Fix applied:
   `/usr/lib/gcc/x86_64-linux-gnu/11/libstdc++.so` is now a symlink to
   the system `/usr/lib/x86_64-linux-gnu/libstdc++.so.6` (gcc-15
   runtime, superset). Original backed up as `libstdc++.so.orig`.
3. **Eigen must be pinned to 3.4** in the conda env. conda's default
   eigen 5.x breaks Cantera 2.6's 2022-era headers. Also install
   `libboost-headers` — the docs' conda line lists boost but the
   libcantera-devel dependency solve doesn't pull it.
4. **`configure.sh` flag parsing quirk:** the `--libtorch_no` branch
   double-`shift`s and eats the next flag. Since libtorch-off is the
   default, just pass `--libcantera_dir "$CONDA_PREFIX"` alone.
5. **`configure.sh` does NOT source the generated `bashrc`** — source
   `./bashrc` yourself before `install.sh`, or `DF_ROOT` is unset and
   install.sh's bare `cd` sends the build to `$HOME`.
6. **Example mechanism yamls are relative symlinks** into the repo's
   top-level `mechanisms/` dir. Copying a case out of the tree with
   `cp -r` produces a dangling link and the misleading runtime error
   `Chemical mechanism "..." doesn't exist!` — copy cases with `cp -rL`.
7. OpenFOAM's `etc/bashrc` references unbound variables — never source
   it under `set -u`.

## v0.1 verification run (passed 2026-07-22)

`examples/df0DFoam/zeroD_cubicReactor/H2/cvodeIntegrator` copied (with
`-L`) to `/root/runs/zeroD_smoke`, run unmodified via `./Allrun`:
blockMesh → decomposePar → `mpirun -np 4 df0DFoam -parallel`, 1000 steps
to endTime 1e-3 s, CVODE chemistry with dynamic load balancing, clean
`End / Finalising parallel run`. ExecutionTime ≈ 78 s.

## Long-running builds from the harness

Launch via transient systemd units inside WSL (survives session
restarts; plain background `wsl.exe` processes and even `setsid nohup`
get killed when the launching `wsl.exe` exits):

```bash
systemd-run --unit=<name> bash /root/<script>.sh   # script must export HOME=/root
```
