# Internal research notes

[Living report](../report.md) · [Current status](status.md) · [Hypotheses](hypotheses.md)

For future checkpoints, lead with the question, prediction, measurements
and expected cost. After approval, edit the report incrementally, preserving
the author's edits. Keep routine checks here and mention limitations in the
report when they change interpretation. Earlier plans describe the repository
layout at the time of each experiment.

| Checkpoint | Planning notes | Detailed results |
|---|---|---|
| 0 | [Procedure](plans/00-experimental-integrity.md) | [Audit](experiments/00-audit.md) |
| 1 | [Plan](plans/01-dense-small.md) | [Small dense](experiments/01-dense-small.md) |
| 1.5 | [Protocol](plans/01-5-confirmation.md) | [Confirmation](experiments/01-5-confirmation.md) |

- [Datasets and generation commands](../appendix/datasets.md) · [Inventory](audit/inventory.csv)
- [Environment and source evidence](../appendix/environment.md) · [Methodology](../appendix/methodology.md)
- [Execution record and logs](audit/commands.md) · [Proposed repeats](audit/reruns.md)
- [Coverage](audit/coverage.csv) · [Statistics](audit/variability.csv)

## Reproduce the audit

Start at the repository root with the archived inputs, results and validation
logs. See the execution record for Release configuration and test commands.
The numerical input check uses the five recipes in the dataset appendix and writes
no datasets. The table and figure scripts create files exclusively: run them
in a scratch copy of the archive without the four generated files
`coverage.csv`, `variability.csv`, `variability.svg` and
`repetitions.svg`. Retain the original archive. No timed runs are needed.

```bash
OPENBLAS_NUM_THREADS=1 python3 research/work/audit/inputs.py
python3 -B research/work/audit/test_analyze.py
python3 research/work/audit/analyze.py
python3 research/work/audit/repetitions.py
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
