"""The living corner: it is the same in every game, it lets people through, and every model can be drawn."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from reclaim.camp import HOME
from reclaim.model import World
from reclaim.models_nature import STONE
from reclaim.nature_view import COVERS, TILE, TREES, clumps, surface
from reclaim.plants import KINDS, ROCKS, trunks
from reclaim.refuge import FLOODED, LEVEL, POND, WIDE, depth
from reclaim.walker import Walker


class NatureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.town = World().settlement
        cls.terrain = cls.town.terrain

    def test_same_in_every_game(self):
        self.assertEqual(self.town.plants, World().settlement.plants)
        self.assertGreater(len(self.town.plants), 150)

    def test_where_plants_stand(self):
        for plant in self.town.plants[ROCKS:]:
            self.assertLess(depth(self.terrain, plant.x, plant.z), 0)
            self.assertGreater(self.terrain.alive(plant.x, plant.z), .3)

    def test_pond(self):
        """Deep in its middle, closed by its banks."""
        self.assertGreater(depth(self.terrain, *POND), 1.5)
        for k in range(48):
            a = k * math.tau / 48
            line = [depth(self.terrain, POND[0] + r * math.cos(a), POND[1] + r * math.sin(a)) for r in range(30)]
            self.assertLess(min(line), -.3)

    def test_nobody_walks_in_deep_water(self):
        self.assertEqual(self.town.paths.far(POND), math.inf)
        walker = Walker(POND[0] - 2.2 * WIDE, POND[1])
        for _ in range(400):
            walker.move(self.terrain, trunks(self.town.plants), 0, 1, math.pi / 2, .15)
            self.assertLess(depth(self.terrain, walker.x, walker.z), 1.5 * FLOODED + .1)
        self.assertLess(self.town.paths.far((POND[0] - 2.2 * WIDE, POND[1])), math.inf)

    def test_shade(self):
        """Dark behind a tree, full sun at the camp."""
        self.assertEqual(1, self.town.canopy.light(HOME[0], 36, HOME[1]))
        lights = [self.town.canopy.light(x, LEVEL + 1, z) for x in range(120, 230, 4) for z in range(20, 90, 4)]
        self.assertLess(min(lights), .3)
        self.assertGreater(sum(light > .95 for light in lights), len(lights) / 4)

    def test_models(self):
        self.assertEqual(set(TREES), set(KINDS))
        makers = [(name, fine, make(0, fine)) for name, make in TREES.items() for fine in range(1, 4)]
        makers += [(name, fine, make(fine)) for name, make in COVERS.items() for fine in (0, 1)]
        for name, fine, making in makers:
            with self.subTest(name=name, fine=fine):
                vertices, indices = [made for made in making if made][-1]
                self.assertEqual(max(indices) + 1, len(vertices) // 8)
                for n in range(0, len(vertices), 8):
                    *_, nx, ny, nz, matter, light = vertices[n:n + 8]
                    self.assertAlmostEqual(1, math.hypot(nx, ny, nz), delta=.01)
                    self.assertTrue(0 <= matter < STONE + 1 and 0 <= light <= 1)

    def test_covers_and_water(self):
        i, j = int(POND[0] // TILE), int(POND[1] // TILE)
        for name, light in clumps(self.terrain, self.town.canopy, i - 4, j + 2):
            self.assertIn(name, COVERS)
            self.assertIn(light, range(4))
        vertices, indices = surface(self.terrain, self.town.canopy)
        self.assertLess(max(indices), len(vertices) // 8)


if __name__ == "__main__":
    unittest.main()
