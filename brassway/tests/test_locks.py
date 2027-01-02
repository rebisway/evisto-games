"""The drum locks: the lever and the block of the freight line give way to their codes only."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.sim.locks import CODES, DRUMS, STOP, Locks
from brassway.sim.rail import Rail


def solve(locks, name):
    for drum, code in enumerate(CODES[name]):
        while locks.value(name, drum) != code:
            locks.turn(name, drum)


class LocksTest(unittest.TestCase):
    def setUp(self):
        self.rail = Rail()
        self.rail.locks.required, self.rail.braked = True, False

    def push(self):
        for _ in range(1800):
            self.rail.step(1 / 60, 1)
        return max(self.rail.track.pose(a)[0][2] for a in (self.rail.front, self.rail.rear))

    def test_the_lever_waits_for_the_sizes_of_the_gauge(self):
        self.assertFalse(self.rail.throw())
        solve(self.rail.locks, "lever")
        self.assertFalse(self.rail.locks.turn("lever", 0))          # open for good
        self.assertTrue(self.rail.throw())

    def test_the_block_holds_the_wagon_until_the_road_is_dialled(self):
        self.assertLessEqual(self.push(), STOP)
        solve(self.rail.locks, "stop")
        self.assertGreater(self.push(), STOP)

    def test_each_code_opens_its_lock(self):
        for name in CODES:
            self.assertFalse(self.rail.locks.open(name))
            solve(self.rail.locks, name)
            self.assertTrue(self.rail.locks.open(name))

    def test_the_drums_are_saved(self):
        self.rail.locks.turn("stop", 1)
        again = Locks.restore(self.rail.locks.state())
        self.assertEqual((True, self.rail.locks.places), (again.required, again.places))
        self.assertEqual(len(DRUMS["stop"]), len(again.places["stop"]))


if __name__ == "__main__":
    unittest.main()
