"""
Plot determinant timings and paired speedups from Google Benchmark JSON.

Points are medians. Runtime bars show variation across repeated batch timings,
not across individual matrices. Speedup compares matching Bf and Jg batches.
"""

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re
from statistics import median, quantiles, stdev
import sys


NAME = re.compile(r"([^/]+)/(Bf|Jg)/([^/]+)/(\d+)/batch_(\d+)(?:/.*)?")
COLORS = {"Bareiss": "#0072B2", "Gauss": "#D55E00", "LU": "#009E73", "Recursion": "#A44989"}
STYLES = {"Bf": "o-", "Jg": "s--"}
BARS = {"stddev": "±1 sample SD", "iqr": "25th–75th percentiles",
        "minmax": "minimum–maximum", "none": "no error bars"}


def select_family(rows, requested):
    """Keep distinct workloads out of the same timing and speedup summaries."""
    available = set()
    for row in rows:
        match = NAME.fullmatch(row.get("run_name", row.get("name", "")))
        if match:
            available.add(match[3])
    if not available:
        raise ValueError("no determinant benchmark names found")
    if requested in available:
        return requested
    if requested is None and len(available) == 1:
        return available.pop()
    raise ValueError("select --family from: " + ", ".join(sorted(available)))


def collect(rows, family, algorithms=COLORS, layouts=STYLES):
    """Keep raw repetitions separate from Google Benchmark's summaries."""
    samples = defaultdict(list)
    aggregates = defaultdict(dict)
    for row in rows:
        name = row.get("run_name", row.get("name", ""))
        match = NAME.fullmatch(name)
        if (not match or match[3] != family or match[1] not in algorithms
                or match[2] not in layouts):
            continue
        if row.get("error_occurred") or row.get("skipped"):
            print(f"Skipping {name}: {row.get('error_message', 'skipped')}", file=sys.stderr)
            continue

        algorithm, layout, _, size, batch = match.groups()
        key = algorithm, int(size), int(batch), layout
        aggregate = row.get("aggregate_name")
        if aggregate and aggregate not in ("median", "stddev"):
            continue
        seconds = row.get("seconds_per_det")
        if (not isinstance(seconds, (float, int)) or not math.isfinite(seconds)
                or seconds < 0 or (seconds == 0 and aggregate != "stddev")):
            print(f"Skipping {name}: invalid seconds_per_det", file=sys.stderr)
            continue
        if aggregate:
            aggregates[key][aggregate] = seconds
        else:
            samples[key].append(seconds)

    return samples, aggregates


def spread(values, mode, reported_sd=None):
    """Return distances below and above the median, or None if unavailable."""
    if mode == "stddev":
        sd = stdev(values) if len(values) >= 2 else reported_sd
        return (sd, sd) if sd is not None else None
    if mode == "none" or len(values) < 2:
        return None
    if mode == "iqr":
        low, _, high = quantiles(values, n=4, method="inclusive")
    else:
        low, high = min(values), max(values)
    center = median(values)
    return center - low, high - center


def summarize(data, mode="stddev"):
    """Give each batch equal weight and compute ratios before combining batches."""
    samples, aggregates = data
    times = {key: stats["median"] for key, stats in aggregates.items() if "median" in stats}
    times.update({key: median(values) for key, values in samples.items()})
    timings = defaultdict(list)
    errors = defaultdict(list)
    ratios = defaultdict(list)
    for (algorithm, size, batch, layout), seconds in times.items():
        point = algorithm, layout, size
        key = algorithm, size, batch, layout
        timings[point].append(seconds)
        error = spread(samples.get(key, []), mode, aggregates.get(key, {}).get("stddev"))
        if error is not None:
            errors[point].append(error)
        partner = algorithm, size, batch, "Jg"
        if layout == "Bf" and partner in times:
            ratios[algorithm, size].append(seconds / times[partner])

    bars = {}
    for key, pairs in errors.items():
        low, high = zip(*pairs)
        bars[key] = median(low), median(high)
    return ({key: median(values) for key, values in timings.items()},
            {key: median(values) for key, values in ratios.items()}, bars)


def plot(timings, ratios, bars, args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    panels = ["runtime", "speedup"] if args.plot == "both" else [args.plot]
    fig, axes = plt.subplots(len(panels), 1, figsize=(11, 4 * len(panels) + 1),
                             sharex=True, squeeze=False, layout="constrained")
    panels = dict(zip(panels, axes[:, 0]))
    fig.suptitle(f"Determinant benchmarks — {args.family}")
    sizes = sorted({key[2] for key in timings})
    if "runtime" in panels:
        runtime = panels["runtime"]
        scales = [1e9 / n**3 if args.normalize else 1e6 for n in sizes]
        for algorithm, color in COLORS.items():
            for layout, style in STYLES.items():
                keys = [(algorithm, layout, n) for n in sizes]
                if not any(key in timings for key in keys):
                    continue
                values = [timings.get(k, math.nan) * s for k, s in zip(keys, scales)]
                runtime.plot(sizes, values, style, color=color, label=f"{algorithm} / {layout}")
                for n, key, value, scale in zip(sizes, keys, values, scales):
                    if key in bars:
                        low, high = bars[key]
                        runtime.errorbar(n, value, yerr=[[low * scale], [high * scale]],
                                         fmt="none", color=color, capsize=3)
        if args.cubic:
            import numpy as np

            # Match the median normalized time across all displayed points.
            coefficient = median(t / n**3 for (_, _, n), t in timings.items())
            dimensions = np.geomspace(sizes[0], sizes[-1], 300)
            runtime.plot(dimensions, coefficient * dimensions**3 * 1e6,
                         "k:", label="Reference: C · n³")
        runtime.set_yscale(args.yscale)
        runtime.set_ylabel("CPU time / n³ (ns)" if args.normalize else "CPU time per determinant (µs)")
        runtime.set_title("Median · " + (BARS[args.error_bars] if bars else "no error bars"))
        runtime.legend(ncol=2)

    if "speedup" in panels:
        speedup = panels["speedup"]
        for algorithm, color in COLORS.items():
            values = [ratios.get((algorithm, n), math.nan) for n in sizes]
            if any(math.isfinite(v) for v in values):
                speedup.plot(sizes, values, "o-", color=color, label=algorithm)
        speedup.axhline(1, color="gray", linestyle=":")
        speedup.set_ylabel("Speedup (Bf time / Jg time)")
        if ratios:
            speedup.set_title("Above 1: Jg faster    ·    Below 1: Bf faster")
            speedup.legend()
        else:
            speedup.set_title("No matching Bf and Jg batches")
    bottom = axes[-1, 0]
    bottom.set_xlabel("Matrix dimension n")
    if args.xscale == "log":
        bottom.set_xscale("log", base=2)
    bottom.set_xticks(sizes, labels=[str(n) for n in sizes])
    for axis in panels.values():
        axis.grid(alpha=0.25)
    fig.savefig(args.output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python3 scripts/plot.py results.json --algorithms LU Gauss --cubic
  python3 scripts/plot.py results.json --layouts Bf --normalize --yscale linear
  python3 scripts/plot.py results.json --plot speedup --output speedup.svg
  python3 scripts/plot.py paired.json --family max_swap --output max_swap.png

Requires Matplotlib. Use --benchmark_repetitions=7 to record repeated timings.
Bars are omitted where spread is unavailable. Repeated batches of the same
size contribute equally: centers and bar lengths are medians across batches.""")
    parser.add_argument("results", type=Path, help="Google Benchmark JSON file")
    parser.add_argument("--family", help="family to plot; required only for mixed results "
                        "(dense, no_swap, max_swap, triangular, singular, sparse)")
    parser.add_argument("--algorithms", nargs="+", choices=COLORS, default=list(COLORS),
                        help="one or more algorithms (default: all)")
    parser.add_argument("--layouts", nargs="+", choices=STYLES, default=list(STYLES),
                        help="storage layouts (default: both; one implies runtime only)")
    parser.add_argument("--plot", choices=["runtime", "speedup", "both"],
                        help="panels to draw (default: both when comparing layouts)")
    parser.add_argument("--error-bars", choices=BARS, default="stddev",
                        help="runtime spread: sample standard deviation (default), "
                             "interquartile range, full range, or none")
    parser.add_argument("--xscale", choices=["linear", "log"], default="log",
                        help="dimension axis (default: log base 2)")
    parser.add_argument("--yscale", choices=["linear", "log"], default="log",
                        help="runtime axis (default: log; speedup stays linear)")
    scaling = parser.add_mutually_exclusive_group()
    scaling.add_argument("--normalize", action="store_true",
                         help="plot T(n)/n³ in ns; cubic growth appears flat")
    scaling.add_argument("--cubic", action="store_true",
                         help="overlay C·n³ with C = median of displayed T(n)/n³")
    parser.add_argument("--output", type=Path, default=Path("determinants.png"),
                        help="PNG, SVG or PDF path (default: determinants.png)")
    args = parser.parse_args()
    if len(set(args.layouts)) == 1:
        if args.plot in ("speedup", "both"):
            parser.error("speedup requires both Bf and Jg")
        args.plot = "runtime"
    args.plot = args.plot or "both"
    if args.plot == "speedup" and (args.cubic or args.normalize):
        parser.error("--cubic and --normalize require a runtime panel")
    try:
        with args.results.open(encoding="utf-8") as source:
            rows = json.load(source)["benchmarks"]
        args.family = select_family(rows, args.family)
        data = collect(rows, args.family, args.algorithms, args.layouts)
        timings, ratios, bars = summarize(data, args.error_bars)
        if not timings:
            parser.error("no usable determinant timings match the selected filters")
        if args.plot == "speedup" and not ratios:
            parser.error("no matching Bf and Jg batches")
        plot(timings, ratios, bars, args)
    except (OSError, ValueError, KeyError, ImportError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
