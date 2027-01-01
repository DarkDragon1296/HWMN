# Step 1 plan — Small dense matrices

**Status: Approved; [historical analysis completed](../experiments/01-dense-small.md).** This plan covers the
historical small dense run and the decision about its Bareiss repeat.
No Step 1 results are reported here.

## 1. Questions and predictions

For dimensions 2 through 8, compare complete determinant calls on identical
`double` inputs using `SqMatrixBf` and `SqMatrixJg`. Use the
[hypotheses](../hypotheses.md) to guide the analysis:

1. **Layout (H1).** Which representation has the lower median for each
   algorithm and dimension? Report the size of the difference and whether
   the ordering changes anywhere in the observed range.
2. **Recursion (H5).** How rapidly does cofactor expansion grow? Does its
   layout gap differ from those of the elimination methods? Repeated minor
   construction is a possible explanation. Step 1 cannot isolate allocation
   cost from copying, indexing, arithmetic or destruction.
3. **Small-size overhead (H3).** Do the elimination methods show a changing
   layout gap as dimensions increase? Record patterns for the later copying
   and in-place experiments. Direct estimates of the copy fraction belong
   to Steps 6–7.
4. **Algorithm choice.** Within each layout, which algorithm has the lowest
   observed median at each dimension? Where does recursion first take at
   least 10× and 100× the time of the fastest elimination method? These are
   descriptive milestones, not universal cutoffs for practical use.

## 2. Inputs and evidence boundary

Use the [seed-149 recipe](../../appendix/datasets.md#dense_small),
[archived input](../../datasets/historical/dense_small.txt) and
[original timings](../../results/historical/dense_small.json). Keep these files
unchanged. Cross-check results against the [coverage table](../audit/coverage.csv)
and [Step 0 statistics](../audit/variability.csv).

| Dimension | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Matrices per batch | 500 | 500 | 200 | 100 | 50 | 20 | 5 |

Expected: 1,375 matrices, seven batches, four algorithms (Recursion, Bareiss,
Gauss, LU), two layouts, 56 cases, 28 layout comparisons and 392 raw timings.
All seven repetitions reuse the same batch. At dimension 8, each timing
averages calls on just five distinct matrices. More timing repetitions do
not broaden the input sample.

Step 0 accepted 27 comparisons and flagged Bareiss at 8. The user confirmed
a corrected Release build; the historical executable revision remains
uncertain. Preserve the [chronology](../../appendix/environment.md) in the report.

## 3. Proposed sequence

### A. Verify the analysis inputs

- Check the expected names, batch sizes, unique repetition indices, units
  and matching layouts. Separate aggregate rows from raw observations.
- Recompute medians, sample SDs and CVs using the [Step 0 rules](../../appendix/methodology.md).
  Reconcile all 56 cases with the audit CSV before interpreting differences.
  Investigate discrepancies before publishing affected comparisons.
- Review [the shared determinant code](../../../include/detail/SqMatrixOp.tpp)
  and each layout's minor construction and copy paths. Document the timed
  operations and any small-dimension special cases.

### B. Derive and measure growth

For each layout, let \(T_a(n)\) be the median CPU seconds per determinant
for algorithm \(a\). The recursive implementation expands all \(n\) terms
of row zero, stopping at dimension one. Constructing \(n\) minors of order
\(n-1\) requires quadratic element work per minor, giving the model

\[
T_R(n)=nT_R(n-1)+O(n^3).
\]

Compare \(T_R(n)/T_R(n-1)\) with \(n\) for \(n=3,\dots,8\), and examine
\(T_R(n)/n!\) for both layouts. The model motivates factorial growth;
fixed costs and minor construction can affect the ratios at these sizes.
For elimination, report doubling ratios at 2→4, 3→6 and 4→8. Use 8× as
a cubic reference only. Reserve asymptotic scaling analysis for Step 2.

### C. Compare layouts and algorithms

- For each algorithm, compute \(S=T_{\rm Bf}/T_{\rm Jg}\) from matched
  medians and \(100(1-S)\)% as the time reduction relative to Jg.
  Values below one favor Bf. Include both absolute timings alongside ratios.
- Within each layout, divide recursion time by the minimum of the three
  elimination medians. Report the first observed dimension reaching each
  milestone, or “not reached”. Report ranking changes only between observed
  sizes; avoid interpolating an exact crossover.
- Inspect raw repetitions for CV ≥5%, overlapping median ± SD bars, and
  apparent ranking changes. Use Step 0's repeat criteria. Apply the same
  overlap check to close algorithm rankings and describe unresolved orderings.
  Error bars summarize batch dispersion; they do not establish significance.
- At dimension 8, show whether excluding the flagged Bareiss comparison
  changes the fastest elimination method or either recursion milestone.
  Keep the original data visible. Mark any conclusion that depends on it
  as provisional.

### D. Handle the proposed repeats separately

The [Step 0 repeat grid](../audit/reruns.md) remains separate from the
historical analysis. Only **Bareiss at 2–8** directly concerns Step 1.
The default plan can be completed using existing JSON alone. If the
small-dense repeat is included at approval, use the following protocol:

1. Confirm the tested Release executable and available benchmark flags.
   Record the source revision, build settings and machine conditions.
2. Use the same input, both layouts and all seven sizes. Run three
   independent launches sequentially, with 15 repetitions and a 0.5 s
   minimum time. Allow about eight minutes. No concurrent benchmark,
   compilation, plotting, or other CPU-intensive work.
3. Use a fresh directory per launch. Example from the repository root,
   after creating the unused output directory:

   ```bash
   ./build-release/matrices \
       --benchmark_filter='^Bareiss/(Bf|Jg)/dense/[2-8]/batch_[1-7]$' \
       --benchmark_repetitions=15 --benchmark_min_time=0.5s \
       --benchmark_out_format=json \
       --benchmark_out=research/results/01-dense-small/repeat-01/benchmark.json \
       < research/datasets/historical/dense_small.txt
   ```

4. Record each command, exit status, stdout and stderr. Verify validation
   success, 14 cases and 210 raw timings per launch. Retain failed runs
   separately and investigate any missing coverage.
5. Compare the three launch medians, CVs and layout ratios with the
   historical run. Report direction changes and persistent dispersion.
   Keep historical and fresh timings separate. A Bareiss-only repeat
   cannot resolve a close cross-algorithm ranking across different launches.

## 4. Figures and tables

| Figure | Purpose |
|---|---|
| All algorithms, logarithmic time axis | Show the full runtime range and recursion milestones. |
| Elimination only, linear time axis | Make small absolute differences visible; split by layout if crowded. |
| Bf/Jg median time ratio, linear axis | Compare all four algorithms against the equality line at 1. |
| Recursive growth, two panels | Compare successive ratios with \(n\), then show time divided by \(n!\). |
| Raw Bareiss timings at 8 | Show all seven samples per layout and any approved repeats in separate panels. |

Use actual integer dimensions, consistent algorithm colors, explicit time
units and layout labels. Show median ± one sample SD on runtime plots where
representable. Flag any lower endpoint incompatible with a log axis. Inspect
each SVG against the numerical table and check readability before linking it.

Export per-case timing and variability, matched layout ratios, algorithm
rankings, recursion milestones and growth calculations as CSV. Use existing
plotting and audit helpers where suitable. Test any new calculations with
small fixtures, including an unreached milestone and a missing partner.
Verify at least one ratio and growth calculation directly from the raw JSON.

## 5. Deliverables and review gate

```text
research/
├── experiments/01-dense-small.md
└── results/01-dense-small/
    ├── historical-analysis/
    │   ├── commands.md
    │   ├── figures/
    │   └── tables/
    └── repeat-01/ … repeat-03/     # only if included at approval
```

The report will link all figures, tables, raw inputs and reproduction
commands. Separate observations, explanations, alternative explanations
and limitations. Record H1, H3 and H5 evidence without assigning a cause
that requires a later experiment. Update the research index and status.

**Stop for review.** Present the observed rankings, growth, dispersion,
any repeat outcomes, and remaining questions. Do not start Step 2 or the
other repeat groups without approval.
