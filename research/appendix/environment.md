# Environment and provenance — 2026-12-31

## Historical evidence

All five JSON contexts report `./build/matrices`, Google Benchmark v1.10.0
Release, 8 logical CPUs, 4000 MHz reported, frequency scaling and ASLR
enabled, and the same cache topology. These are configuration observations;
actual clock rates during samples are unknown.

| File stem | Time (+03:00) | Load averages (1, 5, 15 minutes) |
|---|---|---|
| dense_small | 01:56:18 | 0.25, 0.33, 0.34 |
| dense_large | 02:46:01 | 0.57, 0.36, 0.36 |
| pivoting | 13:36:22 | 0.29, 0.19, 0.07 |
| structured | 16:06:21 | 0.35, 0.25, 0.19 |
| cache | 16:20:18 | 0.39, 0.58, 0.54 |

The user confirmed Release application builds, common settings and corrected
Bareiss for all five. Both dense timestamps precede the fix commit `85be7cb`
(02:56:05). Local edits can precede a commit. The dense-large run contains
successful Bareiss measurements at 64. The precise historical revisions,
full command lines, minimum time, benchmark order settings and binary identity
are unrecorded. The surviving `build/matrices` modification time is 16:04:08.
Avoid projecting that binary onto the earlier runs.

## Current inspection

Before migration, `git status --short --branch` showed `main` at
`1c09666cf2c45b7bfcd454be5dbff0a53fdf125e` with untracked `datasets/`
and `research/`, no tracked edits. Inspected history with `git log`,
`git show --stat 85be7cb`, and paths with `git ls-files` and `git check-ignore`.
No Git index or history operations performed.

`lscpu`: AMD Ryzen 7 3700U (family 23, model 24), 4 cores, 2 threads/core,
1 socket, boost enabled, range 1.4–4.0 GHz. Arch Linux, kernel
7.3.10-arch1-1, 13 GiB reported RAM (8.7 GiB available), 4096-byte pages,
CPU affinity 0–7, CPU0 `schedutil`, ASLR 2, initial load 0.11/0.16/0.16.
No CXX, CXXFLAGS, LDFLAGS, OMP_NUM_THREADS or OPENBLAS_NUM_THREADS overrides
observed at inspection. [System and version output](../work/audit/logs-environment.txt).

| Cache | Per instance | Ways | Sets | Logical CPUs sharing | Line |
|---|---:|---:|---:|---:|---:|
| L1 data | 32 KiB | 8 | 64 | 2 | 64 B |
| L1 instruction | 64 KiB | 4 | 256 | 2 | 64 B |
| L2 | 512 KiB | 8 | 1024 | 2 | 64 B |
| L3 | 4 MiB | 16 | 4096 | 8 | 64 B |

GCC 16.2.1, CMake 4.5.2, Google Benchmark 1.10.0, GoogleTest 1.18.0,
Python 3.14.10, NumPy 2.5.5, Matplotlib 3.11.2. Both the existing Unix
Makefiles `build/` and fresh `build-release/` use `/usr/bin/c++` and
Release. Inspected `CMakeCache.txt`, `compile_commands.json` and the
existing `CMakeFiles/matrices.dir/link.txt` (static matrix core, shared
libbenchmark 1.10.0). All four application/core translation units use
`-O3`; [CMake](../../CMakeLists.txt) specifies C++20, `-Wno-inline`,
`-fstrict-overflow`, `-fcheck-new`, `-fsized-deallocation`, `-pie -fPIE`.
No explicit NDEBUG, fast-math, architecture tuning, LTO or sanitizer flags
appeared in those compile commands. The fresh configuration explicitly
enabled both test suites. See [commands](../work/audit/commands.md).
