"""The skip: a dump then a return, parts which move without jumping, and a free place for it all."""
import math
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.physics.tipper import moving
from brassway.scenery import build
from brassway.sim.level import BOXES
from brassway.sim.simulation import Simulation
from brassway.sim import saving
from brassway.sim.tipper import DUMP_TIME, RELOAD_TIME, Tipper


class TipperTest(unittest.TestCase):
    def test_dump_and_back_without_jumps(self):
        tipper = Tipper()
        for seconds, after in ((DUMP_TIME, False), (RELOAD_TIME, True)):
            self.assertTrue(tipper.start())
            self.assertFalse(tipper.start())
            before = moving(tipper)
            while tipper.busy:
                tipper.step(1 / 60)
                now = moving(tipper)
                for name in now:
                    self.assertLess(math.dist(now[name][1], before[name][1]), 0.05, name)
                before = now
            self.assertEqual(after, tipper.loaded)

    def test_saved(self):
        simulation = Simulation()
        simulation.rail.freight.tipper.loaded = False
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertFalse(other.rail.freight.tipper.loaded)

    def test_place_is_free(self):
        x0, x1, z0, z1 = 3.75, 4.85, 10.1, 13.2
        for box in BOXES:
            if box.solid and box.high[1] > 0.02:
                self.assertFalse(box.low[0] < x1 and box.high[0] > x0 and box.low[2] < z1 and box.high[2] > z0
                                 and box.low[1] < 2.4, box)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                x, y, z = vertices[i:i + 3]
                self.assertFalse(x0 < x < x1 and 0.02 < y < 2.4 and z0 < z < z1, (x, y, z))


if __name__ == "__main__":
    unittest.main()
