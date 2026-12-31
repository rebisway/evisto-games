"""Trees which are felled, seeds which are collected, and what becomes of the ground."""
from pathlib import Path
import json
import math
from random import Random
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.forest import GIVES_AGAIN, SEEDS, STUMP, Fell, Gather, timber
from mendlands.forest_view import LASTS, ForestView, leaning
from mendlands.game import Game
from mendlands.nature import flourish
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import doing, growing
from mendlands.turns import moved

DAY = 720


class ForestTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.forest, self.nature = self.town.forest, self.town.nature
        self.town.meals.portions = 5000.
        for item in self.town.items:
            item.gone |= item.ruin is None

    def oak(self, x=100., z=100., age=20.):
        """A grown tree by itself."""
        plant = self.nature.plant("oak", x, z, Random(4), age)
        self.nature.settle()
        return plant

    def ticks(self, count, world=None, seen=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)
            if seen is not None:
                seen |= {type(agent.item) for agent in world.settlement.agents}

    def test_felled(self):
        """Somebody comes with the saw; the wood is collected like any other."""
        plant, seen = self.oak(), set()
        kg, wood = timber(plant), self.town.depot.held["scrap_wood"]
        self.forest.mark("fell", (plant.x, plant.z), (plant.x, plant.z), 2.5)
        self.assertEqual(kg, self.forest.total("fell"))
        self.ticks(DAY, seen=seen)
        self.assertIn(Fell, seen)
        self.assertNotIn(plant, self.nature.plants)
        self.assertEqual((1, set(), set()), (self.town.records["felled"], self.forest.marks["fell"], self.forest.busy))
        got = self.town.depot.held["scrap_wood"] - wood + self.town.depot.held.get("organic_waste", 0)
        self.assertEqual(kg, got + sum(item.kg for item in self.town.items if item.loose) + sum(agent.carried for agent in self.town.agents))
        self.assertIsNone(self.town.tools["saw"])

    def test_spared(self):
        """The order is taken back while somebody is at work."""
        plant = self.oak()
        at = plant.x, plant.z
        self.forest.mark("fell", at, at, 2.5)
        while not any(isinstance(agent.item, Fell) and agent.state == "work" for agent in self.town.agents):
            self.ticks(1)
        self.forest.mark("fell", at, at, 2.5, False)
        self.assertEqual(set(), self.forest.busy)
        self.ticks(DAY)
        self.assertIn(plant, self.nature.plants)

    def test_ground(self):
        """The stump holds the ground alive, then the desert comes back, but not under the other trees."""
        first, other = self.oak(), self.oak(118., 100.)
        before = list(self.nature.life)
        alone = Game().world.settlement.nature
        alone.plants.append(other)
        alone.settle()
        self.forest.felled((first.x, first.z), 0.)
        self.assertAlmostEqual(0, max(abs(a - b) for a, b in zip(before, self.nature.life)), places=3)
        for _ in range(int((STUMP - .1) * DAY)):
            self.forest.step()
        self.assertLess(self.nature.life[50 * self.world.terrain.side + 50], .5 * before[50 * self.world.terrain.side + 50])
        for _ in range(DAY):
            self.forest.step()
        self.assertEqual([], self.forest.stumps)
        self.assertEqual(list(alone.life), list(self.nature.life))
        self.assertEqual(list(alone.terrain.bare), list(self.world.terrain.bare))

    def test_grows_again(self):
        """A new tree at the same place takes over from the stump."""
        plant = self.oak()
        self.forest.felled((plant.x, plant.z), 0.)
        self.assertIsNone(self.nature.refusal("birch", plant.x, plant.z))
        young = self.oak(age=12.)
        for _ in range(9 * DAY):
            self.forest.step()
        self.assertIn((young.x, young.z), self.nature.reached)
        self.assertGreater(self.world.terrain.alive(100., 100.), .5)

    def test_seeds(self):
        """A ripe plant gives some, then rests; a young one has none."""
        ripe, young, seen = self.oak(), self.oak(110., 100., 5.), set()
        before = self.nature.seeds["oak"]
        self.forest.mark("gather", (95., 100.), (115., 100.), 2.5)
        self.assertEqual({(ripe.x, ripe.z)}, self.forest.marks["gather"])
        self.ticks(DAY, seen=seen)
        self.assertIn(Gather, seen)
        self.assertEqual(before + SEEDS["oak"], self.nature.seeds["oak"])
        self.forest.mark("gather", (95., 100.), (115., 100.), 2.5)
        self.assertEqual(set(), self.forest.marks["gather"])
        for _ in range(int(GIVES_AGAIN * DAY)):
            self.forest.step()
        self.assertTrue(self.forest.good("gather", ripe) and not self.forest.good("gather", young))

    def test_saved(self):
        """A game goes on the same, from any moment, with its stumps."""
        flourish(self.town, count=120)
        trees = [plant for plant in self.nature.plants if plant.kind != "rock" and self.town.paths.far((plant.x, plant.z)) < 140][:14]
        for n, plant in enumerate(trees):
            self.forest.mark("gather" if n % 3 == 0 else "fell", (plant.x, plant.z), (plant.x, plant.z), .1)
        for _ in range(5):
            self.ticks(151)
            state = json.dumps(pack(self.world, self.camera))
            other = unpack(json.loads(state), self.camera)
            self.assertEqual(state, json.dumps(pack(other, self.camera)))
        self.assertTrue(self.forest.stumps)
        self.assertEqual(list(self.nature.life), list(other.settlement.nature.life))
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))

    def test_older_game(self):
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["forest"]
        self.assertEqual([], unpack(saved, self.camera).settlement.forest.stumps)

    def test_falls(self):
        """Away from who cut it, once, down to the ground."""
        x, y, z = moved(leaning(math.pi / 2, 1.5), (0., 1., 0.))
        self.assertTrue(x > .95 and abs(z) < 1e-6 and 0 < y < .1)
        plant, view = self.oak(), ForestView()
        self.forest.felled((plant.x, plant.z), 0.)
        heights = []
        for frame in range(80):
            for _, turn in view.falling(self.forest, 5 + frame / 20):
                heights.append(moved(turn, (0., 1., 0.))[1])
        self.assertEqual((1., []), (round(heights[0], 3), self.forest.falling))
        self.assertLess(min(heights), .1)
        self.assertGreaterEqual(min(heights), 0)
        self.assertAlmostEqual(len(heights), LASTS * 20, delta=2)

    def test_told(self):
        plant = self.oak()
        for tr in map(translator, TEXTS):
            self.assertIn(str(timber(plant)), growing(tr, self.town, plant.x, plant.z))
            for name in ("fell", "gather"):
                self.assertIn("7", tr(name + "_help", 7))
            for make in (Fell, Gather):
                for state in ("walk", "work"):
                    self.town.agents[0].item, self.town.agents[0].state = make(self.forest, (plant.x, plant.z), 99., 99.), state
                    self.assertTrue(doing(tr, self.town, self.town.agents[0]))


if __name__ == "__main__":
    unittest.main()
