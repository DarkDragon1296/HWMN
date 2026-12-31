import unittest

import numpy as np

from scripts.generate import FAMILIES, generate_matrix


def pivot_count(matrix):
    """Count swaps during Gaussian elimination with partial pivoting."""
    a = matrix.copy()
    swaps = 0
    for k in range(len(a) - 1):
        pivot = k + np.argmax(np.abs(a[k:, k]))
        if pivot != k:
            a[[k, pivot]] = a[[pivot, k]]
            swaps += 1
        factors = a[k + 1:, k] / a[k, k]
        a[k + 1:, k + 1:] -= factors[:, None] * a[k, k + 1:]
    return swaps


class GeneratorTest(unittest.TestCase):
    def test_known_determinants(self):
        for family in FAMILIES:
            rng = np.random.default_rng(149)
            for n in (1, 2, 7, 16):
                with self.subTest(family=family, n=n):
                    expected, matrix = generate_matrix(n, rng, family)
                    self.assertAlmostEqual(np.linalg.det(matrix), expected, delta=1e-12)

    def test_same_entries_and_controlled_pivots_across_batches(self):
        streams = {f: np.random.default_rng(149) for f in ("dense", "no_swap", "max_swap")}
        for n in (1, 4, 4, 7, 64):
            matrices = {f: generate_matrix(n, rng, f)[1] for f, rng in streams.items()}
            base = matrices["no_swap"]
            np.testing.assert_array_equal(np.roll(base, -1, axis=0), matrices["max_swap"])
            dense = matrices["dense"]
            np.testing.assert_array_equal(dense[np.argsort(np.abs(dense).argmax(axis=1))], base)
            self.assertEqual(pivot_count(base), 0)
            self.assertEqual(pivot_count(matrices["max_swap"]), n - 1)

    def test_structured_families(self):
        rng = np.random.default_rng(42)
        _, triangular = generate_matrix(8, rng, "triangular")
        np.testing.assert_array_equal(triangular, np.triu(triangular))
        _, singular = generate_matrix(8, rng, "singular")
        np.testing.assert_array_equal(singular[:, 0], singular[:, 1])
        _, sparse = generate_matrix(8, rng, "sparse")
        self.assertEqual(np.count_nonzero(sparse), 3 * 8 - 2)
