"""The fifth land: its stream and what is taken from it, its wild cereals, its fields, the mill and the bread, its missions and its saved games."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import mill, missions_window
from mendlands.camera import Camera
from mendlands.cereals import CROPS, DAYS, GLEANED, SPARED, STAGES, Feed, Field, Reap, SowField
from mendlands.film import Film, mission, story
from mendlands.game import Game
from mendlands.journal import moments
from mendlands.land import LANDS, enter, here
from mendlands.market import GOODS
from mendlands.meals import PORTION
from mendlands.missions_vale import MISSIONS
from mendlands.model import World
from mendlands.record import pack, unpack
from mendlands.river import TAKES, TARGET, USUAL
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, growing
from mendlands.vale_view import crops
from mendlands.workshop import MADE_HERE, RECIPES, new_place

DAY = 720


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


class ValeLandTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])
        self.world = World("vale")
        self.town, self.terrain = self.world.settlement, self.world.terrain

    def copy(self, world=None):
        camera = Camera(*here.LOOK)
        camera.y = 0.
        saved = json.loads(json.dumps(pack(world or self.world, camera)))
        return unpack(saved, camera), saved

    def built(self, kind, x, z, **held):
        place = new_place(kind, x, z, 0.)
        place.build(10000)
        place.held.update(held)
        self.town.yard.add(place)
        return place

    def open_stream(self):
        lake = self.town.lake
        lake.opened, lake.dug, lake.firm = {0, 1, 2, 3}, set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
        self.terrain.water, self.terrain.flowing = here.LEVEL, True

    def test_everything_can_be_reached(self):
        town, far = self.town, self.town.paths.far
        places = [here.ENTRY, *(piece[:2] for piece in (*here.ROAD_PIECES, *here.OUTLET)), *town.lake.spots, *here.GAUGES, *(town.stands.spot(n) for n in range(len(here.WILD)))]
        self.assertTrue(all(far(place) < math.inf for place in places))
        self.assertTrue(all(far((item.x, item.z)) < math.inf for item in town.items))

    # --- the stream

    def test_flow(self):
        """A dry spell weakens the spring, held banks keep a part of it, the fields take theirs and the limit stops them."""
        river, town = self.town.river, self.town
        self.assertEqual((0, 0, False), (river.share, river.left, river.gives()))
        self.open_stream()
        self.assertEqual(1, river.share)
        self.assertTrue(all(river.gives() for _ in range(5)))
        self.assertEqual(USUAL - 5 * TAKES, river.left)
        river.limited = True
        while river.gives():
            pass
        self.assertEqual(TARGET, river.left)
        spell = next(day for day in range(9, 60) if self.weather(day))
        town.minutes = spell * 1440 + 60
        for _ in range(4 * DAY):
            river.step(town, 1 / DAY)
        bare = river.flow
        town.lake.planted = {n: 9. for n in range(24, 24 + len(here.OUTLET))}
        for _ in range(4 * DAY):
            river.step(town, 1 / DAY)
        self.assertLess(bare, TARGET)
        self.assertGreater(river.flow, TARGET)

    def weather(self, day):
        from mendlands.weather import dry
        return dry(self.town.nature.seed, day) and not dry(self.town.nature.seed, day - 1)

    def test_wheel_follows_the_flow(self):
        self.open_stream()
        self.built("wheel", 246., 250.)
        town = self.town
        town.minutes = 60               # no sun
        usual = town.energy.power
        town.river.flow = USUAL / 2
        self.assertAlmostEqual(usual / 2, town.energy.power)

    # --- seeds and fields

    def test_wild_plants_are_spared(self):
        stands, cereals = self.town.stands, self.town.cereals
        for n in range(3):
            stands.did(self.town, "survey", n)
        stands.limited = True
        for _ in range(20):
            for task, n in list(stands.tasks()):
                stands.did(self.town, task, n)
        self.assertGreaterEqual(stands.least, SPARED)
        self.assertEqual({2}, set(cereals.lots.values()))
        before = stands.least
        stands.step(1.)
        self.assertGreater(stands.least, before)
        self.assertLess(stands.least, before + GLEANED)

    def test_a_field(self):
        """Sown, watered by the stream, harvested: its soil tires, the best seeds are kept and compost feeds it."""
        town, cereals = self.town, self.town.cereals
        self.open_stream()
        field = self.built("field", 232., 262.)
        self.assertIsNone(cereals.to_do())
        cereals.lots["einkorn"] = 1
        field.rich = .9
        work = cereals.to_do()
        self.assertIsInstance(work, SowField)
        work.begin()
        self.assertEqual(0, cereals.lots["einkorn"])
        work.give_up()
        self.assertEqual(1, cereals.lots["einkorn"])
        work.begin()
        work.finish()
        for _ in range(int((DAYS + 1) * DAY)):
            town.river.step(town, 1 / DAY)
            cereals.step(1 / DAY)
        self.assertTrue(field.ripe)
        self.assertLess(field.stage, STAGES + 1)
        reaped = cereals.to_do()
        self.assertIsInstance(reaped, Reap)
        kg = cereals.yields(field, "einkorn")
        reaped.begin()
        reaped.finish()
        self.assertEqual((kg, 2), (field.held["grain"], cereals.lots["einkorn"]))
        self.assertAlmostEqual(.75, field.rich)
        self.assertGreater(cereals.yields(field, "einkorn") / (.3 + .7 * field.rich), kg / (.3 + .7 * .9) * 1.3)
        self.built("storage", 214., 290., compost=20)
        feed = cereals.to_do()
        self.assertIsInstance(feed, Feed)
        feed.begin()
        feed.fill()
        feed.finish()
        self.assertGreater(field.rich, .95)
        self.assertEqual(field.state(), next(place for place in self.copy()[0].settlement.yard.places if isinstance(place, Field)).state())

    def test_rotation_and_bank(self):
        cereals, field = self.town.cereals, self.built("field", 232., 262.)
        cereals.lots.update(einkorn=3, lentils=2)
        self.assertEqual("einkorn", cereals.next_crop(field))
        field.last = "einkorn"
        self.assertEqual("lentils", cereals.next_crop(field))
        cereals.lots.update(einkorn=1, lentils=1)
        self.built("seed_bank", 190., 300.)
        self.assertEqual((None, 2), (cereals.next_crop(field), cereals.kept))          # the last lots are never sown
        field.choice = "fallow"
        rich = field.rich
        cereals.step(1.)
        self.assertGreater(field.rich, rich)

    def test_field_near_the_water(self):
        self.assertEqual("field_far", self.town.refuses(new_place("field", 120., 330., 0.)))
        self.assertIsNone(self.town.refuses(new_place("field", 232., 262., 0.)))

    # --- the mill and the bread

    def test_mill_stands_on_the_bank(self):
        place = self.town.placed("mill", 245., 262., 0.)
        self.assertIsNone(self.town.refuses(place))
        x, z = place.at(4.45, 0)
        self.assertLess(min(math.dist((x, z), piece[:2]) for piece in here.OUTLET), 2.6)          # its wheel is in the water
        self.assertEqual("mill_far", self.town.refuses(self.town.placed("mill", 200., 262., 0.)))

    def test_old_mill(self):
        old = self.town.machines.halls[0]
        self.assertIsNone(old.order())
        old.mend(old.effort)
        made = next(place for place in self.town.yard.places if place.kind == "mill")
        self.assertTrue(made.built)
        self.assertIn(old.number, self.town.gone_ruins)
        self.assertLess(self.town.paths.far(made.front), math.inf)

    def test_mill_grinds_or_lights(self):
        place = self.built("mill", 263., 321., grain=40)
        place.step(self.town, 5.)
        self.assertEqual(40, place.held["grain"])            # no water yet
        self.open_stream()
        self.assertEqual(0, place.gives(1.))
        for _ in range(400):
            place.step(self.town, 1 / 30)
        self.assertEqual((32, 8, 32), (place.held["flour"], place.held["organic_waste"], self.town.records["flour"]))
        self.assertEqual((mill.POWER, mill.POWER / 2), (place.gives(1.), place.gives(.5)))
        place.choice = "flour"
        self.assertEqual(0, place.gives(1.))
        place.choice, place.held["grain"] = "power", 20
        self.assertEqual((mill.POWER, 20, 0), (place.gives(1.), place.available("grain"), place.room_for("grain")))

    def test_bread(self):
        """The oven orders by itself, a workshop never makes bread, and it is eaten before the rest."""
        town = self.town
        oven = self.built("bakery", 200., 300., flour=10, scrap_wood=6)
        self.assertNotIn("bread", MADE_HERE)
        self.assertEqual([], town.yard.workshops)
        mill.step(town, 1 / 30)
        self.assertEqual(["bread", "bread"], oven.orders)
        self.assertEqual("bread", oven.ready)
        recipe = RECIPES["bread"]
        self.assertFalse(recipe.by_fire)
        for kind, kg in recipe.inputs.items():
            oven.promise(kind, kg)
        oven.make("bread")
        portions, left = town.meals.portions, town.meals.left
        self.assertEqual(7, town.meals.bread)
        town.meals.step(12 * 60 + 30)
        eaten = math.ceil(PORTION * len(town.agents))
        self.assertEqual((7 - eaten, eaten), (town.meals.bread, town.records["bread_eaten"]))
        self.assertAlmostEqual(portions + eaten / PORTION - len(town.agents), town.meals.portions)
        self.assertGreater(left, 0)

    # --- saved games, missions and texts

    def test_goes_on_the_same(self):
        town = self.town
        self.open_stream()
        for ground in (town.river, town.stands, town.lake):
            town.work_on(ground)
        town.river.limited = True
        for x, z in ((232., 250.), (232., 264.)):
            self.built("field", x, z)
        town.cereals.lots.update(einkorn=2, emmer=1)
        self.built("mill", 263.65, 321.14, grain=60)
        self.built("bakery", 200., 300., flour=20, scrap_wood=12)
        town.open_ground()
        run(self.world, 2 * DAY + 133)
        self.assertGreater(town.records["flour"], 0)
        other, saved = self.copy()
        self.assertEqual(saved, self.copy(other)[1])
        run(self.world, DAY)
        run(other, DAY)
        self.assertEqual(self.copy()[1], self.copy(other)[1])

    def test_ten_missions(self):
        goals = [goal for each in MISSIONS for goal in each.goals]
        self.assertEqual((10, len(goals)), (len(MISSIONS), len({goal.name for goal in goals})))
        names = {f"mission_{each.name}" for each in MISSIONS} | {f"film_{each.name}" for each in MISSIONS} | {f"{start}_{goal.name}" for goal in goals for start in ("goal", "hint")}
        names |= {"of_" + goal.unit for goal in goals} | {f"moment_{moment.name}{more}" for moment in moments() for more in ("", "_more")} | {"sow_" + name for name in (*CROPS, "rotation", "fallow")} | {"mill_" + name for name in mill.CHOICES}
        for texts in TEXTS.values():
            self.assertLessEqual(names | GOODS.keys() - {"meals", "seeds"}, texts.keys())
        self.world.missions.step()
        self.assertEqual(set(), self.world.missions.reached - {"food_days"})         # the founders bring meals

    def test_each_goal_is_shown(self):
        game = Game()
        game.enter(self.world)
        for each in MISSIONS:
            for goal in each.goals:
                game.camera.approach = None
                missions_window.show(game, goal.name)
                self.assertIsNotNone(game.camera.approach or game.placing or game.opened, goal.name)

    def test_scenes(self):
        entries = [[moment.name, 0, list(moment.view(self.town))] for moment in moments()]
        for shots in (story().arrival(), story().finale(self.town, {moment.name: "x" for moment in moments()}, entries), *(mission(self.town, each.name) for each in MISSIONS)):
            film = Film(shots)
            self.assertTrue(all(shot.text in texts for texts in TEXTS.values() for shot in shots))
            while not film.over:
                film.step(self.terrain, .1)
                if not film.over:
                    x, y, z = film.camera.eye
                    self.assertGreater(y, self.terrain.ground(x, z) + 1)

    def test_words_and_looks(self):
        for crop, age in (("einkorn", 1.), ("emmer", 3.), ("lentils", 5.), (None, 0.)):
            place = self.built("field", 232., 262.)
            place.crop, place.age = crop, age
            self.assertEqual(bool(crop), bool(list(crops(place))))
        for kind in ("mill", "bakery", "seed_bank"):
            self.built(kind, 200., 300.)
        for lang in TEXTS:
            tr = translator(lang)
            for number in range(len(here.RUINS)):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))
            for number in range(len(self.town.yard.places)):
                self.assertTrue(describe(tr, self.town, ("place", number)))
            for x, z in (here.GAUGES[0], self.town.stands.spot(0), here.OUTLET[9][:2]):
                self.assertTrue(growing(tr, self.town, x, z))


if __name__ == "__main__":
    unittest.main()
