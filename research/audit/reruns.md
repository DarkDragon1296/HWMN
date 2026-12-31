# Step 0 repeat proposal — approved with a Step 1 amendment

The approved Step 1.5 campaign adds LU at dimensions 2–8 to priority 4,
bringing the total to 40 pairs. The table preserves the original estimate.
Retain the raw baseline. Use the existing seed-149
inputs, both layouts for every listed case, the verified Release build,
15 repetitions, 0.5 s minimum time and three independent launches per file.
Use a benchmark filter for timing; full validation still occurs per launch.
Run sequentially on an idle machine. Keep one JSON per launch and record
the exact command, order and environment. If random interleaving is enabled,
verify support first and treat it as a new protocol.

| Priority | Input and timed subset | Pairs | Approx. budget | Decision |
|---|---|---:|---:|---|
| 1 | cache: Gauss and LU at 63, 64, 65 | 6 | 7 min | Does the abrupt change persist across launches? |
| 2 | cache: LU at 127–129 and 511–513; Gauss at 255–257 | 9 | 10 min | Are remaining noisy points reproducible relative to neighbors? |
| 3 | pivoting: Bareiss at 256 for all three families | 3 | 4 min | Can swap sensitivity be separated from timing drift? |
| 4 | dense_small: Bareiss 2–8 | 7 | 8 min | Check the noisy endpoint and establish current-revision small timings. |
| 5 | dense_large: LU at 192, 256, 384; Bareiss at 64 | 4 | 6 min | Recheck LU against both neighbors and anchor corrected Bareiss. |
| 6 | structured: sparse LU and Bareiss at 64 and 128 | 4 | 6 min | Check three flagged pairs with a common comparison grid. |

Budgets round up from roughly 0.7 s per repetition × 15 × 2 layouts ×
3 launches per pair plus three observed validation times per file. Calibration,
machine load and output overhead can extend them. Combine the two cache
filters in one campaign to avoid repeated validation. The 15 flagged pairs
are a subset of this grid; other pairs are controls. A full baseline refresh
is unnecessary for the present descriptive questions.

Compare launch-level medians and ratios before combining anything. Report
whether directions and neighborhood changes persist in each launch and how
large they are relative to dispersion. If unstable, keep the claim open.
Changing seeds or adding a matched structured control is a separate experiment.
