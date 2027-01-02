"""The missions: what is measured, in any order, and kept in a saved game."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.basins import Basin
from mendlands.chores import Craft, Sort
from mendlands.game import Game
from mendlands.missions_window import WALLS
from mendlands.missions import QUARRY
from mendlands.missions_window import STUCK, amount, show
from mendlands.model import World
from mendlands.nature import flourish
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from test_windows import Pointer

GOALS = {goal.name: goal for mission in QUARRY for goal in mission.goals}


class MissionsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.camera.update(self.game.world.terrain, 1)
        self.world = self.game.world
        self.town, self.missions = self.world.settlement, self.world.missions

    def clear(self, kg):
        for item in self.town.items[:self.town.scattered]:
            if kg > 0 and not item.gone:
                item.gone, kg = True, kg - item.kg

    def build(self, kind, x, z):
        self.assertIsNone(self.town.build(kind, x, z, 0.))
        self.town.yard.places[-1].done = 999
        return self.town.yard.places[-1]

    def test_texts(self):
        names = [f"mission_{mission.name}" for mission in QUARRY] + [f"later_{name}" for mission in QUARRY for name in mission.later]
        names += [start + goal for goal in GOALS for start in ("goal_", "hint_")] + ["of_" + goal.unit for goal in GOALS.values()]
        for texts in TEXTS.values():
            self.assertLessEqual({*names}, texts.keys())
        self.assertEqual(10, len(QUARRY))
        self.assertEqual(len(GOALS), sum(len(mission.goals) for mission in QUARRY))

    def test_nothing_done_at_first(self):
        self.missions.step()
        self.assertEqual((set(), 0, "cleared"), (self.missions.reached, self.missions.done, self.missions.goal.name))

    def test_first_mission(self):
        self.clear(60)
        self.missions.step()
        self.assertTrue(60 <= self.missions.progress(GOALS["cleared"]) < 100)
        self.clear(60)
        self.town.records["water_found"] = 1
        self.missions.step()
        self.assertEqual(("first_camp", "recover"), (self.missions.news.name, self.missions.current.name))
        self.game.guide.watch(self.missions, self.town, .1)
        self.assertIn("The first camp", self.game.guide.line(translator("en"), self.missions)[0])

    def test_any_order(self):
        """What is done before its mission is shown counts, and is not lost."""
        self.build("craft_shop", 72., 104.)
        self.town.records.update(board=32, pump=1)
        self.missions.step()
        self.assertEqual({"craft_shop", "boards", "pump"}, self.missions.reached)
        self.assertEqual("first_camp", self.missions.current.name)

    def test_work_is_recorded(self):
        shop, area = self.build("craft_shop", 72., 104.), self.build("sorting", 84., 98.)
        shop.held, area.held = {"scrap_wood": 20}, {"mixed_waste": 20}
        shop.order("board")
        chores = Craft(shop, "board"), Sort(area)
        for chore in chores:
            chore.begin()
        for agent, chore in zip(self.town.agents, chores):
            agent.item = chore
            self.town.pick_up(agent)
        self.assertEqual((16, 20), (self.town.records["board"], self.town.records["sorted"]))

    def test_water(self):
        basin = Basin(self.town.terrain, 78., 128.)
        self.town.terrain.basins.append(basin)
        self.assertEqual(0, GOALS["hollow"].measure(self.town))
        basin.build(basin.effort)
        self.assertEqual(1, GOALS["hollow"].measure(self.town))

    def test_nature_goes_back_until_the_mission_is_done(self):
        flourish(self.town)
        self.town.animals.count.update(insects=8, frogs=4, birds=4)
        self.town.reserve.choose(WALLS)
        self.missions.step()
        self.assertIn("life", [mission.name for mission in QUARRY if self.missions.is_done(mission)])
        nature = self.town.nature
        nature.life = type(nature.life)("f", bytes(4 * len(nature.life)))
        nature.version += 1
        self.missions.step()
        self.assertIn("meadow", self.missions.reached)          # done: kept
        self.missions.reached = {"meadow"}
        self.missions.step()
        self.assertNotIn("meadow", self.missions.reached)

    def test_saved(self):
        self.clear(120)
        self.town.records.update(sorted=140, board=16)
        self.town.pipes.brought = 2.5
        self.missions.step()
        saved = json.loads(json.dumps(pack(self.world, self.game.camera)))
        world = unpack(saved, self.game.camera)
        self.assertEqual(({"cleared"}, None), (world.missions.reached, world.missions.news))
        self.assertEqual((140, 16, 2.5), (world.settlement.records["sorted"], world.settlement.records["board"], world.settlement.pipes.brought))
        for name in ("records", "brought", "missions"):         # from before the missions
            del saved[name]
        self.assertEqual({"cleared"}, unpack(saved, self.game.camera).missions.reached)

    def test_hint_after_a_while(self):
        guide = self.game.guide
        guide.watch(self.missions, self.town, 1.)
        self.assertFalse(guide.hinting)
        guide.watch(self.missions, self.town, STUCK)
        self.assertTrue(guide.hinting)
        self.clear(20)
        guide.watch(self.missions, self.town, 1.)
        self.assertFalse(guide.hinting)

    def test_never_reached_too_early(self):
        self.assertEqual("99 / 100 kg", amount(translator("en"), GOALS["cleared"], 99.9))

    def test_window(self):
        self.game.open_page("missions")
        self.assertIs(self.missions, self.game.opened)
        for language in TEXTS:
            for mission in QUARRY:
                self.game.windows["missions"].chosen = mission
                ui = Pointer(1, 1, 757)
                self.assertTrue(self.game.windows["missions"].draw(ui, translator(language), self.game, self.missions, 757 / 600))
        self.game.open_page("missions")
        self.assertIsNone(self.game.opened)

    def test_shown(self):
        for with_places in (False, True):
            for name in GOALS:
                show(self.game, name)
                self.assertTrue(self.game.collecting or self.game.placing or self.game.planting or self.game.chosen or self.game.camera.approach, name)
            if not with_places:
                self.build("craft_shop", 72., 104.)
                self.build("sorting", 84., 98.)


if __name__ == "__main__":
    unittest.main()
