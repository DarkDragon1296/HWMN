import unittest

from research.tools.dense_small import ALGS, LAYOUTS, SIZES, checked_pairs, first, growth, tables


class SmallDenseTest(unittest.TestCase):
    def test_milestones(self):
        self.assertEqual(first({4: 15, 3: 10}, 10), 3)
        self.assertEqual(first({2: 15}, 100), "not reached")

    def test_growth(self):
        self.assertEqual(growth({2: 4, 3: 12}, 3), (3, 2))
        self.assertEqual(growth({2: 4}, 2), (None, 2))

    def test_missing_partner(self):
        with self.assertRaises(ValueError):
            checked_pairs({"LU/Bf/dense/2/batch_1": []}, {"LU/Bf/dense/2/batch_1": 500})

    def test_sensitivity(self):
        values = dict(Bareiss=1, LU=2, Gauss=3, Recursion=10)
        stats = {(a, l, n): dict(median_s=values[a] * n**3 * (1 if l == "Bf" else 2), sd_s=0)
                 for n in SIZES for a in ALGS for l in LAYOUTS}
        data = tables(stats)
        self.assertEqual(data["layouts"][0]["reduction_pct"], 50)
        self.assertEqual(data["doubling"][0]["ratio"], 8)
        self.assertEqual(data["milestones"][1]["fastest_at_8"], "LU")
        self.assertEqual(data["milestones"][1]["recursion_over_best_at_8"], 5)
