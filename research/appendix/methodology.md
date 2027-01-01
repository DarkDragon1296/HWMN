# Measurement and review rules

The [entry point](../../src/main.cpp) reads the entire input into both layouts.
[Registration](../../src/benchmarks.cpp) calls [validation](../../src/validation.cpp)
before running Google Benchmark. `--benchmark_list_tests=true` therefore
executes validation and lists registrations without timing. A failed
validation can still register a name: require exit zero, clean diagnostics
**and** the expected registration list. [Limits](../../include/validation.hpp)
are inclusive: Recursion 8, Bareiss 256, Gauss and LU 1024. Both results
must be finite with absolute error at most \(10^{-12}+10^{-9}|expected|\).

Each timed iteration visits a whole batch of one layout. Every determinant
is consumed by `DoNotOptimize`. [Elimination](../../include/detail/SqMatrixOp.tpp)
includes working-copy construction and destruction; recursion builds minors.
Floating-point Bareiss searches for a pivot every step, as do Gauss and LU.
Gauss subtracts full rows; LU updates the trailing submatrix. Input parsing
and correctness checks occur outside timing.

## Statistical audit

One case is dataset × algorithm × layout × family × dimension × batch.
Batch and matrix IDs in diagnostics start at one. Repetition indices start
at zero. For these five files, require seven unique raw indices 0–6, one
thread, positive iteration counts, a matching batch count, finite positive
timings and no skips or errors. Require both layouts and exactly one mean,
median, sample SD and CV aggregate. Any inconsistency stops table generation.

The inverted iteration-invariant rate `seconds_per_det` equals CPU time
per batch in seconds divided by matrix count. Check each sample at relative
tolerance `1e-10`. Recompute the aggregates on those seven values only;
compare at relative tolerance `1e-7` to allow for floating-point cancellation
in variance. JSON CV is a fraction; the CSV reports \(100s/\bar t\), where
sample SD uses denominator six. Report median, mean and range in seconds.
The [plotter](../../scripts/plot.py) defaults to median ± one sample SD.
These are repeated batch averages. Their dispersion describes neither
individual matrices nor uncertainty in the median.

For each matched pair report median Bf / median Jg; below one favors Bf.
Both rows carry the same ratio. Flag both for repeat if either CV exceeds
10% or the absolute median gap is at most the sum of sample SDs. Overlap
is a review cue, not a significance test. Inspect 5–10% inclusive, record
2–<5% as moderate and <2% as low. Preserve outliers. Repetition numbers
do not establish synchronized measurements across layouts.

Acceptance means suitable for descriptive **within-run** comparisons.
Attributing differences to a compiler, cache, source revision or allocator
requires controlled follow-up. Future timing runs must be sequential, with
no competing build, generation, plotting or analysis job. Record commands,
inputs, output paths, environment, settings and launch boundaries in Markdown.
