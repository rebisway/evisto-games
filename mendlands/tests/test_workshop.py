"""The workshop: orders, boards, wheelbarrows, and nothing lost on the way."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.agents import BARROW, CARRY
from mendlands.camera import Camera
from mendlands.model import World
from mendlands.places import PLANS
from mendlands.record import pack, unpack
from mendlands.workshop import LONGEST, RECIPES, Workshop

BARROW_KG = sum(RECIPES["wheelbarrow"].inputs.values())


class WorkshopTest(unittest.TestCase):
    def setUp(self):
        self.world, self.camera = World(), Camera(66, 98)
        self.camera.update(self.world.terrain, 1)
        self.town, self.yard = self.world.settlement, self.world.settlement.yard
        self.assertIsNone(self.town.build("storage", 84., 98., math.pi))
        self.assertIsNone(self.town.build("craft_shop", 72., 104., math.pi))
        self.store, self.shop = self.yard.places[1:]
        for place in (self.store, self.shop):
            place.done = place.plan.effort
        self.store.held = {"scrap_wood": 90, "scrap_metal": 30, "scrap_rubber": 6}
        self.weight = self.total()

    def total(self):
        return self.town.left + self.town.carried + self.yard.total + BARROW_KG * self.yard.barrows

    def run_ticks(self, count):
        heaviest = 0
        for _ in range(count):
            self.world.clock.tick += 1
            self.town.step(self.world.clock.minutes)
            self.assertEqual(self.weight, self.total())
            self.assertGreaterEqual(self.town.barrows_left, 0)
            for agent in self.town.agents:
                self.assertLessEqual(agent.carried, BARROW if agent.barrow else CARRY)
                heaviest = max(heaviest, agent.carried)
            for kind in {*self.shop.held, *self.shop.awaited, *self.shop.promised}:
                self.assertGreaterEqual(self.shop.free(kind), 0)
                self.assertGreaterEqual(self.shop.awaited.get(kind, 0), 0)
        return heaviest

    def test_recipes(self):
        for recipe in RECIPES.values():
            if not recipe.tool:
                self.assertEqual(sum(recipe.inputs.values()), sum(recipe.outputs.values()) + recipe.burnt)

    def test_boards(self):
        self.assertTrue(self.yard.order(self.shop, "board"))
        self.run_ticks(200)
        self.assertEqual([], self.shop.orders)
        self.assertEqual(16, sum(place.held.get("board", 0) for place in self.yard.places))
        self.assertEqual({}, self.shop.held)        # stored once nothing else is to be done

    def test_wheelbarrow_brings_its_boards(self):
        self.assertTrue(self.yard.order(self.shop, "wheelbarrow"))
        self.assertEqual(["board", "wheelbarrow"], self.shop.orders)
        self.run_ticks(260)
        self.assertEqual(1, self.yard.barrows)
        self.yard.order(self.shop, "wheelbarrow")
        self.assertEqual(["board", "wheelbarrow"], self.shop.orders)       # 4 kg of boards are not enough
        self.run_ticks(720)
        self.assertEqual(2, self.yard.barrows)
        self.town.brush((92, 122), (92, 122), 18)
        self.assertGreater(self.run_ticks(600), CARRY)
        self.run_ticks(400)
        self.assertFalse(any(agent.barrow for agent in self.town.agents))

    def test_orders(self):
        for _ in range(LONGEST):
            self.assertTrue(self.yard.order(self.shop, "board"))
        self.assertFalse(self.yard.order(self.shop, "board"))
        self.run_ticks(60)
        for _ in range(LONGEST):
            self.shop.cancel("board")
        self.assertLessEqual(len(self.shop.orders), 1)
        self.run_ticks(300)
        self.assertEqual([], self.shop.orders)
        self.assertEqual({}, self.shop.held)

    def test_lacking(self):
        del self.store.held["scrap_rubber"]
        self.weight = self.total()
        self.yard.order(self.shop, "wheelbarrow")
        self.run_ticks(230)
        self.assertEqual(["wheelbarrow"], self.shop.orders)
        self.assertEqual(["scrap_rubber"], self.shop.wanted)
        self.assertEqual("wanting", self.town.reason)

    def test_goes_on_the_same(self):
        for name in ("wheelbarrow", "board"):
            self.yard.order(self.shop, name)
        self.town.brush((92, 122), (92, 122), 18)
        chores, pushed = set(), False
        for _ in range(40):
            self.run_ticks(23)
            chores |= {type(agent.item).__name__ for agent in self.town.agents}
            pushed |= any(agent.barrow for agent in self.town.agents)
            other = unpack(json.loads(json.dumps(pack(self.world, self.camera))), Camera(0, 0))
            self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))
        self.assertIn("Craft", chores)
        self.assertTrue(pushed)
        for _ in range(300):
            other.clock.tick += 1
            other.settlement.step(other.clock.minutes)
        self.run_ticks(300)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))

    def test_every_plan_has_a_place(self):
        self.assertIsInstance(self.shop, Workshop)
        self.assertIn("craft_shop", PLANS)


if __name__ == "__main__":
    unittest.main()
