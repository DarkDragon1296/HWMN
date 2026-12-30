"""
Write dense matrix batches to stdout.

Format: batch count, then for each batch a line "dimension count dense",
followed by each determinant on its own line and the corresponding matrix rows.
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=149, help="random seed (default: 149)")
    parser.add_argument(
        "--batch", type=int, nargs=2, action="append", metavar=("DIMENSION", "COUNT"),
        help="repeat for multiple batches (default: 4 10, 8 10, 16 10)",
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
