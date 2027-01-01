# Step 1.5 — Which results survived repetition?

**Keep the historical baseline and report the repeats alongside it.** Bf
had the lower median in 40 of 40 matched comparisons in each of three
rounds. The ordering of algorithms changed: the historical small-dense
Bareiss lead did not reproduce across the tested dimensions. At 8×8 on
Jg, LU won consistently. No fresh Gauss or recursion timings were collected
for small dense matrices, so a four-way ranking remains open.

[Protocol](../plans/01-5-confirmation.md) · [All 15 commands, environments, logs and JSON files](../../results/01-5-confirmation/commands.md)
· [Historical inputs and results](../../appendix/datasets.md)

## What ran

Each round used five separate processes in sequence, with the same seed-149
inputs. Each timed case had 15 randomized, interleaved repetitions in its
process. The three rounds are distinct launches; the 45 timings per case
reuse the same matrices. All processes exited successfully after validation.
All 3,600 fresh CPU timings matched the per-batch conversion; all 960 reported
aggregates agreed with recomputation at relative tolerance 1e-7.

The processes totaled **46 min 37 s** on the monotonic clock. Local timestamps
span **68 min 11 s**. In small-dense round 2 the wall clock advanced 26 min
38 s during 304.6 s of measured elapsed time. The cause is unknown. One
Bareiss/Jg sample at 2 (zero-based index 11) recorded real time 2.04× CPU
time. Keep this launch visible but check conclusions against rounds 1 and 3.
Both reproduce the same Bareiss/LU median ordering at every tested size and
layout. No other launch had a comparable clock discrepancy.

AC was online in all snapshots. Boundary temperatures were 63.5–74.8 °C.
The benchmark warned about scaling and ASLR. The snapshots cannot explain
individual samples. Interleaving, repetition count, timing conditions and
possibly the binary changed together; the campaign cannot isolate their effects.

## 1. Small dense: revise the algorithm ranking

![Bareiss median divided by LU median for each layout and launch](../../results/01-5-confirmation/figures/bareiss-lu.svg)

Above 1, LU was faster. All fresh rounds favored LU on Bf at 2 and 4–8
and on Jg at 4–8. Bareiss retained the lower median on Bf at 3 and Jg at
2–3. Several gaps fall within the observed dispersion. For example, on Jg
at 4 the ratio was 1.011–1.024 and the bars overlapped in all three rounds.

| 8×8, CPU ns per determinant | Historical | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|---:|
| Bf Bareiss | 179.7 | 228.9 | 219.0 | 209.0 |
| Bf LU | 239.5 | 215.6 | 205.0 | 195.6 |
| Jg Bareiss | 505.4 | 623.7 | 625.0 | 605.6 |
| Jg LU | 511.5 | 495.4 | 491.3 | 476.0 |

On Jg at 8, Bareiss took **25.9–27.2% longer than LU**, with separated
median ± SD ranges in each round. The historical difference was only
1.2% in the opposite direction. On Bf, Bareiss took 6.1–6.8% longer;
the ranges overlapped in rounds 2 and 3. Treat the Bf ranking as tentative.
The reversal is large enough to warrant checking the historical build and
pivot behavior before attributing it to a particular implementation change.
The [historical chronology](../../appendix/environment.md) does not identify that binary.
Keep Step 1's recursion milestones specific to its original run.

[Algorithm ratios and overlap flags](../../results/01-5-confirmation/tables/algorithms.csv)

## 2. Dispersion and time trends

| Same selected 80 cases | Historical | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|---:|
| Median within-case CV | 1.46% | 2.61% | 2.44% | 2.42% |
| Cases above 10% CV | 15 | 6 | 4 | 16 |
| Of the original 15, above 10% again | 15 | 2 | 2 | 3 |
| Layout pairs with overlapping median ± SD | 1 | 0 | 0 | 0 |

![CV across launches for the originally flagged cases, logarithmic horizontal scale](../../results/01-5-confirmation/figures/variability.svg)

Eleven original flags stayed below the threshold in every repeat. The other
four were cache LU/Bf 64, small-dense Bareiss/Bf 8, and pivoting Bareiss/Jg
256 for `no_swap` and `max_swap`. The graph selects historical outliers and
omits newly noisy cases. For instance, small-dense LU/Jg at 2 exceeded 10%
in **every** fresh round. Twelve of round 3's 16 flags were small dense.
Selection on historical variability alone can produce apparent improvement.

Relative to each case's remaining 14 timings, the median first-repetition
change across 80 cases was +0.32%, −0.26% and −0.04%. For the last five
versus first five medians the corresponding changes were −0.11%, +0.42%
and −0.47%. There is no consistent campaign-wide direction. Individual cases
show much larger shifts. Repetition index gives order within each case;
the file does not reconstruct the full interleaved execution timeline.

[Timing statistics and trends](../../results/01-5-confirmation/tables/timings.csv)
· [Bf/Jg ratios, dispersion and flags](../../results/01-5-confirmation/tables/pairs.csv)

## 3. Cache neighborhoods: separate the two layouts

![Center versus neighboring normalized medians, separately scaled panels](../../results/01-5-confirmation/figures/neighborhoods.svg)

For each layout compare \(T(n)/n^3\) to the mean of that quantity at
\(n-1\) and \(n+1\). Negative values mean a faster center. Panel scales differ.

| Algorithm and center | Fresh Bf change | Fresh Jg change |
|---|---:|---:|
| Gauss 64 | −24.3 to −22.0% | +0.1 to +1.5% |
| Gauss 256 | −8.8 to −7.3% | −0.5 to +0.4% |
| LU 64 | +0.9 to +1.6% | −0.03 to +0.4% |
| LU 128 | +3.0 to +3.7% | −0.2 to +1.1% |
| LU 512 | +0.6 to +2.3% | −1.4 to +0.2% |

Gauss/Bf at 64 had historical CV 113.3%, falling to 4.7%, 7.2% and
1.7%. The local drop persisted. Round 1 medians at 63/64/65 were
52.50/36.73/41.04 µs. The larger change on the left suggests checking
a wider neighborhood before calling 64 exceptional. At 256 the lower
neighbor Gauss/Bf 255 itself exceeded 10% CV twice.

Historical LU Bf/Jg ratios at 63/64/65 were 0.591/0.534/0.472. The fresh
ratios all fell between 0.370 and 0.384. The earlier steep slope did
not persist. LU at 128 and 512 retained small relative peaks, with weaker
evidence for the historical Jg speedup at the center. These observations
motivate Step 5 and do not establish cache conflicts.

[Per-launch changes](../../results/01-5-confirmation/tables/cache.csv)

## 4. Pivoting: two timing ranges dominate the median

![Bareiss Jg repetitions at 256 for each pivot family](../../results/01-5-confirmation/figures/pivoting.svg)

Bareiss/Jg `no_swap` at 256 had CVs of 18.4%, 20.6% and 19.7%. In round 1
the raw timings clustered near 9.6 and 13.7 ms. The median for `max_swap`
was higher than `no_swap` in rounds 1 and 2 (13.43 vs 9.59 ms and 14.35
vs 10.02 ms), then **lower** in round 3 (9.59 vs 13.46 ms). Bf medians
for the two families differed by less than 1% in each launch.

Do not use a single Jg median to estimate a swap cost here. In Step 3,
inspect timing clusters alongside actual pivot counts. Allocation layout,
core placement and changing clock conditions remain candidate explanations.

## 5. Evidence for the next checkpoints

- **Step 2:** Keep the historical dense series for scaling. Show the three
  independent LU ratios at 256 (0.465, 0.475, 0.470) alongside the historical
  0.467. Bf CV fell from 19.2% to 1.3%, 1.0% and 2.4%. At 192 and 384 the
  fresh ratios were 0.449–0.453 and 0.490–0.492. Bareiss at 64 was stable
  at 0.252–0.253 versus 0.256 historical. Report within-launch comparisons;
  absolute medians moved across rounds.
- **Step 4:** All three originally flagged sparse cases stayed below 2.1%
  CV. Sparse Bareiss/Jg exceeded 10% at 64 once and 128 twice. Keep the
  sparse layout comparisons with those flags and obtain matched controls
  before inferring effects of structure.
- **Step 5:** Prioritize Gauss around 64 and 256. Distinguish large,
  repeatable changes from small effects near the scale of sample dispersion.

No evidence warrants replacing all five historical datasets or pooling
launches. Keep the fresh comparisons separate. **Stopped for review.**

## Reproduce the analysis

From the repository root, with the raw files in place:

```bash
python3 -B -m unittest -v research.tools.test_confirmation research.tools.test_dense_small
python3 -B -m research.tools.confirmation_analysis
```

Seven tests passed. The second command regenerates the four CSVs and four
SVGs linked above from the historical and fresh JSON files. It writes only
derived outputs. [Analysis script](../../tools/confirmation_analysis.py) ·
[Tests](../../tools/test_confirmation.py) · [Campaign driver](../../tools/confirm.py)
