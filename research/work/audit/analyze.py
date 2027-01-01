"""Reproduce the Step 0 tables and dispersion figure for the five historical runs.

Fail on inconsistencies before publishing tables. This audit expects full
seven-repetition runs with all four aggregates and successful validation.
"""
import csv
import json
import math
import re
import statistics as stats
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("research")
OUT = ROOT / "work/audit"
LIMITS = {"Recursion": 8, "Bareiss": 256, "Gauss": 1024, "LU": 1024}
UNITS = {"ns": 1e-9, "us": 1e-6, "ms": 1e-3, "s": 1}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def case_stats(rows, count):
    values = {}
    aggregates = {}
    for r in rows:
        require(not any(r.get(k) for k in ("skipped", "error_occurred", "error_message"))
                and r["repetitions"] == 7 and r["threads"] == 1, r)
        t = r["seconds_per_det"]
        if r["run_type"] == "aggregate":
            key = r["aggregate_name"]
            require(key not in aggregates, r)
            aggregates[key] = t
            continue
        i = r["repetition_index"]
        require(r["run_type"] == "iteration" and i not in values and r["iterations"] > 0
                and r["batch_size"] == count and math.isfinite(t) and t > 0, r)
        cpu = r["cpu_time"] * UNITS[r["time_unit"]] / count
        require(math.isclose(cpu, t, rel_tol=1e-10), r)
        values[i] = t
    require(set(values) == set(range(7)), values)
    sample = list(values.values())
    mean = stats.mean(sample)
    sd = stats.stdev(sample)
    summary = dict(mean=mean, median=stats.median(sample), stddev=sd, cv=sd / mean)
    require(summary.keys() == aggregates.keys(), aggregates)
    for key, value in summary.items():
        require(math.isclose(value, aggregates[key], rel_tol=1e-7), (key, value, aggregates))
    return dict(samples=len(sample), mean_s=mean, median_s=summary["median"],
                min_s=min(sample), max_s=max(sample), sd_s=sd, cv_pct=100 * sd / mean)


def band(cv):
    return "low" if cv < 2 else "moderate" if cv < 5 else "inspect" if cv <= 10 else "repeat"


def partner(name):
    return name.replace("/Bf/", "/Jg/") if "/Bf/" in name else name.replace("/Jg/", "/Bf/")


def checked_pairs(groups, expected):
    require(set(groups) == set(expected), set(groups) ^ set(expected))
    require(all(partner(k) in groups for k in groups), "missing partner")
    return {k: case_stats(groups[k], expected[k]) for k in expected}


def reject(value):
    raise ValueError(value)


def audit(path):
    run = path.stem
    data = json.loads(path.read_text(), parse_constant=reject)
    groups = defaultdict(list)
    for row in data["benchmarks"]:
        groups[row["run_name"]].append(row)
    expected = {}
    cases = {}
    with (ROOT / "datasets/historical" / (run + ".txt")).open() as src:
        batches = int(src.readline())
        headers = [line.split() for line in src if re.fullmatch(r"\d+ \d+ \w+\n?", line)]
    require(len(headers) == batches, run)
    for b, (n, count, family) in enumerate(headers, 1):
        for alg, limit in LIMITS.items():
            for layout in ("Bf", "Jg"):
                name = f"{alg}/{layout}/{family}/{n}/batch_{b}"
                cases[name] = dict(dataset=run, case=name, batch_size=count, limit=limit)
                if int(n) <= limit:
                    expected[name] = int(count)
    registrations = (OUT / "logs" / f"validate-{run}.log").read_text().splitlines()
    require(Counter(registrations) == Counter(expected.keys()), run)
    summary = checked_pairs(groups, expected)
    results = []
    for name, row in cases.items():
        if name not in expected:
            row.update(eligible=False, repetitions=0, validation="skipped", partner="n/a",
                       disposition="outside limit", reason="dimension exceeds limit")
            continue
        own, other = summary[name], summary[partner(name)]
        bf, jg = (own, other) if "/Bf/" in name else (other, own)
        ratio = bf["median_s"] / jg["median_s"]
        noisy = max(own["cv_pct"], other["cv_pct"]) > 10
        close = abs(bf["median_s"] - jg["median_s"]) <= bf["sd_s"] + jg["sd_s"]
        results.append(dict(dataset=run, case=name, **own, bf_over_jg=ratio,
                            band=band(own["cv_pct"]), bars_overlap=close))
        row.update(eligible=True, repetitions=own["samples"], validation="registered",
                   partner="present", disposition="repeat" if noisy or close else "accepted",
                   reason="pair CV > 10%" if noisy else "bars overlap" if close else "checks passed")
    print(run, len(results), "eligible,", sum(expected.values()), "checks,",
          Counter(r["band"] for r in results), "overlap", sum(r["bars_overlap"] for r in results))
    return cases.values(), results


def export(name, rows):
    with (OUT / name).open("x", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    top = sorted(rows, key=lambda x: x["cv_pct"], reverse=True)[:12][::-1]
    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    labels = [r["dataset"] + " · " + r["case"].split("/batch")[0] for r in top]
    bars = ax.barh(labels, [r["cv_pct"] for r in top], color="#246b89")
    ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set_xlim(0, max(r["cv_pct"] for r in top) * 1.15)
    ax.axvline(10, color="#ab4718", linestyle="--")
    ax.set_title("Largest timing variation across the five historical runs")
    ax.set_xlabel("Sample standard deviation / mean (%) · seven batch timings per case")
    with (OUT / "variability.svg").open("xb") as out:
        fig.savefig(out, format="svg")


if __name__ == "__main__":
    coverage, timing = [], []
    for path in sorted((ROOT / "results/historical").glob("*.json")):
        cases, results = audit(path)
        coverage.extend(cases)
        timing.extend(results)
    export("coverage.csv", coverage)
    export("variability.csv", timing)
    plot(timing)
