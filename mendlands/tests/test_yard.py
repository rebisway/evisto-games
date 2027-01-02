"""Building, carrying and sorting: every kilogram is somewhere, and a saved game goes on the same."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.agents import CARRY
from mendlands.camera import Camera
from mendlands.land import here
from mendlands.land import enter
from mendlands.model import World
from mendlands.places import LOT, PLANS, SORTED, Place
from mendlands.record import pack, unpack

TOTAL = 1800 + 54
STORAGE, SORTING = (84., 98.), (72., 104.)


class YardTest(unittest.TestCase):
    def setUp(self):
        self.world, self.camera = World(), Camera(66, 98)
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement

    def total(self, town):
        used = sum(sum(place.plan.cost.values()) for place in town.yard.places if place.built)
        return town.left + town.carried + town.yard.total + used

    def run_ticks(self, count):
        town = self.town
        for _ in range(count):
            self.world.clock.tick += 1
            town.step(self.world.clock.minutes)
            self.assertEqual(TOTAL, self.total(town))
            for place in town.yard.places:
                self.assertLessEqual(place.total + place.coming, place.capacity)
                for kind in {*place.held, *place.awaited, *place.promised}:
                    self.assertGreaterEqual(place.free(kind), 0)
                    self.assertGreaterEqual(place.awaited.get(kind, 0), 0)
            for agent in town.agents:
                self.assertLessEqual(agent.carried, CARRY)

    def build(self, kind, at, turn=math.pi):
        self.assertIsNone(self.town.build(kind, *at, turn))
        return self.town.yard.places[-1]

    def test_storage_opens_the_collection(self):
        """The depot is soon full: the storage area takes the rest."""
        place = self.build("storage", STORAGE)
        self.run_ticks(180)
        self.assertTrue(place.built)
        self.assertEqual({}, place.held)
        self.town.brush((92, 122), (92, 122), 18)
        self.run_ticks(720)
        self.assertGreater(place.total, 100)
        self.run_ticks(300)         # until the night
        self.assertEqual({None}, {agent.tool for agent in self.town.agents})

    def test_sorting(self):
        self.build("storage", STORAGE)
        area = self.build("sorting", SORTING)
        self.town.brush((92, 122), (92, 122), 18)
        self.run_ticks(720 * 4)
        self.assertTrue(area.built)
        mixed = sum(place.held.get("mixed_waste", 0) for place in self.town.yard.places)
        self.assertEqual(0, mixed)
        glass = sum(place.held.get("scrap_glass", 0) for place in self.town.yard.places)
        self.assertGreater(glass, 5)
        residue = sum(place.held.get("inert_residue", 0) for place in self.town.yard.places)
        self.assertLess(residue, glass)

    def test_lots(self):
        for kg in range(1, LOT + 1):
            place = Place("sorting", 0, 0, held={"mixed_waste": kg}, done=PLANS["sorting"].effort)
            place.promise("mixed_waste", kg)
            place.sort(kg)
            self.assertEqual(kg, place.total)
        self.assertEqual(SORTED, place.held)

    def test_order_taken_back(self):
        for ticks in range(5, 200, 9):
            self.setUp()
            site = self.build("sorting", SORTING)
            self.run_ticks(ticks)
            if site.built:
                break
            self.town.give_up(site)
            self.assertEqual(1, len(self.town.yard.places))
            self.run_ticks(300)
            self.assertEqual(0, self.town.carried)
            self.assertLess(self.town.paths.far(SORTING), math.inf)

    def test_missing_materials(self):
        """Two sites ask for more wood than there is: what is collected goes there."""
        self.build("storage", STORAGE)
        self.build("sorting", SORTING)
        self.run_ticks(200)
        self.assertEqual("wanting", self.town.reason)
        for item in self.town.items[:]:
            if item.loose and item.kind != "mixed_waste" and math.dist((item.x, item.z), (92, 122)) < 90:
                self.town.mark(item)
        self.run_ticks(1400)
        self.assertEqual([], self.town.yard.sites)

    def test_refusals(self):
        town = self.town
        self.assertEqual("taken", town.build("storage", *here.HOME, 0))
        self.assertEqual("outside", town.build("storage", 3, 3, 0))
        self.assertEqual("hollow", town.build("storage", *here.POND, 0))
        item = next(item for item in town.items if item.loose)
        self.assertIn(town.build("storage", item.x, item.z, 0), ("waste_there", "steep_place", "taken"))
        self.build("storage", STORAGE)
        self.assertEqual("taken", town.build("storage", *STORAGE, 0))

    def test_goes_on_the_same(self):
        self.build("storage", STORAGE)
        self.build("sorting", SORTING)
        self.town.brush((92, 122), (92, 122), 18)
        chores = set()
        for _ in range(110):        # often enough for the short hauls to be seen too
            self.run_ticks(13)
            chores |= {type(agent.item).__name__ for agent in self.town.agents}
            other = unpack(json.loads(json.dumps(pack(self.world, self.camera))), Camera(0, 0))
            self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))
            for one, two in zip(self.town.yard.places, other.settlement.yard.places):
                self.assertEqual((one.coming, one.under_way, one.busy, sum(one.promised.values())),
                                 (two.coming, two.under_way, two.busy, sum(two.promised.values())))
        self.assertLessEqual({"Haul", "Build", "Sort", "Item"}, chores)
        for _ in range(400):
            other.clock.tick += 1
            other.settlement.step(other.clock.minutes)
        self.run_ticks(400)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))

    def test_doors_stay_open(self):
        """Two places back to back never close the door of one of them, nor does a place its own: the whole camp would wait there."""
        world = World("works")
        self.addCleanup(enter, "quarry")
        town, found = world.settlement, set()
        self.assertIsNone(town.build("craft_shop", 166., 258., math.pi))
        for kind in ("garden", "shelter"):
            for z in range(262, 270):
                for x in (164, 165, 166):
                    place = town.placed(kind, float(x), float(z), math.pi)
                    refused = town.refuses(place)
                    found.add(refused)
                    if refused:
                        continue
                    town.yard.places.append(place)
                    town.open_ground()
                    self.assertTrue(all(town.paths.far(other.front) < math.inf for other in town.yard.places), (kind, x, z))
                    town.yard.places.pop()
                    town.open_ground()
        self.assertLessEqual({None, "walled"}, found)


if __name__ == "__main__":
    unittest.main()
