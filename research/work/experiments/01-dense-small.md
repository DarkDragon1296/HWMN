# Step 1 — Small dense matrices

> **Follow-up:** [Step 1.5](01-5-confirmation.md) confirmed the layout ordering
> but changed the small-dense Bareiss/LU ranking. This report preserves the
> historical run.

**Bf had the lower median in all 28 layout comparisons.** Choosing the
algorithm mattered even more by dimension 4: on either layout, recursion
already cost over ten times as much as the fastest elimination method.
Bareiss had the lowest median throughout, with a close, unresolved comparison
against LU on Jg at dimension 8.

[Approved plan](../plans/01-dense-small.md) · [Input](../../datasets/historical/dense_small.txt) ·
[Raw JSON](../../results/historical/dense_small.json) ·
[Commands and checks](../../results/01-dense-small/historical-analysis/commands.md)

## What was measured

The historical seed-149 run used 1,375 dense matrices in seven batches.
Each of the 56 algorithm/layout/dimension cases has seven timings of the
same batch. All 392 samples passed the timing and coverage checks. Recomputed
statistics agree with [Step 0](00-audit.md). No new timings were collected.

The figures report CPU time per complete determinant. Runtime bars are
median ± one sample SD of repeated batch averages. Every lower endpoint
is positive. The bars describe dispersion, not confidence intervals.
The [historical build record](../../appendix/environment.md) includes the user's
confirmation of a corrected Release build. The recorded start precedes
the Bareiss fix commit; exact binary identity remains uncertain.

![Complete determinant times on a shared logarithmic scale](../../results/01-dense-small/historical-analysis/figures/overview.svg)

## 1. Algorithm choice

Each cell below lists the elimination methods from lowest to highest
median, then the ratio of recursion time to the lowest elimination time.
**B** = Bareiss, **G** = Gauss, **L** = LU. A `≈` marks overlapping
median ± SD ranges. Treat the ordering of those neighbors as unresolved.
Recursion had the highest median in every row.

| n | Matrices | Bf order | Recursion / best | Jg order | Recursion / best |
|---:|---:|---|---:|---|---:|
| 2 | 500 | B < G < L | 2.10× | B < L ≈ G | 2.44× |
| 3 | 500 | B < L ≈ G | 5.23× | B < L < G | 7.07× |
| 4 | 200 | B < G ≈ L | 15.63× | B < G < L | 24.83× |
| 5 | 100 | B < G < L | 62.67× | B < G ≈ L | 84.86× |
| 6 | 50 | B < L < G | 319.41× | B < G < L | 399.15× |
| 7 | 20 | B < L ≈ G | 1,661× | B < L ≈ G | 1,914× |
| 8 | 5 | B < L ≈ G | 9,922× | B ≈ L < G | 9,938× |

Both layouts first crossed **10× at 4** and **100× at 6**. Even at 2,
the implementation constructs two minors instead of evaluating a direct
2×2 formula. The measurements say nothing about a specialized 2×2 kernel.

![Elimination timing detail with separate linear vertical scales](../../results/01-dense-small/historical-analysis/figures/elimination.svg)

The panels use different linear ranges to resolve small gaps. Gauss and
LU change places several times. For example, on Bf at 4 the medians are
86.01 and 86.18 ns. Their raw ranges overlap (85.4–86.6 and 85.3–87.2 ns).
At 6 their median order reverses relative to 5; the SD bars just separate,
but raw timings still overlap. The seven Bf/Jg Gauss–LU overlaps marked
above argue against a general ranking of these two methods at small sizes.

[Timing statistics](../../results/01-dense-small/historical-analysis/tables/timings.csv) ·
[Rankings and overlaps](../../results/01-dense-small/historical-analysis/tables/rankings.csv)

## 2. How much does layout matter?

![Ratio of Bf to Jg median time by algorithm](../../results/01-dense-small/historical-analysis/figures/layouts.svg)

The reduction is \(100(1-T_{\rm Bf}/T_{\rm Jg})\)% relative to Jg.
No matched layout pair had overlapping median ± SD bars.

| Algorithm | Bf time reduction across n | Bf at 8 | Jg at 8 |
|---|---:|---:|---:|
| Recursion | 62.4–64.8% | 1.783 ms | 5.022 ms |
| Bareiss | 44.0–64.4% | 179.72 ns | 505.37 ns |
| Gauss | 47.5–57.8% | 256.15 ns | 557.84 ns |
| LU | 49.3–56.8% | 239.47 ns | 511.51 ns |

Recursion has the largest relative reduction at every dimension, though at
8 its ratio (0.3551) nearly coincides with the flagged Bareiss ratio
(0.3556). The difference between those two ratios is too small to interpret.
The elimination gaps do not narrow consistently as dimension increases.

[All 28 pairs, both medians and percentage reductions](../../results/01-dense-small/historical-analysis/tables/layouts.csv)

## 3. Growth and implementation

![Recursive growth relative to n and time divided by n factorial](../../results/01-dense-small/historical-analysis/figures/growth.svg)

[Cofactor expansion and minor construction](../../../include/detail/SqMatrixOp.tpp)
expand every column of row zero until dimension one. Each non-base call
constructs a temporary submatrix and assigns a freshly constructed minor
for each term. Filling each minor visits \((n-1)^2\) elements. This gives
\(T(n)=nT(n-1)+O(n^3)\). Dividing by \(n!\) leaves a summable sequence
of added costs, while the recursion tree already has \(n!\) leaves.

From 5 to 8, time divided by \(n!\) stays within **43.99–44.53 ns on Bf**
and **122.51–124.79 ns on Jg**. The final growth factors are 8.043 and
7.985, close to the factorial reference of 8. As an independent check,
the raw Bf CPU medians per determinant yield
1,783,161.14 / 221,693.05 = 8.0434. Dividing the same numerator by the Jg
median of 5,022,155.95 ns gives 0.35506.

[Bf](../../../include/detail/SqMatrixBf.tpp) constructs one contiguous buffer.
[Jg](../../../include/detail/SqMatrixJg.tpp) constructs an outer buffer and
separate rows. [VLA copying](../../../include/detail/VLA.tpp) allocates and
copies elements, including the nested row buffers for Jg. Each elimination
method begins with a working copy. Gauss subtracts whole rows, LU updates
the trailing block, and Bareiss updates the trailing block without division
on its first step. At 2, Bareiss needs just that one update.

| Doubling | Bareiss Bf / Jg | Gauss Bf / Jg | LU Bf / Jg |
|---|---:|---:|---:|
| 2 → 4 | 2.85× / 2.22× | 2.88× / 2.31× | 2.74× / 2.47× |
| 3 → 6 | 2.30× / 2.59× | 2.59× / 2.49× | 2.56× / 2.64× |
| 4 → 8 | 2.80× / 4.41× | 2.98× / 3.40× | 2.78× / 2.95× |

All doubling ratios fall below the 8× cubic reference. At these sizes the
timed call includes setup, copying, pivot selection and destruction alongside
very short arithmetic loops. Changing batch sizes and matrix values also
limit comparisons. Step 2 will examine scaling over a wider range.

[Recursive growth](../../results/01-dense-small/historical-analysis/tables/growth.csv) ·
[Elimination doubling ratios](../../results/01-dense-small/historical-analysis/tables/doubling.csv)

## 4. Sensitivity to Bareiss at 8

![All seven Bareiss timings per layout at dimension 8](../../results/01-dense-small/historical-analysis/figures/bareiss-8.svg)

Only these two cases reached 5% CV. Bf's first four repetitions took
170.4–179.7 ns, its last three 211.5–221.5 ns (CV 11.36%). Jg ranged
from 477.1 to 553.7 ns (CV 5.30%). The batch contains only five distinct
matrices. The repetition indices refer to separate runs of each layout.

The Bf Bareiss median led LU by 59.75 ns. On Jg, the gap was only 6.15 ns:
505.37 ± 27.04 ns versus 511.51 ± 17.99 ns. On this evidence the **Jg
winner at 8 is unresolved**. A Bareiss-only rerun could assess timing
stability; a direct ranking check should include LU in the same campaign.

Omitting Bareiss **only at 8** leaves LU with the lowest remaining median
on both layouts. Recursion then costs 7,446× the best Bf time and 9,818×
the best Jg time. Neither milestone changes. All original samples remain in
the main analysis. [Sensitivity table](../../results/01-dense-small/historical-analysis/tables/milestones.csv)

## 5. Evidence and limits

- **H1:** Supported for this historical run, including all 27 accepted
  comparisons when the flagged pair is set aside.
- **H3:** Open. The layout ratio cannot identify the share of time spent
  copying. Compare copying and in-place elimination in Steps 6–7.
- **H5:** The large recursive gap is consistent with repeated allocation.
  Nested copies, indexing, destruction and compiler behavior also differ.
  Isolating minor construction would provide stronger evidence.

This is one seed and one launch. No repeat was included in this analysis.
**Approved.** See the follow-up above for the separate confirmation runs.
