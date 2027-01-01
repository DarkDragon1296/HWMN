"""Reproduce the Step 1 tables and figures from the archived run."""
import csv
import json
import math
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from research.work.audit.analyze import checked_pairs, reject, require
from scripts.plot import COLORS, STYLES

SIZES = range(2, 9)
COUNTS = dict(zip(SIZES, (500, 500, 200, 100, 50, 20, 5)))
LAYOUTS = ("Bf", "Jg")
ELIM = ("Bareiss", "Gauss", "LU")
ALGS = (*ELIM, "Recursion")


def load():
    path = Path("research/results/historical/dense_small.json")
    groups = defaultdict(list)
    for row in json.loads(path.read_text(), parse_constant=reject)["benchmarks"]:
        groups[row["run_name"]].append(row)
    names = {(a, l, n): f"{a}/{l}/dense/{n}/batch_{n-1}"
             for n in SIZES for l in LAYOUTS for a in ALGS}
    expected = {name: COUNTS[n] for (_, _, n), name in names.items()}
    stats = checked_pairs(groups, expected)
    for filename in ("coverage", "variability"):
        with open(f"research/work/audit/{filename}.csv") as src:
            rows = [r for r in csv.DictReader(src) if r["dataset"] == "dense_small"]
        require(len(rows) == len(expected) and {r["case"] for r in rows} == set(expected), filename)
        for r in rows:
            name = r["case"]
            if filename == "coverage":
                require(int(r["batch_size"]) == expected[name] and r["eligible"] == "True"
                        and r["repetitions"] == "7" and r["partner"] == "present", name)
            else:
                for field, value in stats[name].items():
                    require(math.isclose(float(r[field]), value, rel_tol=1e-10), (name, field))
    samples = {}
    for key, name in names.items():
        raw = sorted((r["repetition_index"], r["seconds_per_det"] * 1e9)
                     for r in groups[name] if r["run_type"] == "iteration")
        samples[key] = [v for _, v in raw]
    return {key: stats[name] for key, name in names.items()}, samples


def first(ratios, threshold):
    return next((n for n in sorted(ratios) if ratios[n] >= threshold), "not reached")


def growth(times, n):
    return times[n] / times[n-1] if n-1 in times else None, times[n] / math.factorial(n)


def tables(stats):
    times = {key: v["median_s"] * 1e9 for key, v in stats.items()}
    output = defaultdict(list)
    for (a, l, n), row in stats.items():
        output["timings"].append(dict(n=n, algorithm=a, layout=l, **row))
        if l == "Bf":
            bf, jg = times[a, l, n], times[a, "Jg", n]
            output["layouts"].append(dict(n=n, algorithm=a, bf_ns=bf, jg_ns=jg,
                                           bf_over_jg=bf/jg, reduction_pct=100*(1-bf/jg)))
    for l in LAYOUTS:
        rec = {n: times["Recursion", l, n] for n in SIZES}
        ratios = {}
        for n in SIZES:
            factor, normalized = growth(rec, n)
            output["growth"].append(dict(n=n, layout=l, successive_ratio=factor,
                                         ns_per_factorial=normalized))
            order = sorted(ELIM, key=lambda a: times[a, l, n])
            overlaps = []
            for a, b in combinations(order, 2):
                gap = times[b, l, n] - times[a, l, n]
                if gap <= sum(stats[k, l, n]["sd_s"] * 1e9 for k in (a, b)):
                    overlaps.append(f"{a}/{b}")
            ratios[n] = rec[n] / times[order[0], l, n]
            output["rankings"].append(dict(n=n, layout=l, elimination_order=" < ".join(order),
                                           overlaps=";".join(overlaps), recursion_over_best=ratios[n]))
        for exclude in (False, True):
            winner = min(ELIM[1:] if exclude else ELIM, key=lambda a: times[a, l, 8])
            adjusted = {**ratios, 8: rec[8] / times[winner, l, 8]}
            output["milestones"].append(dict(layout=l, exclude_bareiss_at_8=exclude,
                                             fastest_at_8=winner, recursion_over_best_at_8=adjusted[8],
                                             first_10x=first(adjusted, 10), first_100x=first(adjusted, 100)))
        for a in ELIM:
            for n in (2, 3, 4):
                output["doubling"].append(dict(layout=l, algorithm=a, start=n, end=2*n,
                                               ratio=times[a, l, 2*n]/times[a, l, n]))
    return output


def figures(folder, stats, samples, data):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"svg.fonttype": "none", "font.size": 10})

    def canvas(title, panels=2):
        fig, axes = plt.subplots(1, panels, figsize=(10 if panels == 2 else 8, 4.1),
                                 layout="constrained", squeeze=False)
        fig.suptitle(title, fontweight="bold")
        for ax in axes[0]:
            ax.grid(axis="y", alpha=.25)
            ax.set(xticks=list(SIZES), xlabel="Matrix dimension n")
        return fig, axes[0]

    def save(fig, name):
        fig.savefig(folder / (name + ".svg"))
        plt.close(fig)

    for overview in (True, False):
        title = "Complete determinant calls" if overview else "Elimination methods"
        fig, axes = canvas(title + " · median ± one sample SD")
        for ax, l in zip(axes, LAYOUTS):
            for a in ALGS if overview else ELIM:
                points = [stats[a, l, n] for n in SIZES]
                scale = 1e6 if overview else 1e9
                y = [v["median_s"] * scale for v in points]
                err = [v["sd_s"] * scale for v in points]
                require(all(t > e for t, e in zip(y, err)), a)
                ax.errorbar(SIZES, y, err, fmt=STYLES[l], label=a, color=COLORS[a],
                            capsize=3, markersize=4)
            ax.set_title(l)
            ax.set_ylabel("CPU time / determinant (µs)" if overview else "CPU time / determinant (ns)")
            if overview:
                ax.set_yscale("log")
                ax.set_ylim(.012, 15000)
            else:
                ax.set_ylim(bottom=0)
            ax.legend(loc="upper left", fontsize=9)
        save(fig, "overview" if overview else "elimination")

    fig, (ax,) = canvas("Layout comparison · below 1 favors Bf", 1)
    for a in ALGS:
        ax.plot(SIZES, [r["bf_over_jg"] for r in data["layouts"] if r["algorithm"] == a],
                "o-", color=COLORS[a], label=a)
    ax.axhline(1, ls=":", color="black")
    ax.set(ylabel="Median CPU time · Bf / Jg", ylim=(.25, 1.05))
    ax.legend(ncol=4, loc="center", bbox_to_anchor=(.5, .65))
    save(fig, "layouts")

    fig, axes = canvas("Cofactor expansion · successive growth and factorial normalization")
    axes[0].plot(SIZES[1:], SIZES[1:], "k:", label="Reference: n")
    for l in LAYOUTS:
        rows = [r for r in data["growth"] if r["layout"] == l]
        for ax, key in zip(axes, ("successive_ratio", "ns_per_factorial")):
            ax.plot(SIZES, [r[key] for r in rows], STYLES[l], color=COLORS["Recursion"],
                    markerfacecolor="white" if l == "Jg" else COLORS["Recursion"], label=l)
            ax.legend()
    axes[0].set(xticks=list(SIZES[1:]), ylabel="T(n) / T(n − 1)")
    axes[1].set(ylabel="T(n) / n! (ns)")
    save(fig, "growth")

    fig, (ax,) = canvas("Bareiss · 8 × 8 · five matrices per batch", 1)
    for l in LAYOUTS:
        ax.plot(range(1, 8), samples["Bareiss", l, 8], STYLES[l], color=COLORS["Bareiss"], label=l)
    ax.set(xticks=range(1, 8), xlabel="Repetition within each layout",
           ylabel="CPU time per determinant (ns)", ylim=(0, 600))
    ax.legend(loc="center right")
    save(fig, "bareiss-8")


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    stats, samples = load()
    data = tables(stats)
    for child in ("tables", "figures"):
        (dest / child).mkdir(parents=True, exist_ok=False)
    for name, rows in data.items():
        with (dest / "tables" / (name + ".csv")).open("x", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    figures(dest / "figures", stats, samples, data)
    print("Reconciled", len(stats), "cases with Step 0;", sum(map(len, samples.values())), "samples")
