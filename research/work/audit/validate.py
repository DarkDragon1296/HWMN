"""List registrations after full paired validation, one dataset at a time."""
from pathlib import Path
import subprocess
import sys

failed = False
for src in sorted(Path("research/datasets/historical").glob("*.txt")):
    result = subprocess.run([sys.executable, "research/work/audit/run.py",
                             "validate-" + src.stem, "./build-release/matrices",
                             "--benchmark_list_tests=true", "<", str(src)])
    failed |= result.returncode != 0
sys.exit(failed)
