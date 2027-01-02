"""The pens: who is tamed there, what they eat and drink, what they give, and when they leave."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands import removal
from mendlands.animals_view import AnimalsView
from mendlands.game import Game
from mendlands.herds import BASKET, KINDS, MANURE, RACK, TROUGH, Collect, Fill, Mow
from mendlands.nature import flourish
from mendlands.place_view import PlaceView
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, doing

DAY = 720


class Uploads:
    """Takes the meshes as the scene would."""

    def mesh_upload(self, *made):
        return len(made)


class HerdsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        flourish(self.town)
        for item in self.town.items:
            item.gone |= item.ruin is None
        self.town.open_ground()
        self.town.meals.portions = 5000.
        self.herds, self.animals = self.town.herds, self.town.animals
        self.animals.count.update(rabbits=9., birds=12., deer=5.)

    def pen(self):
        spots = sorted(((float(x), float(z)) for x in range(60, 180, 4) for z in range(40, 130, 4)), key=lambda at: math.dist(at, (120, 80)))
        self.assertTrue(any(self.town.build("pen", *at, math.pi) is None for at in spots))
        pen = self.town.yard.places[-1]
        pen.done = pen.plan.effort
        pen.held.clear()
        self.town.open_ground()
        return pen

    def buckets(self):
        """A workshop which has made two of them."""
        self.assertTrue(any(self.town.build("craft_shop", float(x), 98., math.pi) is None for x in range(60, 110, 3)))
        shop = self.town.yard.places[-1]
        shop.done = shop.plan.effort
        shop.made["bucket"] = 2
        self.town.open_ground()

    def ticks(self, count, world=None, seen=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)
            if seen is not None:
                seen |= {type(agent.item) for agent in world.settlement.agents}

    def time(self, days, pen, full=True):
        """The herd alone, its rack and its trough being kept full or not."""
        for _ in range(int(days * DAY)):
            if full:
                pen.hay, pen.water = RACK, TROUGH
            self.herds.step()

    def test_tamed(self):
        """The wild ones which come in are not in the wild any more."""
        pen = self.pen()
        self.assertIsNone(self.herds.tame(pen, "rabbits"))
        self.time(2.9, pen)
        self.assertEqual((0, 9), (pen.number, self.animals.number("rabbits")))
        self.time(.2, pen)
        self.assertEqual((2, 7), (pen.number, self.animals.number("rabbits")))
        self.assertEqual(("herd_tamed", "rabbits"), self.herds.news)
        self.time(20, pen)
        self.assertEqual((KINDS["rabbits"].most, 7), (pen.number, self.animals.number("rabbits")))
        self.assertEqual(pen.capacity, pen.held[MANURE])
        self.herds.tame(pen, None)
        self.assertEqual((None, 0, 15), (pen.animal, pen.number, self.animals.number("rabbits")))

    def test_too_few(self):
        """A small population is left alone, and what waits without food does not come."""
        pen = self.pen()
        self.animals.count["deer"] = 3.
        self.assertEqual("too_few_wild", self.herds.tame(pen, "deer"))
        self.assertIsNone(pen.animal)
        self.herds.tame(pen, "birds")
        self.time(5, pen, False)
        self.assertEqual((0, 0.), (pen.number, pen.trust))
        self.animals.count["birds"] = 5.
        self.time(5, pen)
        self.assertEqual("too_few_wild", self.herds.lacks(pen))
        self.assertEqual(0, pen.number)

    def test_leaves(self):
        """Nobody dies of hunger: they go one after the other."""
        pen = self.pen()
        self.herds.tame(pen, "deer")
        self.time(3.1, pen)
        pen.hay = pen.water = 0.
        self.time(1.4, pen, False)
        self.assertEqual(2, pen.number)
        self.time(3, pen, False)
        self.assertEqual((0, 5), (pen.number, self.animals.number("deer")))
        self.assertEqual("deer", pen.animal)            # it can begin again

    def test_gives(self):
        pen = self.pen()
        for animal in KINDS:
            self.herds.tame(pen, animal)
            self.time(8, pen)
            self.assertEqual(KINDS[animal].food > 0, pen.food > 0)
            self.assertLessEqual(pen.food, BASKET)
            pen.food = 0.
            self.herds.tame(pen, None)

    def test_worked(self):
        """The inhabitants mow, bring water, and carry the milk to the camp."""
        pen, seen = self.pen(), set()
        self.buckets()
        self.herds.tame(pen, "deer")
        self.town.meals.foreign = 0.
        before = self.town.records["herd_food"]
        self.ticks(9 * DAY, seen=seen)
        self.assertLessEqual({Mow, Fill, Collect}, seen)
        self.assertGreaterEqual(pen.number, 2)
        self.assertGreater(self.town.records["herd_food"], before + 5)
        self.assertTrue(all(days > 0 for days in self.town.grass.low.values()))

    def test_taken_down(self):
        """The animals are let go, and whoever works for the pen does something else."""
        pen = self.pen()
        self.buckets()
        self.herds.tame(pen, "rabbits")
        self.time(4, pen)
        pen.hay = pen.water = 0.
        while not any(getattr(agent.item, "pen", None) for agent in self.town.agents):
            self.ticks(1)
        self.town.take_down(pen)
        removal.finish(self.town, self.town.yard.places[-1])
        self.assertFalse(any(getattr(agent.item, "pen", None) for agent in self.town.agents))
        self.assertEqual((9, []), (self.animals.number("rabbits"), self.herds.pens))
        self.ticks(DAY)

    def test_no_grass(self):
        pen = self.pen()
        self.herds.tame(pen, "rabbits")
        for plot, _ in self.town.grass.meadow():
            self.town.grass.shorten(plot)
        self.assertEqual("no_grass", self.herds.lacks(pen))
        self.assertFalse(isinstance(self.herds.to_do(), Mow))

    def test_saved(self):
        """A game goes on the same from any moment of the work."""
        pen = self.pen()
        self.buckets()
        self.herds.tame(pen, "birds")
        for _ in range(6):
            self.ticks(331)
            state = json.dumps(pack(self.world, self.camera))
            other = unpack(json.loads(state), self.camera)
            self.assertEqual(state, json.dumps(pack(other, self.camera)))
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))
        self.assertGreater(pen.trust, 0)

    def test_older_game(self):
        saved = pack(self.world, self.camera)
        del saved["grass"]
        self.assertEqual({}, unpack(json.loads(json.dumps(saved)), self.camera).settlement.grass.low)
        saved["herds"] = [[3, 4, 1.5]]          # from when only the hay was counted
        self.assertEqual({(3, 4): 1.5}, unpack(json.loads(json.dumps(saved)), self.camera).settlement.grass.low)

    def test_told_and_drawn(self):
        pen = self.pen()
        number, view = self.town.yard.places.index(pen), AnimalsView()
        view.town, view.terrain, view.time, view.groups, view.what, view.posed, view.ui, view.eye = self.town, self.town.terrain, 0., {}, 0, [], Uploads(), (0., 0., 0.)
        for animal in (None, *KINDS):
            self.herds.tame(pen, animal)
            for tr in map(translator, TEXTS):
                self.assertTrue(describe(tr, self.town, ("place", number)))
            if animal:
                self.time(8, pen)
                for step in range(200):         # nobody goes through the fence
                    view.time = .37 * step
                    for n in range(pen.number):
                        x, z, *_ = view.stroll(pen, number, n)
                        self.assertLess(math.dist((x, z), (pen.x, pen.z)), 4.5)
                        view.state = view.stroll(pen, number, n)
                        view.at = x, 0., z
                        getattr(view, "draw_" + animal)(n)
                for tr in map(translator, TEXTS):
                    describe(tr, self.town, ("place", number))
                self.herds.tame(pen, None)
        for agent, chore in zip(self.town.agents, (Mow(self.herds, pen, (0, 0), (9., 9.)), Collect(self.herds, pen), Fill(self.herds, pen, self.town.watering.barrels, (9., 9.)))):
            agent.item = chore
            for tr in map(translator, TEXTS):
                self.assertTrue(doing(tr, self.town, agent))
        self.assertTrue(PlaceView())


if __name__ == "__main__":
    unittest.main()
