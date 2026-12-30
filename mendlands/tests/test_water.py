"""Water: hollows dug with the spade, showers, buckets, and what they change for the plants."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import weather
from mendlands.basins import EFFORT, SHAPE, Basin, refusal
from mendlands.camera import Camera
from mendlands.model import World
from mendlands.pond import depth, flooded_cells, moisture
from mendlands.record import pack, unpack
from mendlands.watering import BARRELS, BUCKET
from mendlands.workshop import new_place


def spots(town):
    """Places where a basin can be dug, the nearest to the camp first."""
    around = sorted(((x, z) for x in range(20, 200, 6) for z in range(20, 200, 6)), key=lambda place: math.dist(place, (66, 98)))
    return [place for place in around if refusal(town, *place) is None]


class WaterTest(unittest.TestCase):
    def setUp(self):
        self.world, self.camera = World(), Camera(66, 98)
        self.camera.update(self.world.terrain, 1)
        self.town, self.terrain = self.world.settlement, self.world.terrain

    def run_ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.step(world.clock.minutes)

    def again(self):
        return unpack(json.loads(json.dumps(pack(self.world, self.camera))), Camera(0, 0))

    def dug(self, place, volume=0.):
        basin = Basin(self.terrain, *place)
        self.terrain.basins.append(basin)
        basin.build(EFFORT)
        basin.pour(volume)
        self.town.nature.dig(basin)
        self.town.open_ground()
        return basin

    def buckets(self, count):
        shop = new_place("craft_shop", 72., 104., math.pi)
        shop.done = shop.plan.effort
        shop.made["bucket"] = count
        self.town.yard.add(shop)
        self.town.open_ground()

    def test_no_ground_lost(self):
        self.assertAlmostEqual(0, sum(SHAPE.values()))
        before = sum(self.terrain.heights)
        basin = self.dug(spots(self.town)[0])
        self.assertAlmostEqual(before, sum(self.terrain.heights), places=1)
        self.assertGreater(basin.most, 5)

    def test_many_places(self):
        self.assertGreater(len(spots(self.town)), 60)

    def test_level_follows_volume(self):
        basin = self.dug(spots(self.town)[0])
        self.assertEqual(-math.inf, basin.level)
        self.assertLess(depth(self.terrain, basin.x, basin.z), 0)
        levels = []
        for _ in range(12):
            basin.pour(3)
            levels.append(basin.level)
        self.assertEqual(sorted(levels), levels)
        self.assertEqual(basin.most, basin.volume)
        self.assertLessEqual(basin.level, basin.brim + .02)
        self.assertTrue(flooded_cells(self.terrain))
        self.assertEqual(1, moisture(self.terrain, basin.x + 3, basin.z))
        self.assertEqual(0, moisture(self.terrain, basin.x + 40, basin.z))
        basin.pour(-100)
        self.assertEqual((0, -math.inf), (basin.volume, basin.level))

    def test_dug_by_the_inhabitants(self):
        place = spots(self.town)[0]
        self.assertIsNone(self.town.dig(*place))
        self.assertEqual("taken", self.town.dig(*place))
        basin = self.terrain.basins[0]
        self.run_ticks(330)
        other = self.again()
        self.assertGreater(basin.done, 0)
        for world in (self.world, other):
            self.run_ticks(900, world)
        self.assertTrue(basin.dug)
        self.assertEqual(0, basin.under_way)
        self.assertGreater(basin.volume, 1)         # it rained on the second day
        twin = other.settlement.terrain.basins[0]
        self.assertEqual((basin.done, basin.volume, basin.level), (twin.done, twin.volume, twin.level))
        self.assertEqual(self.terrain.bare, other.terrain.bare)
        self.assertEqual([(a.x, a.z, a.state) for a in self.town.agents], [(a.x, a.z, a.state) for a in other.settlement.agents])

    def test_order_taken_back(self):
        place = spots(self.town)[0]
        self.town.dig(*place)
        self.town.stop_digging(*place)
        self.assertEqual([], self.terrain.basins)
        self.town.dig(*place)
        while self.terrain.basins[0].stage < 2:
            self.run_ticks(1)
        self.town.stop_digging(*place)
        self.run_ticks(300)
        self.assertTrue(self.terrain.basins[0].dug)
        self.assertEqual(2, self.terrain.basins[0].stage)

    def test_nothing_planted_in_it(self):
        basin = self.dug(spots(self.town)[0])
        self.assertEqual("in_basin", self.town.sow("oak", basin.x, basin.z))
        self.assertEqual("taken", self.town.refuses(new_place("storage", basin.x, basin.z, 0.)))

    def test_showers(self):
        days = [weather.shower(self.world.scene.seed, day) for day in range(400)]
        self.assertIsNotNone(days[weather.FIRST])
        self.assertLess(abs(sum(day is not None for day in days) / 400 - weather.CHANCE), .1)

    def test_buckets(self):
        """Young plants are watered from the barrels, and grow faster than those which only have the showers."""
        far = [place for place in spots(self.town) if 25 < math.dist(place, (50, 79)) < 70 and math.dist(place, (72, 104)) > 14][:2]
        dry = World()
        for world in (self.world, dry):
            for place in far:
                self.assertIsNone(world.settlement.sow("oak", *place))
        self.buckets(1)
        walking = False
        for _ in range(3 * 720):
            self.run_ticks(1)
            self.assertLessEqual(len(self.town.watering.targets), 1)
            if not walking and self.town.watering.targets:
                walking = True
                self.assertEqual(1, len(self.again().settlement.watering.targets))
        self.run_ticks(3 * 720, dry)
        self.assertTrue(walking)
        ours, theirs = ([plant for plant in world.settlement.plants if plant.kind == "oak"] for world in (self.world, dry))
        self.assertEqual(2, len(ours))
        self.assertGreater(sum(p.age for p in ours), 1.15 * sum(p.age for p in theirs))

    def test_water_counted(self):
        barrels = self.town.watering.barrels
        self.assertEqual(BARRELS, barrels.volume)
        self.town.sow("oak", *spots(self.town)[4])
        self.buckets(1)
        while not (self.town.watering.targets and any(getattr(agent.item, "full", False) for agent in self.town.agents)):
            self.run_ticks(1)
        self.assertAlmostEqual(BARRELS - BUCKET, barrels.volume)
        self.town.release(next(agent for agent in self.town.agents if getattr(agent.item, "full", False)))
        self.assertAlmostEqual(BARRELS, barrels.volume)

    def test_older_games(self):
        saved = pack(self.world, self.camera)
        for name in ("basins", "barrels"):
            del saved[name]
        saved["plants"] = [["oak", 0, 90., 110., 1., 0., 2.]]
        other = unpack(json.loads(json.dumps(saved)), Camera(0, 0)).settlement
        self.assertEqual(BARRELS, other.watering.barrels.volume)
        self.assertEqual(-1, other.plants[-1].wet)


if __name__ == "__main__":
    unittest.main()
