"""Fixed step: frames of any length give whole steps."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from brassway.sim.clock import MOST, STEP, FixedClock


class ClockTest(unittest.TestCase):
    def test_one_frame_one_step(self):
        clock = FixedClock()
        self.assertEqual([1] * 600, [clock.advance(STEP) for _ in range(600)])

    def test_rate_independent(self):
        for rate in (30, 60, 144):
            clock = FixedClock()
            self.assertEqual(600, sum(clock.advance(1 / rate) for _ in range(10 * rate)), rate)

    def test_long_frame_capped(self):
        clock = FixedClock()
        self.assertEqual(MOST, clock.advance(3.))
        self.assertEqual(0, clock.advance(0.))      # the excess is forgotten

    def test_negative_ignored(self):
        self.assertEqual(0, FixedClock().advance(-1.))


if __name__ == "__main__":
    unittest.main()
