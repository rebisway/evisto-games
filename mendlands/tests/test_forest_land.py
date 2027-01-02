"""The second land: its map, what is new there, its missions, and its saved games beside those of the quarry."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import missions_window, nursery
from mendlands.camera import Camera
from mendlands.film import Film, mission, story
from mendlands.game import Game
from mendlands.journal import moments
from mendlands.land import LANDS, enter, here
from mendlands.missions import gained
from mendlands.missions_forest import MISSIONS
from mendlands.model import World
from mendlands.pond import moisture
from mendlands.record import pack, unpack
from mendlands.slopes import GROWS, LESS
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import FAMILIES, SLOPES, SOIL, describe, growing, kinds_of
from mendlands.weather import dry
from mendlands.workshop import new_place

DAY = 720
THICK = 132., 196.      # where the dead trees are the thickest


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


class ForestLandTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])
        self.world = World("forest")
        self.town, self.terrain = self.world.settlement, self.world.terrain

    def copy(self, world=None):
        camera = Camera(*here.LOOK)
        camera.y = 0.
        saved = json.loads(json.dumps(pack(world or self.world, camera)))
        return unpack(saved, camera), saved

    def built(self, kind, x=200., z=270., **held):
        place = new_place(kind, x, z, 0.)
        place.build(10000)
        place.held.update(held)
        self.town.yard.add(place)
        return place

    # --- the map

    def test_everything_can_be_reached(self):
        far = self.town.paths.far
        places = [*here.REFUGES, here.ENTRY, *(spot[:2] for spot in self.town.slopes.spots), *(piece[:2] for piece in (*here.ROAD_PIECES, *here.OUTLET)), *self.town.lake.spots]
        self.assertTrue(all(far(place) < math.inf for place in places))
        self.assertTrue(all(far((item.x, item.z)) < math.inf for item in self.town.items))

    def test_stream_goes_down(self):
        heights = [self.terrain.height(x, z) for x, z, _ in here.OUTLET]
        self.assertTrue(all(b < a + .1 for a, b in zip(heights, heights[1:])))
        self.assertLess(heights[0], here.LEVEL)
        self.assertLess(heights[-1], here.LEVEL - 6)

    def test_slopes_are_steep_but_can_be_walked(self):
        for x, z, _ in self.town.slopes.spots[:self.town.slopes.steep]:
            self.assertTrue(.2 < self.terrain.slope(self.terrain.cell(x, z)) < .6)

    def test_nothing_is_gained_at_first(self):
        self.assertEqual((0, 0), gained(self.town))
        self.assertGreater(self.town.first_green[1], 500)
        self.assertEqual(0, self.town.habitat.kinds + self.town.habitat.ways)

    # --- both lands

    def test_lands_do_not_mix(self):
        before = here.POND
        camera = Camera(0, 0)
        camera.y = 0.
        quarry = pack(World(), camera)
        self.assertNotEqual(before, here.POND)
        self.assertEqual(("quarry", 128), (quarry["scene"], quarry["seed"]))
        other = unpack(self.copy_of_forest(), Camera(0, 0))
        self.assertEqual(("forest", before), (other.land, here.POND))
        with self.assertRaises(ValueError):
            unpack({**quarry, "scene": "nowhere"}, Camera(0, 0))
        self.assertEqual("forest", here.name)
        with self.assertRaises(ValueError):
            unpack({**quarry, "records": 3}, Camera(0, 0))
        self.assertEqual("forest", here.name)

    def copy_of_forest(self):
        enter("forest")
        saved = self.copy()[1]
        enter("quarry")
        return saved

    def test_own_words(self):
        for lang in TEXTS:
            forest = translator(lang)("reserve")
            enter("quarry")
            self.assertNotEqual(forest, translator(lang)("reserve"))
            enter("forest")
        self.assertTrue(all(key.split("@")[0] in TEXTS["en"] and key.split("@")[1] in LANDS for key in TEXTS["en"] if "@" in key))

    def test_grounds_of_each_land(self):
        self.assertIn(SLOPES, kinds_of("spade"))
        self.assertNotIn(SOIL, kinds_of("spade"))
        enter("quarry")
        self.assertIn(SOIL, kinds_of("spade"))
        self.assertNotIn(SLOPES, kinds_of("spade"))
        self.assertEqual(set(FAMILIES["spade"][1]), {kind for land in LANDS for kind in (enter(land), *kinds_of("spade")) if kind})         # each is of use somewhere

    # --- slopes and stream

    def test_slopes(self):
        town, slopes = self.town, self.town.slopes
        self.built("storage", 222., 262., scrap_wood=400)
        town.open_ground()
        town.work_on(slopes)
        run(self.world, 6 * DAY)
        self.assertEqual(4, slopes.studied)
        self.assertEqual(slopes.steep, len(slopes.held))
        self.assertGreater(slopes.less, LESS)
        before = town.yard.places[1].held.get("scrap_wood", 0)
        self.assertEqual(400 - 6 * slopes.steep, before)
        x, z = slopes.spot(0)
        self.assertGreater(self.terrain.alive(x, z), .3)

    def test_mud_held_back(self):
        slopes = self.town.slopes
        for number in range(slopes.steep):
            slopes.did(self.town, "spread", number)
        self.assertEqual(0, slopes.less)
        for _ in range(int((GROWS + .1) * DAY)):
            slopes.step(1 / DAY)
        self.assertAlmostEqual(60, slopes.less)
        self.assertGreater(slopes.calm, 1)

    def test_full_pond_leaves_the_stream_open(self):
        """The bed can be cleared even when the pond is full: nothing makes the mission impossible."""
        for land in ("forest", "works"):
            world = World(land)
            town = world.settlement
            world.terrain.water = here.LEVEL
            town.open_ground()
            self.assertTrue(all(town.paths.far(spot) < math.inf for spot in town.lake.spots), land)

    def test_stream(self):
        town, lake = self.town, self.town.lake
        x, z, _ = here.OUTLET[20]
        self.assertEqual(0, moisture(self.terrain, x, z))
        for n in range(4):
            lake.did(town, "clear", n)
        for n in range(len(here.OUTLET)):
            lake.did(town, "dig_out", 4 + n)
            lake.did(town, "spread", 4 + n)
        run(self.world, 5 * DAY)
        self.assertTrue(self.terrain.flowing)
        self.assertEqual(1, moisture(self.terrain, x, z))
        self.assertAlmostEqual(1, lake.sided)
        other = self.copy()[0]
        self.assertTrue(other.terrain.flowing)
        self.assertEqual(lake.planted, other.settlement.lake.planted)

    # --- the forest

    def test_reserve_keeps_dead_trees(self):
        town = self.town
        self.assertEqual("little_rock", town.reserve.choose((200., 262.)))
        self.assertIsNone(town.reserve.choose(THICK))
        self.assertGreaterEqual(town.reserve.trees, 8)
        self.assertGreaterEqual(town.reserve.area, 300)
        kept = town.reserve.snags(THICK)
        town.brush(THICK, THICK, 30.)
        self.assertFalse(any(town.ordered(number) for number in kept))
        town.take_apart(kept[0])
        self.assertFalse(town.ordered(kept[0]))

    def test_order_given_before_is_taken_back(self):
        number = self.town.reserve.snags(THICK)[0]
        self.town.take_apart(number)
        self.assertTrue(self.town.ordered(number))
        self.town.reserve.choose(THICK)
        self.assertFalse(self.town.ordered(number))

    def test_nursery(self):
        """A seed and 2 kg of compost give four plants, and an interrupted work gives them back."""
        town = self.town
        self.built("storage", 222., 262., organic_waste=12)
        place = self.built("nursery")
        seeds = sum(town.nature.seeds.values())
        pot = nursery.to_pot(town)
        pot.begin()
        pot.fill()
        pot.give_up()
        self.assertEqual((seeds, 12), (sum(town.nature.seeds.values()), town.yard.places[1].held["organic_waste"]))
        for _ in range(3):
            pot = nursery.to_pot(town)
            pot.begin()
            pot.fill()
            pot.finish()
        self.assertEqual(seeds - 3, sum(town.nature.seeds.values()))
        other = self.copy()[0].settlement
        self.assertEqual(place.trays, other.yard.places[2].trays)
        for _ in range(int(1.6 * DAY)):
            nursery.step(town, 1 / DAY)
        self.assertEqual(seeds - 3 + 12, sum(town.nature.seeds.values()))
        self.assertEqual((12, [None] * 6), (town.records["saplings"], place.trays))

    def test_quota(self):
        """Nothing more is felled in a day than what grew the day before."""
        town, forest = self.town, self.town.forest
        forest.quota = True
        for place in here.REFUGES:
            forest.mark("fell", place, place, 16.)
        run(self.world, 1)
        agent, tools = town.agents[0], {"saw": ("fell",)}
        town.minutes = 9 * 60
        self.assertIsNone(forest.to_do(agent, tools))
        forest.grew = 10000
        self.assertIsNotNone(forest.to_do(agent, tools))

    def test_sawmill(self):
        town, mill = self.town, self.town.machines.sawmill
        town.machines.kits = 2
        self.assertIsNone(mill.order())
        mill.mend(mill.effort)
        self.assertTrue(mill.powered)
        self.assertNotIn(mill.number, town.gone_ruins)
        self.assertEqual(1, town.records["sawmill"])
        tr = translator("fr")
        self.assertIn("Scierie", describe(tr, town, ("ruin", mill.number)))
        other = self.copy()[0].settlement.machines.sawmill
        self.assertTrue(other.works)

    def test_thirst_in_a_dry_spell(self):
        """Young plants nobody waters die in a harsh land, and the spell does not count then."""
        town = self.town
        self.assertEqual([14, 15, 16, 17], [day for day in range(30) if dry(here.SEED, day)])
        nature, rng = town.nature, __import__("random").Random(1)
        for n in range(30):
            nature.plant("oak", 120. + 3 * n, 330., rng, .5, 0.)
        self.world.clock.tick = 14 * DAY - 1
        run(self.world, 5 * DAY)
        self.assertEqual((30, 30), (town.habitat.watched, town.habitat.lost))
        self.assertFalse(any(plant.z == 330. for plant in nature.plants))
        self.assertEqual(0, town.records["dry_spells"])

    # --- saved games

    def test_goes_on_the_same(self):
        town = self.town
        town.brush((132., 281.), (160., 226.), 15.)
        town.work_on(town.slopes)
        town.work_on(town.road)
        town.forest.mark("gather", here.REFUGES[1], here.REFUGES[1], 10.)
        town.habitat.find(*here.REFUGES[0])
        run(self.world, 2 * DAY + 77)
        other, saved = self.copy()
        again = self.copy(other)[1]
        self.assertEqual(saved, again)
        run(self.world, DAY)
        run(other, DAY)
        self.assertEqual(self.copy()[1], self.copy(other)[1])

    # --- missions, scenes and texts

    def test_ten_missions(self):
        goals = [goal for each in MISSIONS for goal in each.goals]
        self.assertEqual(10, len(MISSIONS))
        self.assertEqual(len(goals), len({goal.name for goal in goals}))
        for texts in TEXTS.values():
            self.assertLessEqual({f"mission_{each.name}" for each in MISSIONS} | {f"film_{each.name}" for each in MISSIONS}, texts.keys())
            self.assertLessEqual({f"{start}_{goal.name}" for goal in goals for start in ("goal", "hint")} | {"of_" + goal.unit for goal in goals}, texts.keys())
            self.assertLessEqual({f"moment_{moment.name}{more}" for moment in moments() for more in ("", "_more")}, texts.keys())
        self.world.missions.step()
        self.assertEqual(0, self.world.missions.done)
        self.assertEqual(set(), self.world.missions.reached)

    def test_each_goal_is_shown(self):
        """“Show me” leads somewhere on the map for every goal."""
        game = Game()
        game.enter(self.world)
        for each in MISSIONS:
            for goal in each.goals:
                game.camera.approach = None
                missions_window.show(game, goal.name)
                self.assertIsNotNone(game.camera.approach, goal.name)

    def test_scenes(self):
        everything = {moment.name: "x" for moment in moments()}
        entries = [[moment.name, 0, list(moment.view(self.town))] for moment in moments()]
        for shots in (story().arrival(), story().finale(self.town, everything, entries), *(mission(self.town, each.name) for each in MISSIONS)):
            film = Film(shots)
            self.assertTrue(all(shot.text in texts for texts in TEXTS.values() for shot in shots))
            while not film.over:
                film.step(self.terrain, .1)
                if not film.over:
                    x, y, z = film.camera.eye
                    self.assertGreater(y, self.terrain.ground(x, z) + 1)

    def test_words_on_the_ground(self):
        for lang in TEXTS:
            tr = translator(lang)
            for x, z in (self.town.slopes.spot(0), here.REFUGES[1], here.OUTLET[5][:2], here.ROAD_PIECES[3][:2], here.SPRING):
                self.assertIsInstance(growing(tr, self.town, x, z), str)
            for number, ruin in enumerate(here.RUINS[:3]):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))


if __name__ == "__main__":
    unittest.main()
