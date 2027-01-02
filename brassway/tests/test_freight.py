"""Freight: chock and straps against the lift, the nacelle to the hangar, the buffer, saving, free places."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.scenery import build
from brassway.sim import saving
from brassway.sim.freight import BUFFER, STAND, Freight
from brassway.sim.simulation import Simulation


class FreightTest(unittest.TestCase):
    def test_lift_asks_for_chock_and_straps(self):
        freight = Freight()
        self.assertEqual("", freight.why_lift(True))            # an old game asks nothing
        freight.required = True
        self.assertEqual("chock_open", freight.why_lift(True))
        freight.chocked, freight.nacelle = True, "wagon"
        self.assertEqual("unstrapped", freight.why_lift(True))
        freight.strap()
        self.assertEqual("", freight.why_lift(True))
        self.assertEqual("", freight.why_lift(False))

    def test_nacelle_from_stand_to_hangar(self):
        freight = Freight()
        self.assertEqual("wagon_away", freight.handle_nacelle((0, 0, 20), 0., "low"))
        self.assertEqual("", freight.handle_nacelle((0, 0, 4.8), 0., "low"))
        self.assertEqual("not_loaded", freight.strap())        # still swinging
        freight.step(3.)
        freight.strap()
        self.assertEqual("strapped", freight.handle_nacelle((0, 4, 34), 0., "high"))
        freight.strap()
        self.assertEqual("", freight.handle_nacelle((0, 4, 34), 0., "high"))
        self.assertEqual("hangar", freight.nacelle)

    def test_chock_holds_the_wagon(self):
        rail = Simulation().rail
        rail.braked, rail.freight.chocked = False, True
        before = rail.pose()[0]
        for _ in range(60):
            rail.step(1 / 60, 1)
        self.assertEqual((before, "chocked"), (rail.pose()[0], rail.notice))

    def test_buffer_and_saving(self):
        simulation = Simulation()
        freight = simulation.rail.freight
        x0, x1, z0, z1 = BUFFER
        freight.tied, freight.crate = False, ((x0 + x1) / 2, 0.25, (z0 + z1) / 2)
        self.assertTrue(freight.received)
        freight.required, freight.nacelle = True, "wagon"
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, simulation.state()))
        self.assertEqual(freight.state(), other.rail.freight.state())
        old = simulation.state()
        del old["rail"]["freight"]
        self.assertEqual("loaded", saving.resume(other, old))
        self.assertFalse(other.rail.freight.required)

    def test_places_are_free(self):
        areas = ((STAND[0] - 0.35, STAND[0] + 0.35, STAND[1] - 0.4, STAND[1] + 0.4), BUFFER)
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 8):
                x, y, z = vertices[i:i + 3]
                for x0, x1, z0, z1 in areas:
                    self.assertFalse(x0 < x < x1 and 0.02 < y < 1.2 and z0 < z < z1, (x, y, z))


if __name__ == "__main__":
    unittest.main()
