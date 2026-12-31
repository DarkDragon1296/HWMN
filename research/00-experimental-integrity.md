# Step 0 — Experimental integrity and reproducibility

**Status: Completed, awaiting review.** See [current status](status.md) and [audit report](experiments/00-audit.md).

This document is the procedure for the first research checkpoint. All paths,
commands, checks, and deliverables below are proposed. No audit results are
recorded here. The inventory and historical recipes come from the earlier
discussion and must be checked against the files when Step 0 begins.

## 1. Objective and stopping point

Determine which existing measurements can support a comparison of determinant
calculation on `SqMatrixBf<double>` (contiguous storage) and
`SqMatrixJg<double>` (separately allocated rows). Make every research artifact
traceable from a figure or table back to its raw measurements, input matrices,
source code, build settings, and commands, as far as the evidence permits.

Step 0 ends with an inventory, a reproducibility assessment, and a prioritized
list of proposed reruns. Stop for review even if everything passes. Analysis
of small dense matrices belongs to Step 1. Changes to determinant algorithms,
new benchmark categories, and a full replacement baseline are outside Step 0.

### Questions to answer

1. What data, results, and figures exist, and which belong together?
2. Can we regenerate the same numerical inputs, including family and batch order?
3. Which executable and measurement settings produced each result?
4. Does the current Release build pass its tests and validate the inputs?
5. Does every eligible case have usable measurements for both layouts?
6. Which measurements deserve repetition, and for what reason?

## 2. Research archive

Keep all datasets, generation recipes, raw results, logs, tables, figures, and
reports under `research/`. Use repository-relative paths in commands and
relative links in Markdown. The proposed structure is:

```text
research/
├── 00-experimental-integrity.md       # this procedure
├── README.md                         # index and reproduction instructions
├── status.md                         # completed work, decisions, next gate
├── methodology.md
├── hypotheses.md
├── environment.md
├── datasets.md                        # dataset catalog and complete commands
├── datasets/
│   ├── historical/
│   │   ├── dense_small.txt
│   │   └── ...                        # all five historical inputs
│   └── <new-dataset-id>/
│       └── input.txt
├── results/
│   ├── historical/                    # original JSON
│   └── <step>/<run-id>/
│       ├── benchmark.json
│       ├── commands.md
│       ├── logs/
│       ├── figures/
│       └── tables/
├── audit/
│   ├── inventory.csv
│   ├── commands.md
│   ├── logs/
│   ├── coverage.csv
│   ├── variability.csv
│   └── reruns.md
└── experiments/
    └── 00-audit.md                    # findings and review decision
```

### Preservation procedure

1. Inventory the existing `datasets/` and `results/` trees recursively,
   including any additional runs or graphs beyond the expected inventory.
2. Move datasets and raw results into their respective `historical/`
   directories, preserving relative paths.
3. Discard old graphs. Generate useful figures from the JSON, recording
   plotting commands and linking the figures in Markdown. Prefer SVG.
4. Give new datasets and runs unique IDs, for example a UTC timestamp plus a
   descriptive name. Keep raw output, failed runs, and reruns separately.
   Derived tables and plots must identify their exact input file and command.

### Expected historical inventory

Names below omit file extensions. Each row expects one `.txt` input and a
same-named `.json` result. The graph column lists expected `.png` files.

| Dataset | Intended use | Existing graph names |
|---|---|---|
| `dense_small` | Small dimensions and recursion | `dense_small` |
| `dense_large` | Elimination scaling | `dense_large` |
| `pivoting` | Row permutations | `no_swap`, `max_swap` |
| `structured` | Structure and early termination | `triangular`, `sparse`, `singular` |
| `cache` | Power-of-two neighborhoods | `cache_no_swap` |

Expected minimum: five datasets, five result files, eight graphs. Investigate
differences before migration.

## 3. Capture provenance before rebuilding

Record the existing state before configuring a new build. Separate facts
recorded at the time of a historical run from observations made today.

| Evidence | What to capture |
|---|---|
| Existing result JSON | Date and offset, executable path, library version/build, CPU and cache context, frequency scaling, ASLR, load, repetitions, timing fields |
| Existing build files | CMake generator, configuration, compiler, target flags, definitions, link options |
| Source | Revision and local changes via read-only Git inspection |
| Hardware | CPU model, physical/logical cores, SMT, cache sizes, line size, associativity, sharing, page size and RAM |
| Runtime environment | OS/kernel, power policy, CPU affinity, available memory, competing load and relevant environment overrides |
| Tools | Compiler, CMake, Google Benchmark, GoogleTest, Python, NumPy and Matplotlib versions |

Inspect `CMakeLists.txt`, the application entry point, benchmark registration,
validation, determinant implementations, generator, plotting code, and test
registration. Document how they determine eligibility, correctness, timing,
normalization, and figure contents. Identify source changes affecting
comparability, especially the floating-point Bareiss pivoting correction.

One historical result reportedly names `./build/matrices`. Google Benchmark's
`library_build_type` describes the benchmark library. Verify application
optimization from the target's actual build evidence. A current build directory
or a successful current test cannot establish which binary ran historically.

For each historical fact, distinguish **recorded**, **user-confirmed**,
**reconstructed**, and **unknown**. Preserve disagreements between sources.
Avoid collecting unrelated personal information or credentials in logs.

## 4. Dataset recipes and verification

The user confirmed seed `149` and use of the suggested recipes. The following
commands reconstruct the historical invocations from that confirmation and
the previously inspected headers. Exact shell history, generator revision,
and package versions still require evidence. These blocks are **historical
documentation only**: their redirections could overwrite existing files.
For replay, replace each destination with a fresh, exclusive output path
under `research/` and record the actual command used.

### `dense_small`

```bash
python3 scripts/generate.py --family dense --seed 149 \
    --batch 2 500 --batch 3 500 --batch 4 200 --batch 5 100 \
    --batch 6 50 --batch 7 20 --batch 8 5 > datasets/dense_small.txt
```

### `dense_large`

```bash
python3 scripts/generate.py --family dense --seed 149 \
    --batch 12 200 --batch 16 200 --batch 24 150 --batch 32 100 \
    --batch 48 100 --batch 64 100 --batch 96 50 --batch 128 50 \
    --batch 192 25 --batch 256 20 --batch 384 10 --batch 512 10 \
    --batch 768 5 --batch 1024 3 > datasets/dense_large.txt
```

### `pivoting`

```bash
python3 scripts/generate.py --family no_swap dense max_swap --seed 149 \
    --batch 16 100 --batch 32 100 --batch 64 50 --batch 128 25 \
    --batch 256 10 --batch 512 5 > datasets/pivoting.txt
```

### `structured`

```bash
python3 scripts/generate.py --family triangular sparse singular --seed 149 \
    --batch 16 100 --batch 32 100 --batch 64 50 --batch 128 25 \
    --batch 256 15 --batch 512 5 --batch 1024 3 > datasets/structured.txt
```

### `cache`

```bash
python3 scripts/generate.py --family no_swap --seed 149 \
    --batch 63 50 --batch 64 50 --batch 65 50 \
    --batch 127 25 --batch 128 25 --batch 129 25 \
    --batch 255 15 --batch 256 15 --batch 257 15 \
    --batch 511 5 --batch 512 5 --batch 513 5 > datasets/cache.txt
```

### Audit each input

1. Read the generator and C++ parser to establish the file grammar. Check
   declared and actual batch counts, dimensions, family order, matrix counts,
   matrix shapes, finite values, expected determinants, and end of input.
   Stream large files where practical. Report the first failing batch and
   matrix, along with counts of any further failures.
2. Describe the construction and determinant argument for each family.
   Check the intended relationships between pivoting families, the singular
   columns, triangular structure, and sparse construction. Verify which
   properties follow from generation and which require observing the solver.
3. Compare the observed ordered schedules to the recipes. Preserve family
   order and random-number consumption. Matching seeds alone do not guarantee
   matching matrices across different batch schedules.

For future generation, capture the actual command at creation
time. Preserve the existing text format consumed by C++. If automation is
needed, add a tested, backward-compatible wrapper or optional generator mode
that refuses to overwrite an existing dataset.

## 5. Verify the current application

After securing the historical evidence, configure a separate Release build.
Use a fresh build directory if `build-release` already contains evidence or
an unrelated configuration. The following are candidate commands for a
single-configuration generator, subject to checking the project's CMake files:

```bash
cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build-release --config Release
ctest --test-dir build-release -C Release --output-on-failure
```

Capture the actual commands, working directory, exit status, stdout and
stderr in `research/audit/`. Check the application compile commands, including
the translation units containing the algorithms. Record optimization,
assertions, CPU-specific flags, floating-point options, LTO and sanitizers.
Verify the expected C++ and Python tests actually ran.
If Python discovery is absent from CTest, run it separately when authorized:

```bash
python3 -m unittest discover -s tests
```

Inspect how `matrices` reads and validates inputs before choosing the
validation invocation. Prefer a verified validation-only path. If unavailable,
use a narrowly filtered smoke run only after confirming it still validates
the intended cases. Record actual coverage, tolerances, errors, skipped
algorithms, and any early exit. A successful filtered run covers only what
the code demonstrably checked.

For every eligible algorithm and layout, compare computed determinants with
the stored expectations. Give particular attention to the previously reported
64×64 Bareiss failure in dense-large batch 6, matrix 82. Record indexing
conventions and verify the input identity before claiming a regression check.
Do not silently relax tolerances, change algorithm limits, or repair input
files to obtain passing results.

If tests or validation fail, preserve diagnostics and identify affected
measurements. Continue independent archive and audit tasks. Defer performance
claims about failing cases pending review.

## 6. Audit benchmark results

### Expected coverage

Derive eligible cases from the actual batch headers and registration code.
The previously reported maximum dimensions are 8 for recursion, 256 for
Bareiss, and 1024 for Gauss and LU. Verify these limits and any other filters.
For example, Bareiss at 257 should be classified as outside its stated range
if that limit is confirmed.

For each run, key records by algorithm, layout, family, dimension, and batch
ID. Retain the run ID and repetition index separately. Do not merge batches
merely because their dimensions coincide.

1. Parse JSON strictly. Inspect run context, error flags/messages, unexpected
   terminations, skipped cases, and missing or extra records.
2. Separate raw repetition rows from aggregate rows. Check the declared
   repetition count, observed indices, duplicates, iterations and batch size.
   Do not assume every historical run used seven repetitions.
3. Verify the definition of `seconds_per_det` against `src/benchmarks.cpp`.
   Where applicable, convert CPU time to seconds and divide by the number of
   determinants per timed iteration. Check that the benchmark library has
   not already performed another normalization. Compare using a documented
   rounding tolerance. Flag nonfinite, zero or negative timings.
4. Check that each eligible Bf case has a corresponding Jg case with the
   same input and configuration. Mark missing partners explicitly. Never
   manufacture a ratio from unrelated batches or runs.
5. Recompute summary statistics from raw repetitions and compare with
   recorded aggregates. For aggregate-only files, report which checks remain
   impossible. Do not treat aggregates as new independent samples.
6. Check new graphs against the numerical data, including labels, units,
   filters, scales and missing data.

Write `coverage.csv` with expected and observed case keys, eligibility,
repetition counts, validation evidence, missing partners, errors, and a
disposition with a reason. Keep historical validation evidence separate from
validation performed with the new executable.

### Timing and dispersion

Use the median CPU seconds per determinant for each case. For raw repetition
values \(t_1,\ldots,t_r\), report count, mean, median, minimum, maximum, sample
standard deviation \(s\) with denominator \(r-1\), and
\(CV=100s/\bar t\). For fewer than two observations, mark dispersion unavailable.

For matched batches, calculate
\(S=\operatorname{median}(T_{\mathrm{Bf}})/\operatorname{median}(T_{\mathrm{Jg}})\).
Values below one favor Bf. Report both component timings. Keep separate
launches and seeds identifiable. Matching repetition numbers alone do not
establish a paired experimental design.

Historical error bars use median ± one sample standard deviation. Verify
that convention against the plotting script. They describe repeated batch
timings; they cannot quantify individual-matrix variation or confidence in a
layout difference. Preserve all raw samples, including outliers.

| CV | Review action |
|---|---|
| Below 2% | Record as low observed dispersion |
| 2% to below 5% | Record and inspect if the layout difference is small |
| 5% to 10% inclusive | Inspect raw repetitions and run context |
| Above 10% | Prioritize a repeat of both layouts and relevant controls |

These are triage thresholds. Flag small or unstable differences even with
low CV. Check the previously reported LU/Jg `no_swap` case at 513 (about
30.64 ms median, 3.86 ms sample SD, 12.07% CV) against raw repetitions.
Treat these numbers as leads until verified. A noisy neighbor affects any
later estimate of the anomaly at 512.

Write `variability.csv` with the case keys, statistics, units, ratio, and
review flags. If analysis code is needed, share parsing logic with the
plotter where practical. Test aggregate exclusion, missing partners, mixed
units, duplicate indices, single samples, known statistics, and threshold
boundaries using small fixtures. Reconcile selected rows manually.

## 7. Disposition and proposed reruns

Assign a disposition per case and summarize each file, retaining exceptions:

| Disposition | Criterion |
|---|---|
| Accepted | Correctness, coverage, timing definition and provenance support the intended comparison |
| Exploratory only | Data are interpretable but relevant provenance or independent verification is missing |
| Repeat recommended | Noise, incomplete coverage, a protocol mismatch or a source change could affect the conclusion |
| Excluded from comparison | Known incorrect result, corrupt timing, or incompatible inputs invalidate the comparison |

Keep excluded cases in the archive and document the reason. A missing layout
can prevent a ratio while leaving a standalone timing usable. Avoid treating
an entire file as invalid because one case failed.

Prioritize correctness and unknown build settings first, then missing controls,
high variability and surprising effects. Document the mismatched schedules
between `structured` and `pivoting` before recommending cross-family controls.
For each proposed repeat, state the question, exact subset and controls,
estimated cost, seed, launch count, repetitions, protocol, and decision it
would inform. Separate exploratory historical results from confirmation runs.

Proposed future baseline: seven repetitions, 0.5 s minimum benchmark time,
JSON output. For unstable or influential cases, propose 15 repetitions per
launch across multiple independent launches. Change seeds separately to test
input sensitivity. Verify support for random interleaving before using it,
and archive any changed protocol as a distinct run. Avoid concurrent builds,
generation, or other heavy activity during timing.

For every new run record the dataset and executable paths, build
and environment references, exact command including stdin and output paths,
filters, timing settings, launch ID, date/time and offset, exit status, raw
JSON, and logs. Run one benchmark at a time. Keep each plotting and analysis invocation alongside its
outputs. Do not launch the proposed replacement campaign during Step 0.

## 8. Review package and exit checklist

Prepare `research/experiments/00-audit.md` with a short executive summary,
an inventory comparison, links to all new graphs and source files,
test and validation coverage, a per-dataset disposition table, the highest
variability cases, unresolved provenance questions, and recommended actions.
Link the report from `research/README.md`. Update `research/status.md` to
**Awaiting Step 0 review** and record any blockers.

- [x] Every original input and raw result has been migrated or a blocker is documented.
- [x] Every dataset has a complete recipe.
- [x] Every result and figure has a traceable source or an explicit unknown.
- [x] Historical and current environment/build evidence are distinguished.
- [x] Release build, tests and numerical validation have documented outcomes.
- [x] Every expected case is accounted for, including intentional exclusions.
- [x] Statistics, variability flags and representative manual checks agree.
- [x] All new commands, logs, figures and tables are saved under `research/`.
- [x] Rerun proposals include scope, cost, and rationale.
- [x] Historical graphs are removed and raw files are preserved at their new paths.

**Stop here.** Present the report, unresolved questions, and recommended
choice between reusing the historical data, targeted reruns, or a fresh
baseline. Wait for the user's decision before advancing to Step 1.
