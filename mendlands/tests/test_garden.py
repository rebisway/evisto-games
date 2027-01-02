"""The kitchen gardens and the meals: what grows is watered, picked, cooked and eaten, and a saved game goes on the same."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.chores import Cook, Harvest, Sow, Till
from mendlands.game import Game
from mendlands.garden import CROP, DAYS, YIELD
from mendlands.meals import FIRST, HUNGRY, PORTION, WORST
from mendlands.missions import QUARRY
from mendlands.record import pack, unpack
from mendlands.relief import MOST
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe_place
from test_windows import Pointer

GOALS = {goal.name: goal for mission in QUARRY for goal in mission.goals}

DAY = 720
SPOTS = (84., 98.), (62., 74.), (62., 130.), (53., 118.), (74., 118.)


class GardenTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        for item in self.town.items:
            item.gone |= item.ruin is None and math.dist((item.x, item.z), (85, 105)) < 22

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.step(world.clock.minutes)
            world.missions.step()

    def garden(self, at=SPOTS[0], done=True):
        self.assertIsNone(self.town.build("garden", *at, math.pi))
        place = self.town.yard.places[-1]
        if done:
            place.done = place.plan.effort
        return place

    def again(self):
        return unpack(json.loads(json.dumps(pack(self.world, self.camera))), self.camera)

    def test_from_the_site_to_the_meal(self):
        """With its materials and a wet ground, the founders do all the rest."""
        garden = self.garden(done=False)
        self.town.depot.held.update(organic_waste=6)
        chores = set()
        for _ in range(7 * DAY):
            for bed in garden.beds:
                bed.wet = max(bed.wet, 1.) if bed.sown else bed.wet
            self.ticks(1)
            chores |= {type(agent.item) for agent in self.town.agents}
            if Cook in chores:
                break
            self.town.meals.portions, self.town.drinking.cask = 12., .3
        self.ticks(DAY)
        self.assertTrue(garden.built)
        self.assertLessEqual({Till, Sow, Harvest, Cook}, chores)
        self.assertGreaterEqual(self.town.records["harvested"], 2 * YIELD)

    def test_grows_with_water(self):
        bed = self.garden().beds[0]
        terrain = self.world.terrain
        bed.sow()
        bed.grow(terrain, .9)
        self.assertAlmostEqual(.9, bed.age)
        bed.grow(terrain, .5)
        bed.grow(terrain, 5)
        self.assertLess(bed.age, 1.5)               # dry: it waits
        self.assertTrue(self.town.watering.thirsty(bed))
        self.town.watering.soak((bed.x, bed.z))
        self.assertFalse(self.town.watering.thirsty(bed))
        for _ in range(3):
            bed.wet = 1.
            bed.grow(terrain, 1.)
        self.assertEqual((DAYS, True), (bed.age, bed.ripe))
        bed.harvest()
        self.assertEqual((False, YIELD), (bed.sown, bed.garden.held[CROP]))

    def test_buckets(self):
        """The inhabitants water it by themselves."""
        garden = self.garden()
        shop = self.town.build("craft_shop", *SPOTS[4], math.pi)
        self.assertIsNone(shop)
        shop = self.town.yard.places[-1]
        shop.done = shop.plan.effort
        shop.made["bucket"] = 1
        self.ticks(6 * DAY)
        self.assertGreaterEqual(self.town.records["harvested"], 2 * YIELD)
        self.assertIsNotNone(garden)

    def test_meals(self):
        self.ticks(DAY)                             # from 8:00 to 8:00
        meals = self.town.meals
        self.assertEqual(FIRST - 9, meals.portions)
        meals.portions, self.town.relief.sent = 0., MOST       # no help any more
        self.ticks(3 * DAY)
        self.assertEqual([WORST] * 3, [agent.hunger for agent in self.town.agents])
        self.assertEqual("hungry", self.town.reason)
        meals.portions = 100.
        self.ticks(DAY)
        self.assertTrue(all(agent.hunger == 0 for agent in self.town.agents))
        self.assertAlmostEqual(100 - 9 - 3 * WORST, meals.portions)

    def test_cooking_loses_nothing(self):
        garden, meals = self.garden(), self.town.meals
        garden.held[CROP], meals.portions = 10, 0.
        cook = meals.to_cook()
        cook.begin()
        self.assertIsNone(meals.to_cook())
        cook.fill()
        self.assertEqual(3, garden.held[CROP])
        cook.give_up()
        self.assertEqual((10, 0), (garden.held[CROP], garden.promised[CROP]))
        cook = meals.to_cook()
        cook.begin()
        cook.give_up()
        self.assertEqual(10, garden.free(CROP))
        cook = meals.to_cook()
        cook.begin()
        cook.fill()
        cook.finish()
        self.assertAlmostEqual(7 / PORTION, meals.portions)

    def test_refused(self):
        self.garden()
        self.assertEqual("taken", self.town.build("storage", SPOTS[0][0] + 3, SPOTS[0][1], 0.))
        steep = next((x, z) for x in range(20, 200, 4) for z in range(20, 200, 4)
                     if self.town.refuses(self.town.placed("storage", x, z, 0.)) is None and self.town.placed("garden", x, z, 0.).uneven(self.world.terrain))
        self.assertEqual("steep_place", self.town.build("garden", *steep, 0.))

    def test_mission(self):
        for at in SPOTS[:4]:
            self.garden(at)
        self.assertEqual(200, GOALS["garden"].measure(self.town))

    def test_saved(self):
        """At each of its works, a saved game goes on the same."""
        garden = self.garden()
        self.town.depot.held.update(organic_waste=6)
        self.garden(SPOTS[1], done=False)
        for kind in (Till, Sow, Harvest, Cook):
            if kind is Harvest:
                for bed in garden.beds:
                    bed.age, bed.wet = DAYS, 1.
            elif kind is Cook:
                garden.held[CROP], self.town.meals.portions, self.town.drinking.cask = 10, 3., .3
            for _ in range(2 * DAY):
                if any(type(agent.item) is kind for agent in self.town.agents):
                    break
                self.ticks(1)
            else:
                self.fail(kind)
            for _ in range(2):
                again = self.again()
                self.ticks(120)
                self.ticks(120, again)
                self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(again, self.camera)))
                self.ticks(5)

    def test_old_game(self):
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["meals"]
        for agent in saved["agents"]:
            del agent["hunger"]
        self.assertEqual(FIRST, unpack(saved, self.camera).settlement.meals.portions)

    def test_told(self):
        garden = self.garden()
        for language in TEXTS:
            tr = translator(language)
            for age in (-1., 1., DAYS):
                garden.beds[0].age, garden.beds[0].wet = age, 0. if age > 0 else -1.
                self.assertIn("50 m²", describe_place(tr, self.town, garden))
            self.assertTrue(self.game.windows["depot"].draw(Pointer(1, 1, 757), tr, self.game, self.town.depot, 757 / 600))


if __name__ == "__main__":
    unittest.main()
