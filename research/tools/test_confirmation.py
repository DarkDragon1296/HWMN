import json
import tempfile
import unittest
from pathlib import Path

from research.tools.confirm import read_run
from research.tools.confirmation_analysis import compare, describe, neighborhood


class ConfirmationTest(unittest.TestCase):
    def test_interleaving_and_invalid_samples(self):
        names = {"LU/Bf/dense/2/batch_1": 2, "LU/Jg/dense/2/batch_1": 2}
        rows = [dict(run_name=name, run_type="iteration", repetition_index=i,
                     repetitions=15, iterations=10, threads=1, batch_size=2,
                     cpu_time=2*(i+1), time_unit="ms", seconds_per_det=(i+1)/1000)
                for i in reversed(range(15)) for name in names]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            path.write_text(json.dumps({"benchmarks": rows}))
            for samples in read_run(path, names).values():
                self.assertEqual(samples, [i/1000 for i in range(1, 16)])
            for invalid in (rows[:-1], rows + rows[:1], rows + [{"run_name": "unexpected"}]):
                path.write_text(json.dumps({"benchmarks": invalid}))
                with self.assertRaises(ValueError):
                    read_run(path, names)

    def test_stability(self):
        stable = describe([1]*15)
        changed = describe([1]*10 + [2]*5)
        self.assertEqual(changed["late_vs_early_pct"], 100)
        self.assertEqual(changed["first_vs_rest_pct"], 0)
        self.assertEqual(compare(stable, changed), (1, True))
        self.assertEqual(compare(stable, describe([2]*15)), (.5, False))

    def test_local_change(self):
        times = {n: n**3 for n in (63, 64, 65)}
        self.assertEqual(neighborhood(times, 64), 0)
        times[64] *= 1.2
        self.assertAlmostEqual(neighborhood(times, 64), 20)
