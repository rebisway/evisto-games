"""Building: snapping, refusals, undo, saving, and a site free of scenery."""
import math
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.scenery import build
from brassway.sim import saving
from brassway.sim.build.assembly import SITE, Assembly
from brassway.sim.level import BOXES
from brassway.sim.simulation import Simulation

EYE = (3., 1.6, 3.2)


def toward(point):
    way = tuple(p - e for p, e in zip(point, EYE))
    length = math.sqrt(sum(w * w for w in way))
    return tuple(w / length for w in way)


def put(assembly, part, point):
    ghost = assembly.ghost(part, EYE, toward(point))
    assert assembly.place(ghost), ghost.reason
    return max(assembly.instances)


class BuildTest(unittest.TestCase):
    def test_parts_snap_onto_their_sockets(self):
        assembly = Assembly()
        self.assertEqual("no_socket", assembly.ghost("axle", EYE, toward((3, 0, 5))).reason)
        chassis = put(assembly, "chassis", (3.05, 0, 5.1))
        self.assertEqual((3., 0., 5., 0), assembly.instances[chassis].pose)
        axle = put(assembly, "axle", (3, 0, 4.6))
        self.assertEqual((3., 0., 4.55, 0), assembly.instances[axle].pose)
        beam = put(assembly, "beam", (3, 0.38, 5.7))
        put(assembly, "rod", (3.6, 0.46, 5.66))
        self.assertEqual("supports", assembly.remove(beam))
        self.assertEqual("stock", assembly.ghost("chassis", EYE, toward((3, 0, 5))).reason)

    def test_refusals(self):
        assembly = Assembly()
        self.assertEqual("outside", assembly.ghost("chassis", EYE, toward((0, 0, 5))).reason)
        self.assertEqual("walker", assembly.ghost("chassis", EYE, toward((3, 0, 5)), walker=(3, 0.9, 5)).reason)

    def test_undo_and_remove(self):
        assembly = Assembly()
        chassis = put(assembly, "chassis", (3, 0, 5))
        self.assertEqual(chassis, assembly.aimed(EYE, toward((3, 0.32, 5))))
        self.assertEqual("", assembly.remove(chassis))
        self.assertTrue(assembly.undo())
        self.assertIn(chassis, assembly.instances)
        self.assertTrue(assembly.undo())
        self.assertFalse(assembly.instances)
        self.assertFalse(assembly.undo())

    def test_saved_with_the_game(self):
        simulation = Simulation()
        put(simulation.assembly, "chassis", (3, 0, 5))
        put(simulation.assembly, "axle", (3, 0, 4.6))
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual(simulation.assembly.instances, other.assembly.instances)
        old = simulation.state()
        del old["build"]
        self.assertEqual("loaded", saving.resume(other, old))
        self.assertFalse(other.assembly.instances)

    def test_site_is_clear(self):
        x0, x1, z0, z1 = SITE
        for box in BOXES:
            if box.solid and box.high[1] > 0.01:
                self.assertFalse(box.low[0] < x1 and box.high[0] > x0 and box.low[2] < z1 and box.high[2] > z0, box)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                x, y, z = vertices[i:i + 3]
                self.assertFalse(x0 < x < x1 and z0 < z < z1 and 0.02 < y < 1.5, (x, y, z))


if __name__ == "__main__":
    unittest.main()
