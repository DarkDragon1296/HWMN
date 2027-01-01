# Reproducing the results

Run commands from the repository root. See [environment](environment.md)
for compiler and package versions, [datasets](datasets.md) for seed-149
generation commands and raw JSON, and [methodology](methodology.md) for
what each timing includes.

## Choose a tool

| Tool | What it produces |
|---|---|
| [`scripts/generate.py`](../../scripts/generate.py) | Text batches with known determinants, read by `matrices` on stdin. |
| [`scripts/plot.py`](../../scripts/plot.py) | General runtime and layout-ratio plots from one JSON file. |
| [`dense_small.py`](../tools/dense_small.py) | Archived analysis of the initial small-dense run. |
| [`confirm.py`](../tools/confirm.py) | The 15 sequential benchmark launches and command log. Only needed to collect new timings. |
| [`confirmation_analysis.py`](../tools/confirmation_analysis.py) | Figures 1–2 from the repeat runs, or the full campaign comparison. |

The [internal audit utilities](../work/README.md) recorded build commands,
checked input construction and identified noisy cases. The analysis scripts
still use the audit's statistical helpers and archived CSVs. Keep those
dependencies with the archive. `test_*.py` files exercise the calculations.

## Regenerate report figures

This command reads only the three small-dense repeat JSON files and refreshes
both SVGs under `research/figures/`. It requires no local input matrices.

```bash
python3 -B -m research.tools.confirmation_analysis --report-only
```

To reproduce the standalone 3×3 example in the report, run:

```bash
python3 scripts/generate.py --seed 149 --family dense --batch 3 1
```

This starts a new random stream. In the full dataset the generator first
produces 500 matrices of dimension 2, so the 3×3 batch starts elsewhere in
that stream.

## Reproduce the archived analyses

The small-dense command uses the archived JSON. The repeat analysis also
reads batch headers from the local datasets. Recreate missing inputs using
the [recipes](datasets.md#recipes) first. Use a fresh destination for the
first command; the second rewrites derived repeat tables and figures in
place. Neither launches a benchmark.

```bash
python3 -B -m research.tools.dense_small research/results/small-replay
python3 -B -m research.tools.confirmation_analysis
```

The original outputs remain with the [small dense analysis](../results/01-dense-small/historical-analysis/commands.md)
and [repeat campaign](../results/01-5-confirmation/commands.md).

## Collect new measurements

The following example uses the repeat settings on the small dense input.
Choose an unused output path. The historical files record seven repetitions;
their exact original command lines are unknown.

```bash
cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=ON -DENABLE_PYTHON_TESTS=ON
cmake --build build-release --config Release
./build-release/matrices \
    --benchmark_filter='^(Bareiss|LU)/(Bf|Jg)/dense/[2-8]/batch_[1-7]$' \
    --benchmark_repetitions=15 --benchmark_min_time=0.5s \
    --benchmark_enable_random_interleaving=true --benchmark_out_format=json \
    --benchmark_out=research/results/small-repeat.json \
    < research/datasets/historical/dense_small.txt
```

For all three rounds see the [exact filters and output logs](../results/01-5-confirmation/commands.md).
The campaign driver uses a fixed directory and refuses to overwrite an existing
campaign. Run it in a separate workspace with fresh output paths. Allow one
benchmark process at a time and avoid competing heavy workloads.
