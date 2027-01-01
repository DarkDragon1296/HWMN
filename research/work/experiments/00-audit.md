# Step 0 — Historical measurements and Release validation

**Recommendation: keep all five runs.** Use 191 matched comparisons for
descriptive analysis. Repeat 15 pairs before interpreting their precise
ratios or neighborhood effects. No eligible measurements were missing or
excluded for numerical error.

## Inventory and validation

Moved five inputs and five raw JSON files into [the research archive](../../appendix/datasets.md).
Checked destination sizes and absence at old paths. Removed the eight
superseded PNGs as requested. [Inventory](../audit/inventory.csv) records
all 18 original paths. No extra files were found.

All **4,447 matrices in 72 batches** matched the reconstructed recipes
element by element, including stored determinants. The separate Release
build passed [41 C++ and 12 Python tests](../audit/logs/tests.log)
(42 CTest entries), plus [four audit tests](../audit/logs/fixtures.log).
Sequential validation passed **29,238 determinant evaluations** across
both layouts. No new timed measurements were taken.

| Dataset | Validation log | Evaluations | Eligible layout cases | Outside limits | Accepted pairs | Repeat pairs |
|---|---|---:|---:|---:|---:|---:|
| dense_small | [log](../audit/logs/validate-dense_small.log) | 11,000 | 56 | 0 | 27 | 1 |
| dense_large | [log](../audit/logs/validate-dense_large.log) | 6,082 | 76 | 36 | 37 | 1 |
| pivoting | [log](../audit/logs/validate-pivoting.log) | 5,190 | 102 | 42 | 48 | 3 |
| structured | [log](../audit/logs/validate-structured.log) | 5,316 | 114 | 54 | 54 | 3 |
| cache | [log](../audit/logs/validate-cache.log) | 1,650 | 64 | 32 | 25 | 7 |
| **Total** | | **29,238** | **412** | **164** | **191** | **15** |

The [coverage table](../audit/coverage.csv) includes all 576 candidate
cases. “Registered” records the list check; all five processes also exited
zero, establishing current validation success. Bareiss stops at 256, so
there is no complete Bareiss neighborhood around 256.

Dense-large batch 6, matrix 82 (one-based) matched the regenerated 64×64
input with expected determinant +1. Both layouts passed Bareiss. Historical
batch medians were 53.37 µs and 208.33 µs respectively (Bf, Jg). The current
check establishes correctness on the archived input. See [source chronology
and historical uncertainty](../../appendix/environment.md) before making revision-specific
claims about either dense dataset.

## Timing audit

All 2,884 raw samples matched CPU time per batch divided by batch size.
All 1,648 aggregates agreed within [the specified tolerances](../../appendix/methodology.md).
Each eligible case had seven unique repetitions and a matching layout.
[Case statistics](../audit/variability.csv) · [audit output](../audit/logs/analysis.log).

| CV | <2% | 2–<5% | 5–10% | >10% |
|---|---:|---:|---:|---:|
| Layout cases | 324 | 53 | 20 | 15 |

The dashed line marks 10%. Each bar describes one layout. The figure
shows the highest 12 of 412 cases; the CSV retains every case.

![Largest coefficients of variation](../audit/variability.svg)

Seven of the 15 noisy cases occur in the cache run. In particular, LU/Bf
exceeds 10% at **all three** dimensions 63–65. Repeating only the center
would leave both reference points uncertain. At 256 in the pivoting run,
one Bareiss layout exceeds 10% in each family. For `no_swap`, Jg moved
from about 8.86 ms in its first five samples to 13.44 and 13.64 ms.
For `max_swap`, Jg moved in the opposite direction. These observations
do not identify a hardware cause.

![Seven raw batch timings for two cache comparisons](../audit/repetitions.svg)

Two independent spot checks from raw `cpu_time` fields:

- **Gauss, 64:** divide nanoseconds by 50 matrices and 1,000 to obtain µs.
  Bf median 34.00, mean 64.51, sample SD 73.08, CV **113.28%**.
  The first value was 229.04 µs; five values fell between 31.91 and
  34.63 µs (rounded). Jg median 102.69 µs, SD 1.78. This was the only
  pair with overlapping median ± SD bars. The Bf lower bar would be
  negative, so raw repetitions convey the dispersion more clearly.
- **LU, 513:** divide nanoseconds by five matrices and one million for ms.
  Jg median 30.64, SD 3.86, CV **12.07%**; the third sample reached
  40.14 ms. Bf median 14.24 ms, SD 0.20, CV 1.39%. Keep all samples.

The figure uses separate within-layout indices. Points at matching indices
were not necessarily measured together. Historical CPU scaling was enabled;
frequency traces, thermal state and concurrent load during individual
repetitions are unknown. These data cannot isolate cache effects.

## Review decision

See the [ranked repeat grid and costs](../audit/reruns.md). The first
priority is the entire 63–65 neighborhood. If proceeding straight to
Step 1, treat small dense Bareiss at 8 as exploratory until repeated.
The [execution record](../audit/commands.md) links the build and audit logs.
**Stopped for review.**
