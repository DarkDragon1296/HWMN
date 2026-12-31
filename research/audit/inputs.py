"""Check archived matrices against the five recipes, without writing new datasets."""
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path.cwd()))
from scripts.generate import generate_matrix


def verify(name, recipe):
    families = recipe.split("--family ")[1].split("--seed")[0].split()
    batches = re.findall(r"--batch (\d+) (\d+)", recipe)
    seed = int(re.search(r"--seed (\d+)", recipe)[1])
    index = total = errors = 0
    with open(f"research/datasets/historical/{name}.txt") as src:
        if int(src.readline()) != len(batches) * len(families):
            raise ValueError(f"{name}: batch count")
        for family in families:
            rng = np.random.default_rng(seed)
            for n, count in batches:
                index += 1
                if src.readline().split() != [n, count, family]:
                    raise ValueError(f"{name}: header {index}")
                n = int(n)
                for i in range(1, int(count) + 1):
                    total += 1
                    expected, matrix = generate_matrix(n, rng, family)
                    try:
                        det = float(src.readline())
                        actual = np.loadtxt(src, max_rows=n, comments=None, ndmin=2)
                    except ValueError as exc:
                        raise ValueError((name, index, i)) from exc
                    if det != expected or not np.array_equal(actual, matrix):
                        errors += 1
                        if errors == 1:
                            print("First mismatch:", name, index, i)
                    if (name, index, i) == ("dense_large", 6, 82):
                        print("Regression case:", n, det, np.array_equal(actual, matrix))
        if src.read().strip():
            raise ValueError(f"{name}: trailing input")
    print(name, index, "batches,", total, "matrices,", errors, "mismatches", flush=True)
    return errors


if __name__ == "__main__":
    plan = Path("research/00-experimental-integrity.md").read_text()
    recipes = re.findall(r"### `(\w+)`\n\n```bash\n(.*?)```", plan, re.S)
    if len(recipes) != 5:
        raise ValueError("Expected five generation recipes")
    sys.exit(bool(sum(verify(*recipe) for recipe in recipes)))
