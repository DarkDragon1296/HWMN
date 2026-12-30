"""Run from the repository root with python3 -m unittest discover -s tests."""

import unittest

from scripts.plot import collect, summarize


class PlotTest(unittest.TestCase):
    def test_repetitions_do_not_count_aggregate_rows_twice(self):
        name = "LU/Bf/dense/16/batch_1"
        rows = [{"name": name, "seconds_per_det": t} for t in (1, 2, 9)]
        rows.append({"run_name": name, "aggregate_name": "mean", "seconds_per_det": 4})
        self.assertEqual(collect(rows, "dense"), {("LU", 16, 1, "Bf"): 2})

    def test_aggregate_only_output(self):
        rows = [{"name": "Gauss/Jg/dense/8/batch_2_median",
                 "run_name": "Gauss/Jg/dense/8/batch_2",
                 "aggregate_name": "median", "seconds_per_det": 0.001}]
        self.assertEqual(collect(rows, "dense"), {("Gauss", 8, 2, "Jg"): 0.001})

    def test_failed_or_unmatched_batches_do_not_contribute_to_speedup(self):
        rows = [
            {"name": "LU/Bf/dense/16/batch_1", "seconds_per_det": 6},
            {"name": "LU/Jg/dense/16/batch_1", "seconds_per_det": 2},
            {"name": "LU/Bf/dense/16/batch_2", "seconds_per_det": 10},
            {"name": "LU/Jg/dense/16/batch_2", "error_occurred": True},
            {"name": "LU/Jg/dense/16/batch_3", "seconds_per_det": 1},
            {"name": "LU/Bf/other/16/batch_3", "seconds_per_det": 5},
        ]
        _, ratios = summarize(collect(rows, "dense"))
        self.assertEqual(ratios, {("LU", 16): 3})
