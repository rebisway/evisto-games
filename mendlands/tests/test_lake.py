"""The lake: its spring, its outlet, its banks, how its water becomes good, its fish, and what is taken down."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.game import Game
from mendlands.lake import BANKS, GOOD, HOLDS, SOURCE
from mendlands.land import here
from mendlands.missions import QUARRY
from mendlands.record import pack, unpack
from mendlands.removal import Removal
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import growing

GOALS = {goal.name: goal for mission in QUARRY for goal in mission.goals}

DAY = 720


class LakeTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town, self.lake = self.world.settlement, self.world.settlement.lake
        for item in self.town.items:
            item.gone |= item.ruin is None and math.dist((item.x, item.z), (85, 105)) < 22

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)
            world.missions.step()

    def again(self, state=None):
        return unpack(json.loads(json.dumps(state or pack(self.world, self.camera))), self.camera)

    def work_done(self):
        self.lake.opened, self.lake.dug, self.lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
        self.lake.planted = dict.fromkeys(range(BANKS), 0.)

    def place(self, kind, x, z):
        self.assertIsNone(self.town.build(kind, x, z, math.pi))
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        return place

    def test_nothing_in_the_way(self):
        """No building nor hollow where the lake still asks for work: the mission could not end."""
        town, lake = self.town, self.town.lake
        x, z = lake.spot(SOURCE)
        self.assertEqual("on_shore", town.refuses(town.placed("filter_bed", x, z, 0.)))
        self.assertEqual("on_shore", town.refuses_basin(x, z))
        lake.opened, lake.dug, lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
        lake.planted = dict.fromkeys(range(BANKS), 9.)
        self.assertEqual([], lake.undone)
        self.assertNotEqual("on_shore", town.refuses(town.placed("filter_bed", x, z, 0.)))

    def test_reached(self):
        """Every piece can be worked on."""
        self.assertEqual(SOURCE + len(here.OUTLET) + BANKS, len(self.lake.spots))
        self.assertTrue(all(self.town.paths.far(spot) < math.inf for spot in self.lake.spots))
        self.assertGreater(4 * len(self.lake.band), 1.5 * GOALS["shores"].target)

    def test_by_the_inhabitants(self):
        """One order: they clear, dig, line and plant, and the materials are counted."""
        self.town.meals.portions = 900.
        self.town.depot.held.update(gravel=100, organic_waste=60)
        self.town.priorities.move("road", -4)
        self.town.work_on(self.lake)
        self.ticks(9 * DAY)
        self.assertTrue(self.lake.linked)
        self.assertEqual(BANKS, len(self.lake.planted))
        self.assertEqual(100 - 6 * len(here.OUTLET), self.town.depot.held.get("gravel", 0))
        self.assertEqual(60 - 2 * BANKS, self.town.depot.held.get("organic_waste", 0))
        self.assertGreater(self.world.terrain.water, here.LEVEL - HOLDS)
        self.assertLessEqual({"spring", "outlet", "shores"}, self.world.missions.reached)

    def test_becomes_good(self):
        """Muddy at first, good in a while, sooner with filter beds; then the fish come."""
        self.town.meals.portions = 900.
        self.work_done()
        self.ticks(DAY)
        self.assertLess(self.lake.quality, .4)
        self.assertEqual(0, self.lake.fish)
        other = self.again()
        for kind in range(2):
            bed = self.place("filter_bed", 160. + 12 * kind, 82.)
            self.assertTrue(bed.built)
        self.assertEqual(2, self.lake.beds)
        self.ticks(8 * DAY)
        self.ticks(8 * DAY, other)
        self.assertGreater(self.lake.quality, other.settlement.lake.quality)
        self.assertGreater(self.lake.quality, GOOD)
        self.assertGreater(self.town.animals.number("fish"), 0)
        self.assertIn("water_clean", self.world.missions.reached)
        self.ticks(8 * DAY, other)
        self.assertGreater(other.settlement.lake.quality, GOOD)     # the other way: only the time

    def test_bare_banks_stay_muddy(self):
        self.work_done()
        self.lake.planted = {}
        self.town.meals.portions = 900.
        self.ticks(14 * DAY)
        self.assertLess(self.lake.quality, GOOD)

    def test_far_bed(self):
        self.assertEqual("bed_far", self.town.build("filter_bed", 84., 98., 0.))

    def test_saved(self):
        self.town.depot.held.update(gravel=100, organic_waste=60)
        self.town.priorities.move("road", -4)
        self.town.work_on(self.lake)
        for _ in range(6):
            self.ticks(300)
            other = self.again()
            self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))

    def test_older_game(self):
        """The water of a game from before stays clear."""
        self.world.terrain.water = 32.7
        saved = pack(self.world, self.camera)
        for name in ("lake", "fed"):
            del saved[name]
        lake = self.again(saved).settlement.lake
        self.assertTrue(lake.runs)
        self.assertGreater(lake.quality, GOOD)

    def test_told(self):
        for language in TEXTS:
            tr = translator(language)
            self.assertTrue(growing(tr, self.town, *self.lake.spots[0]))
            self.world.terrain.water = 32.
            for mud in (.1, .4, .9):
                self.lake.mud = mud
                self.assertIn("%", growing(tr, self.town, *here.POND))
            self.world.terrain.water = -math.inf

    # --- taking down

    def test_taken_down(self):
        store = self.place("storage", 84., 98.)
        store.held["scrap_wood"] = 40
        self.assertIsNone(self.town.take_down(store))
        self.assertIsNone(self.town.take_down(store))
        self.assertEqual(1, sum(isinstance(place, Removal) for place in self.town.yard.places))
        before = sum(item.kg for item in self.town.items if item.kind == "scrap_wood" and not item.gone)
        other = self.again()
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))
        self.assertNotIn(store, self.town.yard.places)
        self.assertEqual(1, self.town.records["taken_down"])
        after = self.town.yard.depot.held.get("scrap_wood", 0) - 30 + self.town.carried + sum(item.kg for item in self.town.items if item.kind == "scrap_wood" and not item.gone)
        self.assertGreaterEqual(after, before + 40)

    def test_chosen_after_a_removal(self):
        """What is chosen stays the same building when another one goes, and nothing when it is the one which goes."""
        first, second = self.place("storage", 84., 98.), self.place("storage", 62., 74.)
        places, game = self.town.yard.places, self.game
        for gone, left in ((first, second), (second, None)):
            game.chosen = "place", places.index(second)
            game.keep_chosen()
            self.town.yard.remove(gone)
            game.keep_chosen()
            self.assertIs(left, game.opened)
            self.assertEqual(left and ("place", places.index(second)), game.chosen)

    def test_last_workshop(self):
        shop = self.place("craft_shop", 84., 98.)
        self.assertEqual("last_workshop", self.town.take_down(shop))
        self.assertEqual("not_removable", self.town.take_down(self.town.depot))

    def test_shelter_in_use(self):
        shelter = self.place("shelter", 84., 98.)
        while len(self.town.agents) < 5:
            self.town.arrivals.add()
        self.assertEqual("somebody_sleeps_there", self.town.take_down(shelter))
        self.assertTrue(self.town.arrivals.bed(8))

    def test_lives_on_its_own(self):
        """The days only count once the meals from outside are eaten."""
        self.ticks(2 * DAY)
        self.assertEqual(0, self.town.meals.fed)
        self.town.meals.foreign, self.town.meals.portions = 0., 200.
        self.ticks(2 * DAY)
        self.assertAlmostEqual(2, self.town.meals.fed, places=2)
        self.town.meals.bring(10)
        self.ticks(1)
        self.assertEqual(0, self.town.meals.fed)


if __name__ == "__main__":
    unittest.main()
