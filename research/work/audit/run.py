"""Run one recorded Step 0 command from the repository root."""
import datetime
from pathlib import Path
import shlex
import subprocess
import sys

root = Path("research/work/audit")
logs = root / "logs"
logs.mkdir(exist_ok=True)
label, *cmd = sys.argv[1:]
source = None
if cmd[-2:-1] == ["<"]:
    source = cmd.pop()
    cmd.pop()
command = shlex.join(cmd) + (" < " + shlex.quote(source) if source else "")
print(command, flush=True)
start = datetime.datetime.now().astimezone()
with (logs / (label + ".log")).open("x") as out:
    result = subprocess.run(cmd, stdin=open(source, "rb") if source else None,
                            stdout=out, stderr=subprocess.STDOUT)
elapsed = datetime.datetime.now().astimezone() - start
with (root / "commands.md").open("a") as log:
    log.write(f"- {start.isoformat(timespec='seconds')} · `{command}` · "
              f"exit {result.returncode} · {elapsed.total_seconds():.2f} s · "
              f"[output](logs/{label}.log)\n")
sys.exit(result.returncode)
