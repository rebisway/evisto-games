"""Waste, depot and inhabitants: nothing is lost, nobody goes through a wall."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.debris import Item
from mendlands.agents import CARRY, WALK
from mendlands.camp import closed_cells
from mendlands.land import here
from mendlands.model import World
from mendlands.navigation import STEEP
from mendlands.stock import Stock

TOTAL = 1800 + 54


class SettlementTest(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.town = self.world.settlement

    def total(self):
        """kg of the first waste: what came down from the ruins and the dead trees does not count."""
        fallen = sum(self.town.whole) - sum(self.town.holding)
        return self.town.left + self.town.carried + self.town.depot.total - fallen

    def hours(self, count):
        """Let time pass, watching the rules at every tick."""
        town = self.town
        for _ in range(int(count * 30)):
            places = [(a.x, a.z) for a in town.agents]
            town.step(town.minutes + 2)
            self.assertEqual(self.total(), TOTAL)
            self.assertLessEqual(town.depot.total + town.depot.coming, town.depot.capacity)
            charge = [a.item.id for a in town.agents if isinstance(a.item, Item)]
            self.assertEqual(len(charge), len(set(charge)))
            tools = [a.tool for a in town.agents if a.tool]
            self.assertEqual(len(tools), len(set(tools)))
            self.assertEqual(sorted(tools), sorted(t for t, owner in town.tools.items() if owner is not None))
            self.assertEqual(town.depot.coming, town.carried + sum(a.item.kg for a in town.agents if isinstance(a.item, Item) and a.item.loose))
            for agent, place in zip(town.agents, places):
                self.assertLessEqual(math.dist((agent.x, agent.z), place), WALK + 1e-6)
                self.assertLessEqual(agent.carried, CARRY)

    def test_waste_of_the_scenario(self):
        kinds = {}
        for item in filter(lambda item: item.loose, self.town.items):
            kinds[item.kind] = kinds.get(item.kind, 0) + item.kg
            self.assertLessEqual(item.kg, CARRY)
        self.assertEqual(kinds, {"mixed_waste": 1380, "scrap_wood": 200, "scrap_metal": 220})
        self.assertEqual([(i.x, i.kg) for i in World().settlement.items], [(i.x, i.kg) for i in self.town.items])

    def test_nothing_is_done_without_an_order(self):
        self.hours(5)
        self.assertEqual(self.town.left, 1800)
        self.assertEqual({a.state for a in self.town.agents}, {"rest"})

    def test_first_hundred_kilograms(self):
        self.town.brush((80, 100), (100, 140), 14)
        self.assertGreater(sum(i.kg for i in self.town.items if i.marked), 100)
        self.hours(9)
        self.assertGreater(self.town.depot.total, 54 + 100)

    def test_full_depot(self):
        self.town.brush((0, 0), (512, 512), 999)
        self.hours(72)
        self.assertEqual(self.town.hour, 8 % 24)
        self.hours(1)
        self.assertEqual(self.town.reason, "full")
        self.assertLess(self.town.depot.room, 4)
        self.assertEqual({a.tool for a in self.town.agents}, {None})

    def test_evening(self):
        self.town.brush((0, 0), (512, 512), 999)
        self.hours(10)
        self.assertLessEqual({a.state for a in self.town.agents}, {"rest", "home"})     # the furthest dead trees are an hour away
        self.assertEqual(self.town.reason, "after_hours")
        self.assertEqual(self.town.depot.coming, 0)

    def test_order_taken_back(self):
        self.town.brush((80, 100), (100, 140), 14)
        self.hours(.5)
        self.town.brush((0, 0), (512, 512), 999, wanted=False)
        self.assertFalse(any(i.marked or i.agent is not None for i in self.town.items))
        self.hours(2)
        self.assertEqual({a.state for a in self.town.agents}, {"rest"})
        self.assertEqual(self.town.depot.coming, 0)

    def test_ways_avoid_walls_and_buildings(self):
        paths, terrain = self.town.paths, self.world.terrain
        shut = closed_cells(terrain)
        for item in [item for item in self.town.items if item.loose][::9]:
            route = paths.route(here.HOME, (item.x, item.z))
            for k in range(int(route.length)):
                cell = terrain.cell(*route.at(k)[:2])
                self.assertLess(terrain.slope(cell), STEEP)
                self.assertNotIn(cell, shut)

    def test_new_wall_on_the_way(self):
        item = max((i for i in self.town.items if i.x < 150), key=lambda i: i.z)
        self.town.mark(item)
        self.hours(.4)
        terrain = self.world.terrain
        walker = next(a for a in self.town.agents if a.item)
        x, z = (round(v / 2) for v in (item.x, item.z))
        for j in range(z - 4, z + 5):
            for i in range(x - 4, x + 5):
                if max(abs(i - x), abs(j - z)) == 4:
                    terrain.raise_corner(i, j, 9)
        self.hours(.1)
        self.assertIsNone(walker.item)
        self.assertEqual(self.town.reason, "no_way")
        self.hours(3)
        self.assertFalse(item.gone)

    def test_room_is_kept(self):
        stock = Stock(30, {"gravel": 12})
        stock.expect("scrap_wood", 10)
        with self.assertRaises(ValueError):
            stock.expect("gravel", 9)
        stock.receive({"scrap_wood": 10})
        self.assertEqual((stock.total, stock.room, stock.coming), (22, 8, 0))


if __name__ == "__main__":
    unittest.main()
