"""The ruins stand on the ground, and the waste around them can be fetched."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import Camera
from mendlands.land import here
from mendlands.model import World
from mendlands.record import pack, unpack
from mendlands.ruins import SOLID
from mendlands.ruin_view import CASTERS, MAKERS
from mendlands.texts import TEXTS


class RuinsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()

    def test_every_kind_is_complete(self):
        for ruin in here.RUINS:
            self.assertIn(ruin.kind, MAKERS)
            self.assertIn(ruin.kind, CASTERS)
            for texts in TEXTS.values():
                self.assertIn(ruin.kind, texts)

    def test_flat_ground(self):
        for ruin in here.RUINS:
            heights = [self.world.terrain.height(*ruin.place(x, z)) for x, z, _ in SOLID[ruin.kind]]
            self.assertLess(max(heights) - min(heights), 1, ruin)

    def test_waste(self):
        """Most of it at the bottom of the pits, all of it within reach."""
        town, terrain = self.world.settlement, self.world.terrain
        self.assertTrue(all(town.paths.far((item.x, item.z)) < math.inf for item in town.items))
        deep = sum(item.kg for item in town.items if terrain.height(item.x, item.z) < 13)
        self.assertGreater(deep, .6 * town.left)

    def test_waste_under_a_ruin(self):
        """A game saved before a ruin was there."""
        camera = Camera(66, 98)
        camera.update(self.world.terrain, 1)
        saved = pack(self.world, camera)
        saved["items"][0][2:4] = here.RUINS[0].x, here.RUINS[0].z
        town = unpack(saved, camera).settlement
        self.assertLess(town.paths.far((town.items[0].x, town.items[0].z)), math.inf)

    def test_far_trip(self):
        """Somebody sent to the bottom of the pit brings the waste back before the night."""
        world = World()
        town = world.settlement
        for item in town.items:
            town.mark(item, item.loose and item.x < 250 and world.terrain.height(item.x, item.z) < 5)
        for _ in range(16 * 30):
            world.clock.tick += 1
            town.step(world.clock.minutes)
        self.assertGreater(town.depot.total, 54 + 30)
        self.assertEqual({"rest"}, {agent.state for agent in town.agents})


if __name__ == "__main__":
    unittest.main()
