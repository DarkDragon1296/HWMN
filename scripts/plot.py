"""
Plot determinant timings and paired speedups from Google Benchmark JSON.

Usage: python3 scripts/plot.py results.json --output dense.png
"""

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re
from statistics import median
import sys


NAME = re.compile(r"([^/]+)/(Bf|Jg)/([^/]+)/(\d+)/batch_(\d+)(?:/.*)?")


def collect(rows, family):
    """Return one time in seconds per algorithm, dimension, batch and layout."""
    samples = defaultdict(list)
    medians = {}
    for row in rows:
        name = row.get("run_name", row.get("name", ""))
        match = NAME.fullmatch(name)
        if not match or match[3] != family:
            continue
        if row.get("error_occurred") or row.get("skipped"):
            print(f"Skipping {name}: {row.get('error_message', 'skipped')}", file=sys.stderr)
            continue

        algorithm, layout, _, size, batch = match.groups()
        key = algorithm, int(size), int(batch), layout
        aggregate = row.get("aggregate_name")
        if aggregate and aggregate != "median":
            continue
        seconds = row.get("seconds_per_det")
        if not isinstance(seconds, (float, int)) or not math.isfinite(seconds) or seconds <= 0:
            print(f"Skipping {name}: invalid seconds_per_det", file=sys.stderr)
            continue
        if aggregate == "median":
            medians[key] = seconds
        else:
            samples[key].append(seconds)

    # Prefer raw repetitions; also support --benchmark_report_aggregates_only.
    for key, values in samples.items():
        medians[key] = median(values)
    return medians


def summarize(times):
    """Give each batch equal weight and compute ratios before combining batches."""
    timings = defaultdict(list)
    ratios = defaultdict(list)
    for (algorithm, size, batch, layout), seconds in times.items():
        timings[algorithm, layout, size].append(seconds)
        partner = algorithm, size, batch, "Jg"
        if layout == "Bf" and partner in times:
            ratios[algorithm, size].append(seconds / times[partner])

    return ({key: median(values) for key, values in timings.items()},
            {key: median(values) for key, values in ratios.items()})


def plot(times, family, output):
    import matplotlib.pyplot as plt

    timings, ratios = summarize(times)
    fig, (runtime, speedup) = plt.subplots(
        2, 1, figsize=(10, 8), sharex=True, layout="constrained"
    )
    fig.suptitle(f"Determinant benchmarks — {family}")
    algorithms = sorted({key[0] for key in timings})
    sizes = sorted({key[2] for key in timings})
    for index, algorithm in enumerate(algorithms):
        color = f"C{index}"
        for layout, style in (("Bf", "o-"), ("Jg", "s--")):
            values = [timings.get((algorithm, layout, n), math.nan) for n in sizes]
            if any(math.isfinite(v) for v in values):
                runtime.plot(sizes, [v * 1e6 for v in values], style, color=color,
                             label=f"{algorithm} / {layout}")

        values = [ratios.get((algorithm, n), math.nan) for n in sizes]
        if any(math.isfinite(v) for v in values):
            speedup.plot(sizes, values, "o-", color=color, label=algorithm)

    runtime.set_yscale("log")
    runtime.set_ylabel("Median CPU time per determinant (µs)")
    runtime.legend(ncol=2)
    speedup.axhline(1, color="gray", linestyle=":")
    speedup.set_ylabel("Speedup (Bf time / Jg time)")
    speedup.set_xlabel("Matrix dimension n")
    if ratios:
        speedup.set_title("Above 1: Jg faster    ·    Below 1: Bf faster")
        speedup.legend()
    else:
        speedup.set_title("No matching Bf and Jg batches")
    speedup.set_xscale("log", base=2)
    speedup.set_xticks(sizes, labels=[str(n) for n in sizes])
    for axis in (runtime, speedup):
        axis.grid(alpha=0.25)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="Google Benchmark JSON file")
    parser.add_argument("--family", default="dense")
    parser.add_argument("--output", type=Path, default=Path("determinants.png"))
    args = parser.parse_args()
    try:
        with args.results.open(encoding="utf-8") as source:
            times = collect(json.load(source)["benchmarks"], args.family)
        if not times:
            parser.error(f"no usable determinant timings for family {args.family!r}")
        plot(times, args.family, args.output)
    except (OSError, ValueError, KeyError, ImportError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
