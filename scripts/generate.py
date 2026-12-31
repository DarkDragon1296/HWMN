"""
Generate reproducible matrix batches with known determinants (0, +1 or -1).

Output to stdout: batch count, then for each batch "dimension count family",
followed by each determinant and the corresponding matrix rows.
"""

import argparse
import sys

import numpy as np


FAMILIES = ("dense", "no_swap", "max_swap", "triangular", "singular", "sparse")


def generate_matrix(n, rng, family="dense"):
    # Binary fractions keep the products exact in float64 at benchmark sizes.
    # Each off-diagonal row sum in either factor is less than 1/2.
    scale = 8 * (1 << (n - 1).bit_length())
    entries = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4], size=(n, n)) / scale
    lower = np.tril(entries, -1)
    upper = np.triu(entries, 1)
    np.fill_diagonal(lower, 1)
    np.fill_diagonal(upper, 1)

    # Consume the same random draws for every family, including the shuffle,
    # so later matrices also match the original dense generator.
    determinant = 1
    order = np.arange(n)
    for i in range(n - 1, 0, -1):
        j = rng.integers(i + 1)
        if i != j:
            order[i], order[j] = order[j], order[i]
            determinant = -determinant

    if family == "triangular":
        return 1, upper
    if family == "sparse":
        # Bidiagonal unit factors give a tridiagonal product with det = 1.
        lower = np.triu(lower, -1)
        upper = np.tril(upper, 1)

    matrix = lower @ upper
    if family == "dense":
        return determinant, matrix[order]
    if family in ("no_swap", "sparse"):
        return 1, matrix
    if family == "max_swap":
        # Left rotation places the next pivot in the last row at every step.
        return (-1) ** (n - 1), np.roll(matrix, -1, axis=0)
    if family == "singular":
        # Identical first two columns force an early zero pivot.
        if n == 1:
            matrix[0, 0] = 0
        else:
            matrix[:, 1] = matrix[:, 0]
        return 0, matrix
    raise ValueError(f"unknown matrix family: {family}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python3 scripts/generate.py --batch 16 50 > dense.txt
  python3 scripts/generate.py --family no_swap max_swap --batch 32 100 --batch 64 50 > paired.txt

Families:
  dense       Randomly permuted product of unit triangular factors
  no_swap     Same product in natural pivot order
  max_swap    Same product rotated for n-1 partial-pivoting swaps
  triangular  Unit upper triangular
  singular    Duplicate first two columns (zero for n=1)
  sparse      Tridiagonal product of unit bidiagonal factors

Requires NumPy. Use the same seed and batch order to reproduce a dataset.""",
    )
    parser.add_argument("--seed", type=int, default=149, help="nonnegative random seed (default: 149)")
    parser.add_argument("--family", nargs="+", choices=FAMILIES, default=["dense"],
                        help="generate every requested batch for each family (default: dense)")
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

    print(len(batches) * len(args.family))
    for family in args.family:
        rng = np.random.default_rng(args.seed)
        for n, count in batches:
            print(n, count, family)
            for _ in range(count):
                determinant, matrix = generate_matrix(n, rng, family)
                print(determinant)
                np.savetxt(sys.stdout, matrix, fmt="%.17g")


if __name__ == "__main__":
    main()
