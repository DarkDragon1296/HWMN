# Step 1.5 — Confirmation protocol

Approved following [Step 1](../experiments/01-dense-small.md). Preserve the
five historical files and report repeat results alongside them. Use the
[repeat grid](../audit/reruns.md), including LU alongside Bareiss for all
seven small dimensions. The full set is 40 comparisons, 80 layout cases.
Selection targets the 15 cases above 10% historical CV plus their partners
and controls. Selection on high variability makes regression toward typical
values plausible even if the underlying environment has not changed.

## Execution

The initial worktree was clean at `1f52feb626135540007b67adb38bc128d0455ad4`.
Use the existing Step 0 `./build-release/matrices` (CMake Release, `-O3`
in all four application and core compilation commands, no newer source or
header under `src/` or `include/`). Its help lists random interleaving.
AC was online; one-minute load was 0.34 before preparation. Run from the
repository root:

```bash
python3 -B -m research.tools.confirm
```

The [driver](../../tools/confirm.py) reads actual batch IDs and sizes and builds anchored
filters for the archived seed-149 inputs. It refuses to overwrite a campaign
directory. Three rounds each run dense_small, cache, pivoting, dense_large,
then structured. Spacing the launches of the same input across rounds allows
time for conditions to change; the fixed dataset order could also confound
workload and elapsed time. Each process validates the entire input before
timing its subset. One process at a time; no simultaneous build or analysis.

Each launch uses 15 randomly interleaved repetitions, minimum time 0.5 s,
single-threaded cases and CPU time per determinant. Keep JSON, stdout,
stderr, elapsed time and return status. Record CPU frequency, temperature,
power and load at process boundaries. Those snapshots cannot establish
conditions during any individual repetition. Retain the library's random
schedule; no exact interleaving replay is assumed.

## Checks and interpretation

- Require successful validation and process exit, both layouts, matching
  batch sizes and all 15 unique repetition indices. Check CPU-time conversion
  against the reported seconds per determinant. Ignore summary rows when
  computing statistics. Expected new total: 3,600 raw timing samples.
- For each launch report the median, sample SD and CV. Apply the
  [Step 0 thresholds](../../appendix/methodology.md) independently. Report the layout
  ratio and median ± SD overlap. Preserve each launch separately, including
  unusually slow samples. Review direction reversals, persistent noisy
  cases and changes in launch medians even when within-run CV is low.
- For the two algorithms measured together on small dense and sparse
  inputs, compare Bareiss/LU median ratios by layout. Resolve the specific
  Step 1 question at dimension 8 only if the relative ordering persists
  and the dispersion supports a distinction.
- For each complete cache triple, divide the layout median by the cube
  of the dimension. Report the center's percentage difference from the
  arithmetic mean of the two normalized neighbors. Check all three fresh
  signs and magnitudes. This is a local comparison, not a cache diagnosis.
- Inspect repetition patterns with the first value relative to the median
  of the remaining 14, and the final five relative to the first five
  (medians). Repetition index is local to each case. Different cases'
  matching indices do not establish simultaneous observations.
- Changes from the historical run combine different repetition counts,
  launch conditions and potentially different ordering and build revisions.
  There is no fresh fixed-order control. No causal inference about
  interleaving or temperature is justified from this campaign alone.

Stop for review after documenting the results and recommended evidence
for later steps. No full replacement baseline or Step 2 analysis.
