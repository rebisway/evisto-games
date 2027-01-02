"""Mission 01.01: settings, the pushed gauge, its notes, and a free way to the lift."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.scenery import build
from brassway.sim import saving
from brassway.sim.build.assembly import Assembly
from brassway.sim.level import BOXES
from brassway.sim.mission import gauge
from brassway.sim.simulation import Simulation


def assembled():
    """The whole gauge, set right, in the middle of the site."""
    parts = [[1, "chassis", [2.5, 0, 6, 1], None, None]]
    parts += [[2, "axle", [0, 0, 0, 1], 1, 0], [3, "axle", [0, 0, 0, 1], 1, 1]]
    parts += [[4, "beam", [0, 0, 0, 1], 1, 2, 80], [5, "beam", [0, 0, 0, 1], 1, 3, 80]]
    parts += [[6, "rod", [0, 0, 0, 1], 4, 0, 220], [7, "rod", [0, 0, 0, 1], 5, 1, 220]]
    assembly = Assembly.restore(parts)
    assembly.move(1, (2.5, 0., 6., 0))
    return assembly


class GaugeTest(unittest.TestCase):
    def test_settings(self):
        assembly = assembled()
        self.assertEqual("", gauge.missing(assembly))
        self.assertEqual("", assembly.adjust(4, 1))
        self.assertEqual((85, "width"), (assembly.setting(4), gauge.missing(assembly)))
        self.assertEqual("fixed", assembly.adjust(1, 1))
        for _ in range(20):
            assembly.adjust(6, -1)
        self.assertEqual(140, assembly.setting(6))

    def test_pushed_to_the_lift_then_noted(self):
        assembly, survey = assembled(), gauge.Survey()
        self.assertEqual("behind", survey.push(assembly, (2.5, 0.9, 9.), 0.1))
        survey.visit("stairs")
        self.assertEqual({}, survey.notes)
        for _ in range(400):
            root = assembly.instances[1].pose
            if survey.push(assembly, (root[0], 0.9, root[2] - 1.5), 0.1) == "arrived":
                break
        self.assertEqual(gauge.FOOT, (assembly.instances[1].pose[0], assembly.instances[1].pose[2]))
        self.assertAlmostEqual(gauge.FOOT[1] + 0.66, assembly.instances[7].pose[2])
        self.assertEqual({"width": 80, "height": 220, "passage": 380}, survey.notes)
        survey.visit("stairs")
        self.assertTrue(survey.done)

    def test_saved_with_the_game(self):
        simulation = Simulation()
        simulation.assembly, simulation.survey = assembled(), gauge.Survey({"width": 80})
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual("", gauge.missing(other.assembly))
        self.assertEqual({"width": 80}, other.survey.notes)

    def test_way_is_free(self):
        """Nothing stands in the volume swept by the gauge, rods included."""
        def swept(x, y, z):
            if not 0.02 < y < 2.45:
                return False
            north = abs(x - gauge.FOOT[0]) < 0.7 and gauge.LANE[1] - 0.8 < z < gauge.FOOT[1] + 0.8
            return north

        for box in BOXES:
            if box.solid and box.low[1] < 2.45 and box.high[1] > 0.02:
                self.assertFalse(box.low[0] < 3.2 and box.high[0] > 1.8
                                 and box.low[2] < gauge.FOOT[1] + 0.8 and box.high[2] > gauge.LANE[1], box)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                self.assertFalse(swept(*vertices[i:i + 3]), tuple(vertices[i:i + 3]))


if __name__ == "__main__":
    unittest.main()
