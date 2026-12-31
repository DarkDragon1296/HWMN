"""Run from the repository root with python3 -m unittest discover -s tests."""

import unittest

from scripts.plot import collect, dimension_axis, select_family, spread, summarize


class PlotTest(unittest.TestCase):
    def test_numeric_axes_keep_dimensions(self):
        sizes = [63, 64, 65, 256]
        for scale in ("linear", "log"):
            self.assertEqual(dimension_axis(sizes, scale), (sizes, []))

    def test_categorical_spacing(self):
        self.assertEqual(dimension_axis([63, 64, 65, 256], "categorical"),
                         ([0, 1, 2, 3], []))

    def test_grouped_spacing_with_missing_center(self):
        sizes = [63, 64, 65, 127, 129, 255, 256, 257]
        self.assertEqual(dimension_axis(sizes, "grouped"),
                         ([0, 1, 2, 4, 5, 7, 8, 9], [3, 5]))

    def test_selects_single_family_and_requires_choice_for_mixed_results(self):
        rows = [{"name": "LU/Bf/no_swap/8/batch_1", "seconds_per_det": 2}]
        self.assertEqual(select_family(rows, None), "no_swap")
        rows.append({"name": "LU/Bf/max_swap/8/batch_2", "seconds_per_det": 3})
        with self.assertRaises(ValueError):
            select_family(rows, None)
        family = select_family(rows, "max_swap")
        timings, _, _ = summarize(collect(rows, family))
        self.assertEqual(timings, {("LU", "Bf", 8): 3})

    def test_repetitions_do_not_count_aggregate_rows_twice(self):
        name = "LU/Bf/dense/16/batch_1"
        rows = [{"name": name, "seconds_per_det": t} for t in (1, 2, 9)]
        rows.append({"run_name": name, "aggregate_name": "mean", "seconds_per_det": 4})
        timings, _, bars = summarize(collect(rows, "dense"))
        self.assertEqual(timings, {("LU", "Bf", 16): 2})
        self.assertAlmostEqual(bars["LU", "Bf", 16][0], 19 ** 0.5)

    def test_aggregate_only_output(self):
        rows = [{"name": "Gauss/Jg/dense/8/batch_2_median",
                 "run_name": "Gauss/Jg/dense/8/batch_2",
                 "aggregate_name": "median", "seconds_per_det": 0.001}]
        rows.append({"run_name": "Gauss/Jg/dense/8/batch_2",
                     "aggregate_name": "stddev", "seconds_per_det": 0.0001})
        timings, _, bars = summarize(collect(rows, "dense"))
        self.assertEqual(timings, {("Gauss", "Jg", 8): 0.001})
        self.assertEqual(bars["Gauss", "Jg", 8], (0.0001, 0.0001))

    def test_spread_modes(self):
        self.assertEqual(spread([1, 2, 3], "stddev"), (1, 1))
        self.assertEqual(spread([1, 2, 6], "iqr"), (0.5, 2))
        self.assertEqual(spread([1, 2, 6], "minmax"), (1, 4))
        self.assertIsNone(spread([1, 2, 6], "none"))
        self.assertIsNone(spread([1], "stddev"))

    def test_filters_before_summarizing(self):
        rows = [{"name": f"{algo}/{layout}/dense/8/batch_1", "seconds_per_det": 1}
                for algo in ("LU", "Gauss") for layout in ("Bf", "Jg")]
        timings, ratios, bars = summarize(collect(rows, "dense", ["LU"], ["Jg"]))
        self.assertEqual(timings, {("LU", "Jg", 8): 1})
        self.assertEqual(ratios, {})
        self.assertEqual(bars, {})

    def test_failed_or_unmatched_batches_do_not_contribute_to_speedup(self):
        rows = [
            {"name": "LU/Bf/dense/16/batch_1", "seconds_per_det": 6},
            {"name": "LU/Jg/dense/16/batch_1", "seconds_per_det": 2},
            {"name": "LU/Bf/dense/16/batch_2", "seconds_per_det": 10},
            {"name": "LU/Jg/dense/16/batch_2", "error_occurred": True},
            {"name": "LU/Jg/dense/16/batch_3", "seconds_per_det": 1},
            {"name": "LU/Bf/other/16/batch_3", "seconds_per_det": 5},
        ]
        _, ratios, _ = summarize(collect(rows, "dense"))
        self.assertEqual(ratios, {("LU", 16): 3})
