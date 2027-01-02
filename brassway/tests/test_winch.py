"""Transmission of the goods lift: torque, ratios, brake, and a free place for the winch."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.render.winch import X, Z
from brassway.scenery import build
from brassway.sim import saving
from brassway.sim.aim import WINCH_BOX
from brassway.sim.lift import DRIFT, LEVELS, Lift
from brassway.sim.level import BOXES
from brassway.sim.simulation import Simulation


def run(lift, seconds):
    for _ in range(round(seconds * 60)):
        lift.step(1 / 60)


class WinchTest(unittest.TestCase):
    def test_loaded_platform_needs_enough_reduction(self):
        lift = Lift()
        lift.locked, lift.laden = False, True
        lift.winch.ratio = 24
        self.assertEqual("overload", lift.drive(1))
        lift.winch.falls = 2                    # a second valid set up
        self.assertEqual("", lift.drive(1))
        run(lift, 1.)
        self.assertAlmostEqual(0.5, lift.height, places=2)

    def test_parts_and_governor(self):
        lift = Lift()
        lift.locked = False
        lift.winch.fitted = []
        self.assertEqual("no_winch", lift.drive(1))
        while lift.winch.fit():
            pass
        lift.winch.ratio = 8
        self.assertEqual("overspeed", lift.drive(1))

    def test_brake_holds_between_landings(self):
        lift = Lift()
        lift.locked = False
        lift.drive(1)
        run(lift, 2.)
        lift.drive(1)                           # the lever stops it
        held = lift.height
        run(lift, 1.)
        self.assertEqual(held, lift.height)
        lift.winch.remove()                     # the brake
        run(lift, 1.)
        self.assertAlmostEqual(held - DRIFT, lift.height, places=2)
        run(lift, 20.)
        self.assertEqual(LEVELS["low"], lift.height)

    def test_saved_with_the_game(self):
        simulation = Simulation()
        winch = simulation.rail.lift.winch
        winch.fitted, winch.ratio, winch.falls = ["coupling"], 48, 2
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual(winch.state(), other.rail.lift.winch.state())
        old = simulation.state()
        del old["rail"]["lift"]["winch"]
        self.assertEqual("loaded", saving.resume(other, old))
        self.assertTrue(other.rail.lift.winch.braked)

    def test_place_is_free(self):
        low, high = WINCH_BOX
        self.assertEqual((X, Z), ((low[0] + high[0]) / 2, (low[2] + high[2]) / 2))
        for box in BOXES:
            if box.solid and box.high[1] > 0.02:
                self.assertFalse(all(box.low[i] < high[i] and box.high[i] > low[i] for i in range(3)), box)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                x, y, z = vertices[i:i + 3]
                self.assertFalse(low[0] < x < high[0] and 0.02 < y < 2.5 and low[2] < z < high[2], (x, y, z))


if __name__ == "__main__":
    unittest.main()
