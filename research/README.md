# Matrix layout and determinant performance

How do contiguous storage (`SqMatrixBf<double>`) and independently allocated
rows (`SqMatrixJg<double>`) affect determinant calculation on the same inputs?

**[Step 0 report](experiments/00-audit.md)** · [Status](status.md) ·
[Procedure](00-experimental-integrity.md) · [Hypotheses](hypotheses.md)

[Step 1 — Small dense matrices](experiments/01-dense-small.md)
· [Approved plan](01-dense-small.md)

**Current review:** [Step 1.5 — Measurement confirmation](experiments/01-5-confirmation.md)
· [Protocol](01-5-confirmation.md) · [All launches](results/01-5-confirmation/commands.md)

- [Datasets and generation commands](datasets.md) · [Inventory](audit/inventory.csv)
- [Environment and source evidence](environment.md) · [Methodology](methodology.md)
- [Execution record and logs](audit/commands.md) · [Proposed repeats](audit/reruns.md)
- [Coverage](audit/coverage.csv) · [Statistics](audit/variability.csv)

## Reproduce the audit

Start at the repository root with the archived inputs, results and validation
logs. See the execution record for Release configuration and test commands.
The numerical input check uses the five recipes in the procedure and writes
no datasets. The table and figure scripts create files exclusively: run them
in a scratch copy of the archive without the four generated files
`coverage.csv`, `variability.csv`, `variability.svg` and
`repetitions.svg`. Retain the original archive. No timed runs are needed.

```bash
OPENBLAS_NUM_THREADS=1 python3 research/audit/inputs.py
python3 -B research/audit/test_analyze.py
python3 research/audit/analyze.py
python3 research/audit/repetitions.py
```

`analyze.py` expects the historical protocol and aborts on unexpected
coverage or inconsistent samples. For new validation, run the five
`--benchmark_list_tests=true` commands in the log sequentially. The
[validation driver](audit/validate.py) records them in a fresh audit workspace;
reuse of existing log names is intentionally blocked. Review exit statuses
as well as registration lists.

The local datasets total about 879 MiB. Four exceed 100 MiB individually.
Check hosting limits before deciding how to distribute them. The generator
recipes support reconstruction without transferring those files.
