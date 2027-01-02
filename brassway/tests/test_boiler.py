"""Steam: pressure, the winch which waits for it, saving, and a free place for the engine."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.render.engine import BOILER_AT, CYLINDER_Z
from brassway.scenery import build
from brassway.sim import saving
from brassway.sim.aim import BOILER_BOX
from brassway.sim.boiler import SAFETY, WORKING
from brassway.sim.lift import Lift
from brassway.sim.level import BOXES
from brassway.sim.simulation import Simulation


def run(lift, seconds):
    for _ in range(round(seconds * 60)):
        lift.step(1 / 60)


class BoilerTest(unittest.TestCase):
    def test_the_lift_waits_for_steam(self):
        lift = Lift()
        boiler = lift.winch.boiler
        boiler.required, lift.locked = True, False
        self.assertEqual("no_steam", lift.drive(1))
        boiler.shovel()
        run(lift, 11.)
        self.assertGreaterEqual(boiler.pressure, WORKING)
        self.assertEqual("no_steam", lift.drive(1))             # regulator shut
        boiler.open = True
        self.assertEqual("", lift.drive(1))
        boiler.open = False
        run(lift, 0.1)
        self.assertEqual(0, lift.motion)

    def test_safety_valve_and_firebox(self):
        boiler = Lift().winch.boiler
        self.assertEqual([True, True, True, False], [boiler.shovel() for _ in range(4)])
        for _ in range(3000):
            boiler.step(1 / 60)
        self.assertEqual(SAFETY, boiler.pressure)
        self.assertTrue(boiler.blowing)

    def test_saved_with_the_game(self):
        simulation = Simulation()
        boiler = simulation.rail.lift.winch.boiler
        boiler.required, boiler.pressure, boiler.coal, boiler.open = True, 5., 2., True
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual(boiler.state(), other.rail.lift.winch.boiler.state())

    def test_place_is_free(self):
        low, high = BOILER_BOX
        areas = ((low[0], high[0], low[2], high[2]), (-5.8, -5.4, CYLINDER_Z - 0.2, BOILER_AT[2] + 0.45))
        for box in BOXES:
            if box.solid and box.high[1] > 0.02:
                for x0, x1, z0, z1 in areas:
                    self.assertFalse(box.low[0] < x1 and box.high[0] > x0 and box.low[2] < z1 and box.high[2] > z0
                                     and box.low[1] < 2.8, box)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                x, y, z = vertices[i:i + 3]
                for x0, x1, z0, z1 in areas:
                    self.assertFalse(x0 < x < x1 and 0.02 < y < 2.8 and z0 < z < z1, (x, y, z))


if __name__ == "__main__":
    unittest.main()
