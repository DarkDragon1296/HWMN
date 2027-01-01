"""Plot all seven repetitions for two flagged cache comparisons."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path("research")
rows = json.loads((root / "results/historical/cache.json").read_text())["benchmarks"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
for ax, alg, n, batch, factor, unit in [
    (axes[0], "Gauss", 64, 2, 1e6, "µs"),
    (axes[1], "LU", 513, 12, 1e3, "ms"),
]:
    for layout, style in [("Bf", "o-"), ("Jg", "s--")]:
        name = f"{alg}/{layout}/no_swap/{n}/batch_{batch}"
        series = sorted((r["repetition_index"] + 1, factor * r["seconds_per_det"])
                        for r in rows if r["run_name"] == name and r["run_type"] == "iteration")
        x, y = zip(*series)
        ax.plot(x, y, style, label=layout)
    ax.set(title=f"{alg} · n = {n}", ylabel=f"CPU time per determinant ({unit})",
           xlabel="Repetition within each layout", xticks=range(1, 8), ylim=(0, None))
    ax.grid(alpha=0.25)
    ax.legend(loc="upper right" if n == 64 else "center right")
with (root / "work/audit/repetitions.svg").open("xb") as out:
    fig.savefig(out, format="svg")
