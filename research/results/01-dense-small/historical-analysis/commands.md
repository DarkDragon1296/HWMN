# Step 1 reproduction record

From the repository root, using the [Step 0 Python environment](../../../appendix/environment.md):

```bash
python3 -B -m unittest -v research.tools.test_dense_small
python3 -B -m research.tools.dense_small research/results/01-dense-small/historical-analysis
```

Both exited zero. Four tests passed. The second command generated all six
CSVs and five SVGs in this directory, reconciling 56 cases and 392 raw
samples. For another rendering, substitute a fresh destination; the script
refuses to reuse `tables/` or `figures/`. To preview a figure at 540 px:

```bash
inkscape research/results/01-dense-small/historical-analysis/figures/overview.svg -w 540 -o /tmp/opencode/overview-preview.png
```

[Analysis](../../../tools/dense_small.py) · [Tests](../../../tools/test_dense_small.py) ·
[Raw timings](../../historical/dense_small.json) · [Generation recipe](../../../appendix/datasets.md#dense_small)

Inputs also include Step 0's [coverage](../../../work/audit/coverage.csv) and
[statistics](../../../work/audit/variability.csv). No new benchmark invocation.

Independent raw CPU-time check (the file uses nanoseconds):

```bash
python3 - <<'PY'
import json
from statistics import median
rows = json.load(open("research/results/historical/dense_small.json"))["benchmarks"]
def time(layout, n):
    name = f"Recursion/{layout}/dense/{n}/batch_{n-1}"
    return median(r["cpu_time"] / r["batch_size"] for r in rows
                  if r["run_type"] == "iteration" and r["run_name"] == name)
print(time("Bf", 8) / time("Jg", 8), time("Bf", 8) / time("Bf", 7))
PY
```

Expected: 0.3550588942 and 8.043378784, respectively.
