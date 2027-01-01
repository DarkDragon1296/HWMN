"""Compare separate launches with the original Step 0 measurements."""
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import median, mean, stdev

from research.tools.confirm import ROOT, PLAN, cases, read_run

RUNS = ("historical", "1", "2", "3")


def describe(values):
    mid = median(values)
    return dict(count=len(values), median_us=mid*1e6, sd_us=stdev(values)*1e6,
                cv_pct=100*stdev(values)/mean(values),
                first_vs_rest_pct=100*(values[0]/median(values[1:])-1),
                late_vs_early_pct=100*(median(values[-5:])/median(values[:5])-1)
                if len(values) == 15 else None)


def compare(left, right):
    ratio = left["median_us"]/right["median_us"]
    overlap = abs(left["median_us"]-right["median_us"]) <= left["sd_us"]+right["sd_us"]
    return ratio, overlap


def neighborhood(times, n):
    costs = [times[i]/i**3 for i in (n-1, n, n+1)]
    return 100*(costs[1]/mean([costs[0], costs[2]])-1)


def collect():
    with open("research/work/audit/variability.csv") as f:
        old = {(r["dataset"], r["case"]): r for r in csv.DictReader(f)}
    data = {}
    for dataset in PLAN:
        expected = cases(dataset)
        raw = defaultdict(dict)
        path = Path("research/results/historical") / (dataset + ".json")
        for r in json.loads(path.read_text())["benchmarks"]:
            if r["run_name"] in expected and r["run_type"] == "iteration":
                raw[r["run_name"]][r["repetition_index"]] = r["seconds_per_det"]
        for run in RUNS:
            if run == "historical":
                samples = {k: [raw[k][i] for i in range(7)] for k in expected}
            else:
                samples = read_run(ROOT / dataset / run / "benchmark.json", expected)
            for name, values in samples.items():
                stats = describe(values)
                if run == "historical":
                    ref = old[dataset, name]
                    if not math.isclose(stats["median_us"], float(ref["median_s"])*1e6):
                        raise ValueError(name)
                a, layout, family, n, batch = name.split("/")
                data[dataset, a, family, int(n), layout, run] = dict(
                    dataset=dataset, case=name, run=run, **stats)
    return data


def summarize(data):
    tables = {"timings": list(data.values()), "pairs": [], "cache": [], "algorithms": []}
    for d, a, f, n in sorted({k[:4] for k in data}):
        for run in RUNS:
            bf, jg = [data[d, a, f, n, l, run] for l in ("Bf", "Jg")]
            ratio, overlap = compare(bf, jg)
            tables["pairs"].append(dict(dataset=d, algorithm=a, family=f, n=n, run=run,
                                        bf_us=bf["median_us"], jg_us=jg["median_us"],
                                        bf_over_jg=ratio, overlap=overlap,
                                        high_cv=max(bf["cv_pct"], jg["cv_pct"]) > 10))
            for l in ("Bf", "Jg"):
                if d == "cache" and n in (64, 128, 256, 512):
                    times = {i: data[d, a, f, i, l, run]["median_us"] for i in (n-1, n, n+1)}
                    tables["cache"].append(dict(algorithm=a, n=n, layout=l, run=run,
                                                change_pct=neighborhood(times, n)))
                if d in ("dense_small", "structured") and a == "Bareiss":
                    ratio, overlap = compare(data[d, a, f, n, l, run], data[d, "LU", f, n, l, run])
                    tables["algorithms"].append(dict(dataset=d, n=n, layout=l, run=run,
                                                     bareiss_over_lu=ratio, overlap=overlap))
    return tables


def report_figures(out):
    """Render the report directly from the three small-dense repeat files."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 10})
    sizes = range(2, 9)
    expected = {f"{a}/{l}/dense/{n}/batch_{n-1}": count
                for n, count in zip(sizes, (500, 500, 200, 100, 50, 20, 5))
                for a in ("Bareiss", "LU") for l in ("Bf", "Jg")}
    times = {}
    for run in RUNS[1:]:
        for name, samples in read_run(ROOT / "dense_small" / run / "benchmark.json", expected).items():
            alg, layout, _, n, _ = name.split("/")
            times[alg, layout, int(n), run] = describe(samples)
    out.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained", sharey=True)
    for ax, alg in zip(axes, ("Bareiss", "LU")):
        for layout, color in (("Bf", "#0072B2"), ("Jg", "#D55E00")):
            for run, offset in zip(RUNS[1:], (-.17, 0, .17)):
                rows = [times[alg, layout, n, run] for n in sizes]
                ax.errorbar([n+offset for n in sizes], [r["median_us"]*1000 for r in rows],
                            yerr=[r["sd_us"]*1000 for r in rows], fmt="o" if layout == "Bf" else "s",
                            color=color, markersize=4, capsize=2, label=layout if run == "1" else None)
        ax.set(title=alg, xlabel="Matrix dimension", xticks=list(sizes), ylim=(0, None))
        ax.grid(axis="y", alpha=.25)
        ax.legend(loc="upper left")
    axes[0].set_ylabel("CPU time per determinant (ns)")
    fig.savefig(out / "small-dense.svg")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained", sharey=True)
    for ax, layout in zip(axes, ("Bf", "Jg")):
        for run, marker, color in zip(RUNS[1:], "os^", ("#0072B2", "#D55E00", "#008760")):
            ratios = [times["Bareiss", layout, n, run]["median_us"] /
                      times["LU", layout, n, run]["median_us"] for n in sizes]
            ax.plot(sizes, ratios, marker=marker, color=color, label=f"Run {run}")
        ax.axhline(1, color="black", ls=":")
        ax.set(title=layout, xlabel="Matrix dimension", xticks=list(sizes))
        ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Median CPU time · Bareiss / LU")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncol=3)
    fig.savefig(out / "bareiss-lu.svg")
    plt.close(fig)


def figures(data, tables, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 10})
    colors = ("#677581", "#0072B2", "#D55E00", "#008760")
    labels = ["Historical", "Round 1", "Round 2", "Round 3"]
    flagged = [k[:-1] for k, s in data.items() if k[-1] == "historical" and s["cv_pct"] > 10]
    flagged.sort(key=lambda k: data[*k, "historical"]["cv_pct"])
    fig, ax = plt.subplots(figsize=(10, 7), layout="constrained")
    for i, run in enumerate(RUNS):
        ax.scatter([data[*k, run]["cv_pct"] for k in flagged],
                   [j + (i-1.5)*.15 for j in range(len(flagged))],
                   marker=("x", "o", "s", "^")[i], color=colors[i], label=labels[i])
    ax.set_yticks(range(len(flagged)), [f"{d} · {a}/{l} · {f} {n}" for d, a, f, n, l in flagged])
    ax.axvline(10, color="gray", ls="--")
    ax.set(xscale="log", xlabel="Within-launch CV (%) · logarithmic scale",
           title="Timing variation in the 15 originally flagged cases")
    ax.grid(axis="y", alpha=.2)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.05), ncol=4)
    fig.savefig(out / "variability.svg")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained", sharey=True)
    for ax, l in zip(axes, ("Bf", "Jg")):
        for i, run in enumerate(RUNS):
            rows = [r for r in tables["algorithms"] if r["dataset"] == "dense_small"
                    and r["layout"] == l and r["run"] == run]
            ax.plot([r["n"] for r in rows], [r["bareiss_over_lu"] for r in rows],
                    marker="os^D"[i], ls="--" if not i else "-", color=colors[i], label=labels[i])
        ax.axhline(1, color="black", ls=":")
        ax.set(title=l, xlabel="Matrix dimension", xticks=range(2, 9))
        ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Median CPU time · Bareiss / LU")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncol=4)
    fig.savefig(out / "bareiss-lu.svg")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, l in zip(axes, ("Bf", "Jg")):
        for i, run in enumerate(RUNS):
            rows = [r for r in tables["cache"] if r["layout"] == l and r["run"] == run]
            ax.scatter([j+(i-1.5)*.15 for j in range(len(rows))], [r["change_pct"] for r in rows],
                       marker="os^D"[i], color=colors[i], label=labels[i])
        ax.set_xticks(range(len(rows)), [f"{r['algorithm']}\n{r['n']}" for r in rows])
        ax.set_title(l)
        ax.axhline(0, color="black", ls=":")
        ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Normalized time vs. neighbors (%)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncol=4)
    fig.savefig(out / "neighborhoods.svg")
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), layout="constrained", sharey=True)
    for i, ax in enumerate(axes, 1):
        samples = read_run(ROOT / "pivoting" / str(i) / "benchmark.json", cases("pivoting"))
        for j, (family, batch) in enumerate((("no_swap", 5), ("dense", 11), ("max_swap", 17))):
            values = samples[f"Bareiss/Jg/{family}/256/batch_{batch}"]
            ax.scatter(range(1, 16), [t*1000 for t in values], marker="os^"[j],
                       color=colors[j+1], label=family, alpha=.8)
        ax.set(title=f"Round {i}", xticks=range(1, 16, 2), xlabel="Repetition within case")
        ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Bareiss / Jg at 256 (ms per determinant)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncol=3)
    fig.savefig(out / "pivoting.svg")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-only", action="store_true",
                        help="render the two small-dense report figures from repeat JSON only")
    if parser.parse_args().report_only:
        report_figures(Path("research/figures"))
        raise SystemExit(0)
    data = collect()
    tables = summarize(data)
    for folder in ("tables", "figures"):
        (ROOT / folder).mkdir(exist_ok=True)
    for name, rows in tables.items():
        with (ROOT / "tables" / (name + ".csv")).open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    figures(data, tables, ROOT / "figures")
    for run in RUNS:
        rows = [s for k, s in data.items() if k[-1] == run]
        pairs = [r for r in tables["pairs"] if r["run"] == run]
        print(run, len(rows), "cases", sum(s["count"] for s in rows), "samples",
              "median CV", round(median(s["cv_pct"] for s in rows), 3),
              "above 10%", sum(s["cv_pct"] > 10 for s in rows),
              "overlaps", sum(r["overlap"] for r in pairs),
              "Bf wins", sum(r["bf_over_jg"] < 1 for r in pairs))
