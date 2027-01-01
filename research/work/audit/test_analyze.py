import unittest

from analyze import band, case_stats, checked_pairs


class AuditTest(unittest.TestCase):
    def setUp(self):
        base = dict(repetitions=7, threads=1)
        self.rows = [dict(base, run_type="iteration", repetition_index=i, iterations=10,
                          batch_size=2, seconds_per_det=i + 1,
                          time_unit="ms" if i else "s", cpu_time=2000 * (i + 1) if i else 2)
                     for i in range(7)]
        sd = (28 / 6) ** 0.5
        self.rows.extend(dict(base, run_type="aggregate", aggregate_name=k, seconds_per_det=v)
                         for k, v in dict(mean=4, median=4, stddev=sd, cv=sd/4).items())

    def test_mixed_units_and_aggregate_exclusion(self):
        result = case_stats(self.rows, 2)
        self.assertEqual(result["samples"], 7)
        self.assertEqual(result["median_s"], 4)
        self.assertAlmostEqual(result["sd_s"], (28 / 6) ** 0.5)

    def test_missing_layout(self):
        with self.assertRaises(ValueError):
            checked_pairs({"LU/Bf/x": self.rows}, {"LU/Bf/x": 2})

    def test_incomplete_or_duplicate(self):
        for rows in (self.rows[:1], self.rows + self.rows[:1], self.rows[:-1]):
            with self.subTest(count=len(rows)), self.assertRaises(ValueError):
                case_stats(rows, 2)

    def test_thresholds(self):
        self.assertEqual([band(v) for v in (1, 2, 5, 10, 10.1)],
                         ["low", "moderate", "inspect", "inspect", "repeat"])


if __name__ == "__main__":
    unittest.main()
