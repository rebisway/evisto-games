"""The high grass: who eats it, how it grows again, what happens when there is too little, and how it is drawn."""
from pathlib import Path
import json
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.game import Game
from mendlands.grass import BITE, DUSK, REGROWS, SHORT, TILE, YIELD
from mendlands.nature import flourish
from mendlands.nature_view import clumps
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, growing

DAY = 720


class GrassTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.grass, self.nature = self.town.grass, self.town.nature
        flourish(self.town)

    def time(self, days, start=0):
        for tick in range(int(days * DAY)):
            self.grass.step(2 * (start + tick + 1))

    def test_desert(self):
        grass = Game().world.settlement.grass
        self.assertEqual((1., 1.), (grass.share, grass.enough))
        grass.hungry = 9.
        grass.step(2)
        self.assertEqual({}, grass.low)

    def test_grows_again(self):
        plot = self.grass.meadow()[5][0]
        self.grass.shorten(plot)
        self.assertFalse(self.grass.high(plot))
        self.time(REGROWS - 1.1)
        self.assertFalse(self.grass.high(plot))
        self.time(.2)
        self.assertTrue(self.grass.high(plot))
        self.time(1)
        self.assertEqual({}, self.grass.low)

    def test_grazed(self):
        """As much as they need, in a few squares at a time."""
        self.town.animals.count["rabbits"] = 12.        # 6 kg in a day
        self.time(1)
        eaten = sum(self.grass.low.values()) / REGROWS * YIELD
        self.assertGreater(eaten, 1.)                   # some has grown again
        self.assertLess(eaten, 6.1)
        self.assertLess(self.grass.hungry, BITE)
        self.assertEqual(1, self.grass.enough)

    def test_too_short(self):
        """Fewer animals can live there, and the deer eat wild seedlings, not what was planted."""
        animals = self.town.animals
        animals.count.update(rabbits=9., deer=4.)
        before = animals.room("rabbits"), animals.room("deer")
        plots = [plot for plot, _ in self.grass.meadow()]
        for plot in plots[len(plots) // 5:]:
            self.grass.shorten(plot)
        self.assertLess(self.grass.share, SHORT)
        after = animals.room("rabbits"), animals.room("deer")
        self.assertTrue(after[0] < before[0] and after[1] <= before[1])
        rng = __import__("random").Random(1)
        wild = [self.nature.plant("oak", 100. + 3 * n, 20., rng) for n in range(5)]
        planted = [self.nature.plant("oak", 100. + 3 * n, 26., rng, wet=0.) for n in range(5)]
        self.time(1 / DAY, DUSK // 2 - 1)
        left = {id(plant) for plant in self.nature.plants}
        self.assertEqual((3, 5), (sum(id(plant) in left for plant in wild), sum(id(plant) in left for plant in planted)))
        self.assertEqual(("grass_short", 0), self.grass.news)
        for tr in map(translator, TEXTS):
            self.assertTrue(tr(*self.grass.news) and describe(tr, self.town, ("animal", "deer")))
            plot = plots[-1]
            growing(tr, self.town, (plot[0] + .5) * TILE, (plot[1] + .5) * TILE)

    def test_drawn(self):
        """The same clumps, lower, without a step at the edge of a square; the squares around are made again."""
        plot = max(self.grass.meadow(), key=lambda found: len(found[1]))[0]
        terrain, before = self.world.terrain, dict(self.nature.tiles)

        def height():
            sizes = [size for (cover, _), places in clumps(terrain, terrain.canopy, *plot, self.grass.cut).items() if cover == "grass" for size in places[3::8]]
            return sum(sizes) / len(sizes)
        high = height()
        self.grass.shorten(plot)
        self.assertLess(height(), .75 * high)
        self.assertGreater(sum(before[tile] != self.nature.tiles[tile] for tile in before), 3)
        x, z = (plot[0] + 1) * TILE, (plot[1] + .5) * TILE
        self.assertAlmostEqual(self.grass.cut(x - .001, z), self.grass.cut(x + .001, z), places=2)
        self.assertAlmostEqual(1, self.grass.cut(x - TILE / 2, z))

    def test_balance(self):
        """What comes by itself leaves enough grass for all, and for a pen."""
        shares = []
        for day in range(40):
            self.town.animals.step(7 * 60)
            self.time(1, day * DAY)
            shares.append(self.grass.share)
        self.assertGreater(min(shares), SHORT)
        self.assertIn("foxes", self.town.animals.present)

    def test_saved(self):
        self.town.animals.count.update(rabbits=12., deer=4.)
        self.time(1.3)
        state = json.dumps(pack(self.world, self.camera))
        other = unpack(json.loads(state), self.camera)
        self.assertEqual(state, json.dumps(pack(other, self.camera)))


if __name__ == "__main__":
    unittest.main()
