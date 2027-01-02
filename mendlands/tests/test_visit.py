"""On foot: nobody goes through things nor up a wall, and nobody gets stuck."""
from pathlib import Path
from random import Random
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import Camera
from mendlands.camp import solids
from mendlands.land import here
from mendlands.model import World
from mendlands.visit import ABOVE, CLOSE, Visit
from mendlands.walker import Walker


class Keys:
    """What the visit asks of `ui`."""
    def __init__(self, *held):
        self.held = held

    def key_down(self, name):
        return name in self.held

    def wheel(self):
        return 0


class VisitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()
        cls.town, cls.terrain = cls.world.settlement, cls.world.terrain

    def visit(self, x, z, chosen=None):
        visit, camera = Visit(), Camera(x, z)
        visit.next_view(self.town, camera, chosen)
        return visit, camera

    def test_walks_at_random(self):
        """Wherever the visitor goes, there is a way back, and nothing solid is entered."""
        rng, circles = Random(4), solids()
        for start in (here.HOME, (190., 380.), (425., 205.), (395., 320.)):
            walker, yaw = Walker(*start), 0.
            walker.settle(self.town.paths)
            for n in range(1500):
                if n % 40 == 0:
                    yaw = rng.uniform(0, math.tau)
                walker.move(self.terrain, circles, 0, 1, yaw, .5)
                self.assertTrue(all(math.hypot(walker.x - x, walker.z - z) > radius - .05 for x, z, radius in circles))
                self.assertIsNotNone(self.terrain.cell(walker.x, walker.z))
            self.assertGreater(walker.along, 100)

    def test_slides_along_a_building(self):
        x, z, radius = solids()[0]
        walker = Walker(x - 6, z + .5)
        for _ in range(100):
            walker.move(self.terrain, solids(), 0, 1, math.pi / 2, .15)
        self.assertGreater(walker.x, x + radius)

    def test_starts_where_one_can_stand(self):
        for x, z in ((262., 262.), (0., 0.), (512., 512.), (202., 207.), (194., 316.)):
            visit, _ = self.visit(x, z)
            self.assertLess(self.town.paths.far((visit.walker.x, visit.walker.z)), math.inf)

    def test_eyes_then_behind_then_above(self):
        visit, camera = self.visit(*here.HOME)
        ground = self.terrain.height(visit.walker.x, visit.walker.z)
        visit.update(Keys("w"), self.town, 1, 0, .1)
        self.assertAlmostEqual(1.62, visit.camera.eye[1] - ground, delta=.15)
        self.assertGreater(visit.walker.along, .2)
        visit.next_view(self.town, camera, None)
        visit.update(Keys(), self.town, 1, 0, .1)
        away = math.dist(visit.camera.eye[::2], (visit.walker.x, visit.walker.z))
        self.assertGreater(away, CLOSE * .7)
        visit.next_view(self.town, camera, None)
        self.assertIsNone(visit.view)
        self.assertEqual((visit.walker.x, visit.walker.z), (camera.x, camera.z))

    def test_life_of_an_inhabitant(self):
        """The view follows somebody at work; to walk is to be the visitor again, at the same place."""
        world = World()
        town = world.settlement
        town.brush((90, 110), (90, 110), 60)
        visit = Visit()
        visit.next_view(town, Camera(*here.HOME), ("agent", 1))
        visit.next_view(town, Camera(*here.HOME), None)
        for _ in range(200):
            world.clock.tick += 1
            town.step(world.clock.minutes)
            visit.update(Keys(), town, 1, 0, .05)
            agent, eye = town.agents[1], visit.camera.eye
            self.assertLess(math.dist((agent.x, agent.z), eye[::2]), 6)
            self.assertGreaterEqual(eye[1], world.terrain.ground(eye[0], eye[2]) + ABOVE - 1e-6)
        visit.update(Keys("w"), town, 1, 0, .05)
        self.assertIsNone(visit.followed)
        self.assertLess(math.dist((visit.walker.x, visit.walker.z), (agent.x, agent.z)), 5)


if __name__ == "__main__":
    unittest.main()
