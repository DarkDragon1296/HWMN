"""
Generate reproducible dense matrices with known determinants (+1 or -1).

Output to stdout: batch count, then for each batch "dimension count dense",
followed by each determinant and the corresponding matrix rows.
"""

import argparse
import sys

import numpy as np


def generate_matrix(n, rng):
    # Binary fractions keep the products exact in float64 at benchmark sizes.
    # Each off-diagonal row sum in either factor is less than 1/2.
    scale = 8 * (1 << (n - 1).bit_length())
    entries = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4], size=(n, n)) / scale
    lower = np.tril(entries, -1)
    upper = np.triu(entries, 1)
    np.fill_diagonal(lower, 1)
    np.fill_diagonal(upper, 1)

    # Both triangular determinants are 1. Shuffle row indices so we can
    # track the sign of the permutation without moving whole rows each time.
    determinant = 1
    order = np.arange(n)
    for i in range(n - 1, 0, -1):
        j = rng.integers(i + 1)
        if i != j:
            order[i], order[j] = order[j], order[i]
            determinant = -determinant

    return determinant, (lower @ upper)[order]


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python3 scripts/generate.py --batch 16 50 > dense.txt
  python3 scripts/generate.py --seed 149 --batch 32 100 --batch 64 50 > large.txt

Requires NumPy. Use the same seed and batch order to reproduce a dataset.""",
    )
    parser.add_argument("--seed", type=int, default=149, help="nonnegative random seed (default: 149)")
    parser.add_argument(
        "--batch", type=int, nargs=2, action="append", metavar=("DIMENSION", "COUNT"),
        help="generate COUNT matrices of size DIMENSION × DIMENSION; both must be "
             "positive. Repeat for more batches (default: 4 10, 8 10, 16 10)",
    )
    args = parser.parse_args()
    batches = args.batch or [(4, 10), (8, 10), (16, 10)]
    if args.seed < 0:
        parser.error("seed must be nonnegative")
    if any(n <= 0 or count <= 0 for n, count in batches):
        parser.error("batch dimensions and counts must be positive")

    rng = np.random.default_rng(args.seed)
    print(len(batches))
    for n, count in batches:
        print(n, count, "dense")
        for _ in range(count):
            determinant, matrix = generate_matrix(n, rng)
            print(determinant)
            np.savetxt(sys.stdout, matrix, fmt="%.17g")


if __name__ == "__main__":
    main()
