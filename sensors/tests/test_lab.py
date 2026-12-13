from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import lab

DATA = Path(__file__).resolve().parents[1] / 'data'


class SensorTests(unittest.TestCase):
    def test_causal_warmup(self):
        self.assertEqual(list(lab.smooth([1, 3, 5, 9], 2)), [1, 2, 4, 7])

    def test_identity(self):
        self.assertEqual(list(lab.smooth([1, 2, -4], 1)), [1, 2, -4])

    def test_invalid_window(self):
        for size in (0, -1, 1.3, True):
            with self.assertRaises(ValueError):
                list(lab.smooth([1], size))

    def test_rmse(self):
        self.assertAlmostEqual(lab.rmse([0, 0], [3, 4]), (25/2)**.5)
        for a,b in [([], []), ([1], [])]:
            with self.assertRaises(ValueError):
                lab.rmse(a,b)

    def test_invalid_csv(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'data.csv'
            for row in ['', '0,1', '0,nan,1', '0,1,2\n0,3,4', '1,1,1\n0,1,1']:
                p.write_text('time_s,reference_m,measured_m\n' + row)
                with self.assertRaises(ValueError):
                    lab.read_samples(p)
            p.write_text('bad\n0,1,2')
            with self.assertRaises(ValueError):
                lab.read_samples(p)

    def test_signal_baseline(self):
        ts, ref, raw = lab.read_samples(DATA/'step.csv')
        filtered = list(lab.smooth(raw, 5))
        self.assertEqual(len(ts), 201)
        # The lag at the abrupt step can outweigh the gain on either plateau.
        self.assertLess(lab.rmse(ref[:100], filtered[:100]), lab.rmse(ref[:100], raw[:100]))
        self.assertAlmostEqual(lab.rmse(ref, filtered), .0771279063)
        self.assertAlmostEqual(lab.step_delay(ts, ref, filtered), .1)

    def test_independent_window_reference(self):
        from statistics import mean
        for name in ("step", "wave"):
            _, _, raw = lab.read_samples(DATA / (name + ".csv"))
            for width in (1, 3, 5, 11, 300):
                for i, value in enumerate(lab.smooth(raw, width)):
                    self.assertAlmostEqual(value, mean(raw[max(0, i+1-width):i+1]), places=12)

    def test_wave_is_not_a_step(self):
        self.assertIsNone(lab.step_delay(*lab.read_samples(DATA/'wave.csv')))

    def test_no_crossing(self):
        self.assertIsNone(lab.step_delay([0,1], [1,2], [1,1]))


if __name__ == '__main__':
    unittest.main()
