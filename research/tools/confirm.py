"""Step 1.5: run three serial rounds of the approved filtered benchmarks."""
from collections import defaultdict
from datetime import datetime
import json
import math
import os
from pathlib import Path
import shlex
import subprocess
import time

ROOT = Path("research/results/01-5-confirmation")
DATA = Path("research/datasets/historical")
PLAN = {
    "dense_small": [("Bareiss|LU", "dense", range(2, 9))],
    "cache": [("Gauss", "no_swap", (63, 64, 65, 255, 256, 257)),
              ("LU", "no_swap", (63, 64, 65, 127, 128, 129, 511, 512, 513))],
    "pivoting": [("Bareiss", "no_swap|dense|max_swap", (256,))],
    "dense_large": [("LU", "dense", (192, 256, 384)), ("Bareiss", "dense", (64,))],
    "structured": [("LU|Bareiss", "sparse", (64, 128))],
}


def cases(dataset):
    keys = {(a, f, n) for algorithms, families, sizes in PLAN[dataset]
            for a in algorithms.split("|") for f in families.split("|") for n in sizes}
    out = {}
    with (DATA / (dataset + ".txt")).open() as src:
        for batch in range(1, int(src.readline()) + 1):
            dim, count, family = src.readline().split()
            for a, f, n in sorted(keys):
                if f == family and n == int(dim):
                    for l in ("Bf", "Jg"):
                        out[f"{a}/{l}/{f}/{n}/batch_{batch}"] = int(count)
            for _ in range((int(dim) + 1) * int(count)):
                next(src)
    if len(out) != 2 * len(keys):
        raise ValueError(dataset)
    return out


def read_run(path, expected):
    groups = defaultdict(dict)
    for r in json.loads(path.read_text())["benchmarks"]:
        name = r["run_name"]
        if name not in expected or r.get("error_occurred") or r.get("skipped") or r.get("error_message"):
            raise ValueError(r)
        if r["run_type"] == "aggregate":
            continue
        i = r["repetition_index"]
        t = r["seconds_per_det"]
        unit = {"ns": 1e-9, "us": 1e-6, "ms": 1e-3, "s": 1}[r["time_unit"]]
        if (r["run_type"] != "iteration" or i in groups[name] or r["threads"] != 1
                or r["repetitions"] != 15 or r["iterations"] <= 0 or r["batch_size"] != expected[name]
                or not math.isfinite(t) or t <= 0
                or not math.isclose(t, r["cpu_time"] * unit / expected[name], rel_tol=1e-10)):
            raise ValueError(r)
        groups[name][i] = t
    if set(groups) != set(expected) or any(set(g) != set(range(15)) for g in groups.values()):
        raise ValueError(f"Incomplete run {path}")
    return {k: [g[i] for i in range(15)] for k, g in groups.items()}


def snapshot():
    def values(pattern, scale):
        result = []
        for path in sorted(Path("/sys").glob(pattern)):
            try:
                result.append(round(int(path.read_text()) / scale, 1))
            except (OSError, ValueError):
                pass
        return result
    return (f"{datetime.now().astimezone().isoformat(timespec='seconds')} · "
            f"load {os.getloadavg()[0]:.2f} · AC {values('class/power_supply/*/online', 1)} · "
            f"k10temp °C {values('class/hwmon/hwmon4/temp*_input', 1000)} · "
            f"MHz {values('devices/system/cpu/cpu*/cpufreq/scaling_cur_freq', 1000)}")


def run():
    expected = {d: cases(d) for d in PLAN}
    ROOT.mkdir(exist_ok=False)
    with (ROOT / "commands.md").open("x", buffering=1) as log:
        log.write("# Step 1.5 · serial runs from repository root\n\n")
        for launch in range(1, 4):
            for d, names in expected.items():
                folder = ROOT / d / str(launch)
                folder.mkdir(parents=True)
                path = folder / "benchmark.json"
                src = DATA / (d + ".txt")
                expr = "^(" + "|".join(sorted(names)) + ")$"
                cmd = ["./build-release/matrices", "--benchmark_filter=" + expr,
                       "--benchmark_repetitions=15", "--benchmark_min_time=0.5s",
                       "--benchmark_enable_random_interleaving=true", "--benchmark_out_format=json",
                       "--benchmark_out=" + str(path)]
                log.write(f"## {d} / {launch}\n\n```bash\n{shlex.join(cmd)} < {src}\n```\n\n")
                log.write(f"- Before: {snapshot()}\n")
                start = time.monotonic()
                with src.open("rb") as inp, (folder / "stdout.log").open("xb") as out, \
                        (folder / "stderr.log").open("xb") as err:
                    proc = subprocess.run(cmd, stdin=inp, stdout=out, stderr=err)
                elapsed = time.monotonic() - start
                log.write(f"- After: {snapshot()}\n- Exit {proc.returncode}, {elapsed:.1f} s · "
                          f"[JSON]({d}/{launch}/benchmark.json) · [stdout]({d}/{launch}/stdout.log) · "
                          f"[stderr]({d}/{launch}/stderr.log)\n")
                proc.check_returncode()
                checked = read_run(path, names)
                log.write(f"- Passed: {len(checked)} cases × 15 samples.\n\n")
                print(d, launch, len(checked), round(elapsed, 1), flush=True)


if __name__ == "__main__":
    run()
