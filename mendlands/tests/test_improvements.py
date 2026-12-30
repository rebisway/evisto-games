"""Learning by doing, and better buildings: conditions, works, effects, and a saved game which goes on the same."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.chores import Sort
from mendlands.game import Game
from mendlands.improvements import IMPROVEMENTS
from mendlands.knowledge import KNOWLEDGE, LATER
from mendlands.place_view import BETTER, looks
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe
from test_windows import Pointer

SPOTS = {"storage": (84., 98.), "craft_shop": (72., 104.), "sorting": (84., 108.), "shelter": (60., 120.), "water_tower": (40., 96.)}


class ImprovementsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        for item in self.town.items:        # nothing in the way, nothing else to do
            item.gone |= item.ruin is None

    def place(self, kind):
        self.assertIsNone(self.town.build(kind, *SPOTS[kind], math.pi), kind)
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        return place

    def tick(self, world=None):
        world = world or self.world
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)
        world.missions.step()

    def know(self):
        self.town.learned.known = {knowledge.name for knowledge in KNOWLEDGE}

    def finish(self, place):
        self.assertIsNone(self.town.improve(place))
        works = self.town.works_on(place)
        works.build(works.plan.effort)

    def test_names(self):
        for texts in TEXTS.values():
            self.assertLessEqual({"know_" + name for name in (*LATER, *(knowledge.name for knowledge in KNOWLEDGE))}, texts.keys())
            self.assertLessEqual({"learn_" + goal.name for knowledge in KNOWLEDGE for goal in knowledge.goals}, texts.keys())
            self.assertLessEqual({"better_" + kind for kind in IMPROVEMENTS}, texts.keys())
        self.assertEqual(IMPROVEMENTS.keys(), BETTER.keys())
        self.assertEqual({*IMPROVEMENTS}, {kind for knowledge in KNOWLEDGE for kind in knowledge.opens})

    def test_learned_by_doing(self):
        learned = self.town.learned
        learned.step()
        self.assertEqual(set(), learned.known)
        shop = self.place("craft_shop")
        learned.step()
        self.assertEqual(set(), learned.known)
        self.town.records["sorted"] = 20
        learned.step()
        self.assertEqual(({"crafts"}, "crafts"), (learned.known, learned.news))
        self.game.guide.watch(self.world.missions, self.town, .1)
        self.assertIn("Artisanat", self.game.guide.line(translator("fr"), self.world.missions)[0])
        self.assertEqual("not_known", self.town.improve(self.town.depot) and self.town.improve(self.place("storage")))
        learned.step()
        self.assertIn("building", learned.known)
        self.place("shelter")
        self.assertIsNone(self.town.improve(shop))
        self.assertEqual("not_improvable", self.town.improve(shop))         # already under way

    def test_effects(self):
        self.know()
        places = {kind: self.place(kind) for kind in SPOTS}
        before = self.town.arrivals.beds
        for place in places.values():
            self.finish(place)
            self.assertTrue(place.improved)
            self.assertIsNone(self.town.works_on(place))
        self.assertEqual((4000, 4., before + 3), (places["storage"].capacity, places["water_tower"].tank.holds, self.town.arrivals.beds))
        self.assertEqual(places["shelter"].front, self.town.arrivals.bed(8)[:2])

    def test_faster(self):
        """The same lot takes less time on an improved area, whoever sorts it."""
        self.know()
        area, agent, ticks = self.place("sorting"), self.town.agents[0], []
        for improved in (False, True):
            if improved:
                self.finish(area)
            area.held = {"mixed_waste": 40}
            chore = Sort(area, 40)
            chore.begin()
            agent.item, agent.state, agent.route, agent.done, agent.tool = chore, "work", None, 0., None
            count = 0
            while agent.item is chore:
                self.town.act(agent)
                count += 1
            ticks.append(count)
        self.assertAlmostEqual(1.75, ticks[0] / ticks[1], delta=.15)

    def test_built_by_the_people(self):
        """They make the boards, bring everything and build, while the place is used; a game saved meanwhile goes on the same."""
        self.know()
        shop, store = self.place("craft_shop"), self.place("storage")
        store.held = {"scrap_wood": 120, "scrap_metal": 60, "gravel": 100}
        self.town.open_ground()
        self.assertIsNone(self.town.improve(store))
        self.assertEqual(["board", "board"], shop.orders)
        works, again = self.town.works_on(store), None
        for _ in range(3000):
            self.tick()
            if again:
                self.tick(again)
            elif works.done:
                again = unpack(json.loads(json.dumps(pack(self.world, self.camera))), self.camera)
            if store.improved:
                break
        self.assertTrue(store.improved)
        self.assertGreaterEqual(store.held["gravel"], 100)      # its own goods are not used
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(again, self.camera)))
        self.assertTrue(again.settlement.yard.places[2].improved)

    def test_given_up(self):
        self.know()
        store = self.place("storage")
        self.town.improve(store)
        works = self.town.works_on(store)
        works.held = {"scrap_metal": 16}
        left = self.town.left
        self.town.give_up(works)
        self.assertEqual((None, left + 16, False), (self.town.works_on(store), self.town.left, store.improved))
        self.assertIsNone(self.town.improve(store))

    def test_saved(self):
        self.know()
        shelter = self.place("shelter")
        self.finish(shelter)
        while len(self.town.agents) < 9:
            self.town.arrivals.enter(0)
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        again = unpack(saved, self.camera).settlement
        self.assertEqual((9, 9, 3), (len(again.agents), again.arrivals.beds, len(again.learned.known)))
        del saved["knowledge"]                                  # a game from before
        self.assertEqual(set(), unpack(saved, self.camera).settlement.learned.known)
        saved["places"][1][1] = 0                               # the depot cannot be improved
        self.assertRaises(ValueError, unpack, saved, self.camera)

    def test_drawn_and_told(self):
        self.know()
        for kind in SPOTS:
            place = self.place(kind)
            self.town.improve(place)
            works, number = self.town.works_on(place), self.town.yard.places.index(place)
            self.assertEqual([], looks(works))
            for language in TEXTS:
                describe(translator(language), self.town, ("place", number))
            works.held = {}
            works.build(works.plan.effort)
            self.assertEqual(1., looks(works)[0][2])
            self.assertIn("improved", describe(translator("en"), self.town, ("place", number)))

    def test_window(self):
        for known in (False, True):
            if known:
                self.know()
                self.place("storage")
            for language in TEXTS:
                self.game.chosen = None
                self.game.open_page("knowledge")
                self.assertIs(self.town.learned, self.game.opened)
                self.assertTrue(self.game.windows["knowledge"].draw(Pointer(1, 1, 757), translator(language), self.game, self.town.learned, 757 / 600))
        self.game.open_page("knowledge")
        self.assertIsNone(self.game.opened)


if __name__ == "__main__":
    unittest.main()
