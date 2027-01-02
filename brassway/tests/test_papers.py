"""Every paper can be read from where it is meant to be: nothing hides it and the walker fits there."""
from pathlib import Path
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.game import probing
from brassway.sim.aim import aimed
from brassway.sim.documents import PAPERS
from brassway.sim.drawings import DRAWINGS
from brassway.sim.simulation import Simulation


class PapersTest(unittest.TestCase):
    def test_each_paper_is_read_from_its_stand(self):
        simulation = Simulation()
        for name, paper in PAPERS.items():
            x, y, z, yaw, pitch = probing.find(simulation, "paper_" + name)
            player = simulation.player
            player.position, player.yaw, player.pitch = (x, y, z), math.radians(yaw), math.radians(pitch)
            self.assertEqual("paper_" + name, aimed(simulation.eye(), simulation.target(), simulation.rail), name)
            self.assertTrue(probing._clear(simulation.rail, x, paper.stand[1], z), name)

    def test_every_drawing_stays_on_its_sheet(self):
        self.assertEqual(set(PAPERS), set(DRAWINGS))
        for name, strokes in DRAWINGS.items():
            for points, _ in strokes:
                for x, y in points:
                    self.assertTrue(abs(x) <= 17.6 and abs(y) <= 12.6, (name, x, y))

if __name__ == "__main__":
    unittest.main()
