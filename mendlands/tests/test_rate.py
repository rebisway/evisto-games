import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages"))
from mendlands.rate import FrameRate


class FrameRateTest(unittest.TestCase):
    def test_steady_rates(self):
        for fps in (5, 30, 60, 144):
            with self.subTest(fps=fps):
                rate = FrameRate()
                for i in range(2 * fps + 1):
                    rate.frame(100 + i / fps)
                self.assertAlmostEqual(rate.fps, fps, 3)
                self.assertAlmostEqual(rate.worst, 1000 / fps, 3)

    def test_one_slow_frame_shows_then_goes(self):
        rate, now, seen = FrameRate(), 0, []
        for i in range(200):
            now += .1 if i == 10 else .01
            rate.frame(now)
            seen.append(rate.worst)
        self.assertAlmostEqual(max(seen), 100, 3)
        self.assertAlmostEqual(seen[-1], 10, 3)


if __name__ == "__main__":
    unittest.main()
