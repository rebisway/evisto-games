"""The balance of the first days: alerts, help from the region, order of work, next filter, guided beginning."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.chores import Dig, Till
from mendlands.game import Game
from mendlands.meals import ALERT, HOURS
from mendlands.opening import STEPS
from mendlands.priorities import FAMILIES
from mendlands.record import pack, unpack
from mendlands.relief import BRINGS, MOST
from mendlands.texts import TEXTS, translator
from test_windows import Pointer

DAY = 720


class BalanceTest(unittest.TestCase):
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

    def again(self, state=None):
        return unpack(json.loads(json.dumps(state or pack(self.world, self.camera))), self.camera)

    def place(self, kind, x, z):
        self.assertIsNone(self.town.build(kind, x, z, math.pi))
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        return place

    # --- food

    def test_told_before_the_end(self):
        """The player is told about three days before the last meal, and help comes in time: nobody is hungry."""
        told = None
        for n in range(30 * DAY):
            self.town.drinking.cask = .3
            self.ticks(1)
            if told is None and self.town.reason == "hungry_soon":
                told = self.world.clock.minutes
                self.assertAlmostEqual(ALERT, self.town.meals.portions / self.town.meals.day, delta=.4)
            if self.town.relief.sent == MOST and not self.town.relief.coming:
                break
            self.assertEqual([0, 0, 0], [agent.hunger for agent in self.town.agents])
        self.assertIsNotNone(told)
        self.assertEqual(MOST, self.town.relief.sent)
        self.assertGreater(self.world.clock.minutes, 15 * 1440)

    def test_help_is_limited(self):
        self.town.meals.portions = 0
        self.assertTrue(self.town.relief.ask())
        self.assertFalse(self.town.relief.ask())        # one at a time
        self.ticks(DAY + 60)
        self.assertGreater(self.town.meals.portions, (BRINGS - 1) * len(HOURS) * 3)
        self.town.relief.sent = MOST
        self.assertFalse(self.town.relief.ask())

    def test_help_saved_on_its_way(self):
        self.town.meals.portions = 5.
        self.ticks(DAY + 5)             # eight o'clock: somebody is on the road
        self.assertTrue(self.town.relief.visitor.here)
        other = self.again()
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(self.town.meals.portions, other.settlement.meals.portions)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))

    # --- order of work

    def test_order_of_work(self):
        self.town.depot.held.update(organic_waste=6)
        self.assertIsNone(self.town.dig(110., 75.) and self.town.dig(60., 140.))
        self.assertIsNone(self.town.build("garden", 84., 98., math.pi))
        site = self.town.yard.places[-1]
        site.held.update(site.plan.cost)
        agent = self.town.agents[0]
        self.assertIsInstance(self.town.first_work(agent, True)[0], Dig)
        self.assertTrue(self.town.priorities.move("food", -1))
        self.assertIsInstance(self.town.first_work(agent, True)[0], Till)
        self.assertFalse(self.town.priorities.move("food", -1))
        self.assertEqual("food", self.again().settlement.priorities.order[0])

    def test_window(self):
        self.game.open_page("priorities")
        window = self.game.windows["priorities"]
        for tr in (translator("en"), translator("fr")):
            ui = Pointer(0, 0, 750)
            self.assertTrue(window.draw(ui, tr, self.game, self.game.opened, 1.25))
            self.assertEqual([tr("work_" + name) for name in FAMILIES], [text[3:] for text in ui.texts if text[1:3] == ". "])
        window.down = False
        window.draw(Pointer(565, 130, 750), translator("en"), self.game, self.game.opened, 1.25)
        self.assertEqual(["food", "water"], self.town.priorities.order[:2])

    # --- water

    def test_next_filter(self):
        """A camp which has had a filter has the next one made in time."""
        shop, drinking = self.place("craft_shop", 84., 98.), self.town.drinking
        shop.made["filter"] = 1
        drinking.media, self.town.agents[0].thirst = .305, 0.
        self.assertTrue(drinking.short(3) is False)
        self.ticks(60)
        self.assertIn("filter", shop.orders)
        self.assertFalse(drinking.short(3))
        shop.orders.clear()
        self.assertTrue(drinking.short(3))

    def test_worn_filter(self):
        """What is left of it can be picked up."""
        shop, drinking = self.place("craft_shop", 84., 98.), self.town.drinking
        shop.made["filter"], drinking.media, drinking.cask = 1, .004, 0.
        before = len(self.town.items)
        self.ticks(60)
        left = self.town.items[before:]
        self.assertEqual({"scrap_metal", "inert_residue"}, {item.kind for item in left})
        self.assertTrue(all(item.gone or self.town.paths.far((item.x, item.z)) < math.inf for item in left))

    # --- beginning

    def test_opening(self):
        for item in self.town.items:
            item.gone = False
        opening = self.world.opening
        opening.watch(self.game)
        self.assertEqual("look", opening.current.name)
        self.camera.x += 20
        opening.watch(self.game)
        self.assertEqual("collect", opening.current.name)
        self.assertEqual(("collect",), opening.lights(self.game))
        self.town.brush((85, 105), (85, 105), 60)
        opening.watch(self.game)
        self.assertEqual("speed", opening.current.name)
        self.assertEqual("speed", self.again().opening.current.name)
        for item in self.town.items[:self.town.scattered]:
            item.gone = True
        self.place("sorting", 84., 98.)
        self.assertIsNone(self.town.build("craft_shop", 62., 74., math.pi))
        opening.watch(self.game)
        self.game.open_page("priorities")
        opening.watch(self.game)
        self.assertEqual("filter", opening.current.name)
        self.assertTrue(opening.waits(self.game))
        opening.leave()
        self.assertIsNone(opening.current)

    def test_texts(self):
        for language in ("en", "fr"):
            for step in STEPS:
                self.assertLess(len(TEXTS[language]["open_" + step.name]), 118)

    def test_older_game(self):
        """A game from before all this goes on without the lessons, in the usual order."""
        saved = pack(self.world, self.camera)
        for name in ("help", "priorities", "opening"):
            del saved[name]
        world = self.again(saved)
        self.assertIsNone(world.opening.current)
        self.assertEqual(list(FAMILIES), world.settlement.priorities.order)


if __name__ == "__main__":
    unittest.main()
