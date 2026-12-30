"""Rain sheets and water tower: what they catch, keep and give, and that no water is made."""
import math
from random import Random
import unittest

import test_water
from test_water import spots
from mendlands.pipes import SPRAY
from mendlands.rainwater import CAUGHT, HOLDS, SHEET, WET
from mendlands.watering import KEEPS
from mendlands.weather import BARREL, CAUGHT as BASIN_RAIN, raining


class RainwaterTest(unittest.TestCase):
    dug, run_ticks, again = (getattr(test_water.WaterTest, name) for name in ("dug", "run_ticks", "again"))

    def setUp(self):
        test_water.WaterTest.setUp(self)
        test_water.WaterTest.buckets(self, 0)
        self.yard, self.barrels = self.town.yard, self.town.watering.barrels
        self.yard.workshops[0].made.update(pipe=60, pump=2)

    def raised(self, kind, places):
        """A place built at the first of these points where it can stand."""
        for x, z in places:
            if self.town.build(kind, x, z, 0.) is None:
                site = self.yard.places[-1]
                site.build(site.plan.effort)
                return site
        self.fail(f"Nowhere for {kind}")

    def around(self, vessel, low, high):
        return [(vessel.x + away / 2 * math.sin(n / 4), vessel.z + away / 2 * math.cos(n / 4)) for away in range(int(2 * low), int(2 * high)) for n in range(25)]

    def tower(self, volume=0.):
        tower = self.raised("water_tower", ((x, z) for x in range(30, 110, 3) for z in range(60, 130, 3)))
        tower.tank.volume = volume
        return tower

    def shower(self):
        """Only the water of a whole shower."""
        start = next(minute for minute in range(0, 9999, 2) if raining(self.town.nature.seed, minute))
        minute = start
        while raining(self.town.nature.seed, minute):
            self.town.minutes = minute
            self.town.soak()
            minute += 2

    def test_barrels(self):
        sheet = self.raised("rain_sheet", self.around(self.barrels, 3, 6))
        self.assertIs(self.barrels, self.town.receiver(sheet.x, sheet.z, sheet.turn))
        self.assertLess(math.dist(sheet.edge, (self.barrels.x, self.barrels.z)), math.dist((sheet.x, sheet.z), (self.barrels.x, self.barrels.z)))
        self.barrels.volume = 0.
        self.shower()
        self.assertAlmostEqual(BARREL + CAUGHT, self.barrels.volume)
        self.assertAlmostEqual(WET * SHEET[0] * SHEET[1], CAUGHT)

    def test_several_around_a_hollow(self):
        basin = self.dug(next(place for place in spots(self.town) if math.dist(place, (50, 79)) > 25), 0.)
        sheets = [self.raised("rain_sheet", self.around(basin, 8, 11.5)) for _ in range(3)]
        self.assertEqual(3, len({(sheet.x, sheet.z) for sheet in sheets}))
        self.shower()
        self.assertAlmostEqual(BASIN_RAIN + 3 * CAUGHT, basin.volume, places=6)

    def test_refused(self):
        self.assertEqual("sheet_far", self.town.build("rain_sheet", 84., 98., 0.))

    def test_built_with_the_first_materials(self):
        """The founders have enough for a sheet before anything else."""
        self.yard.places.pop()
        self.yard.changes += 1
        self.town.open_ground()
        x, z = next(at for at in self.around(self.barrels, 3, 6) if self.town.refuses(self.town.placed("rain_sheet", *at, 0.)) is None)
        self.assertIsNone(self.town.build("rain_sheet", x, z, 0.))
        self.run_ticks(500)
        self.assertTrue(self.yard.places[-1].built)

    def test_tower_filled_by_the_pump(self):
        tower = self.tower()
        self.barrels.volume = .6
        self.assertIsNone(self.town.lay([(50, 79), (tower.x, tower.z)], tower.tank))
        line = self.town.pipes.lines[0]
        self.assertTrue(line.pumped)
        line.done = line.pieces
        self.town.pipes.flow(1.)
        self.assertEqual(0, tower.tank.volume)
        self.town.pipes.pump(line)
        self.assertAlmostEqual(.6, self.barrels.volume + tower.tank.volume)
        self.assertGreater(tower.tank.volume, .2)
        self.barrels.volume = .6
        before = tower.tank.volume
        self.run_ticks(400)
        self.assertGreater(tower.tank.volume, before)

    def test_tower_waters_alone(self):
        tower = self.tower(1.)
        x, z = next((tower.x + 12 * math.sin(a / 5), tower.z + 12 * math.cos(a / 5)) for a in range(32)
                    if self.town.pipes.refusal(self.town.pipes.drawn([(tower.x, tower.z), (tower.x + 12 * math.sin(a / 5), tower.z + 12 * math.cos(a / 5))]), self.town.solids) is None)
        self.assertIsNone(self.town.lay([(tower.x, tower.z), (x, z)]))
        line = self.town.pipes.lines[0]
        self.assertFalse(line.pumped)
        line.done = line.pieces
        spot = next((x + a, z + b) for a in range(-4, 5) for b in range(-4, 5) if self.town.sow("birch", x + a, z + b) is None)
        self.town.spots.clear()
        self.town.nature.plant("birch", *spot, Random(1), wet=0.)
        plant = self.town.plants[-1]
        self.town.pipes.flow(.1)
        self.assertLess(math.dist(spot, (x, z)), SPRAY)
        self.assertEqual(KEEPS, plant.wet)
        self.assertLess(tower.tank.volume, 1.)

    def test_bucket_and_fall_to_the_barrels(self):
        tower = self.tower(HOLDS)
        self.assertIn(tower.tank, self.town.watering.sources)
        self.assertIsNotNone(self.town.watering.shore(tower.tank))
        self.barrels.volume = 0.
        self.assertIsNone(self.town.lay([(tower.x, tower.z), (50, 79)], self.barrels))
        line = self.town.pipes.lines[0]
        if not line.pumped:
            line.done = line.pieces
            self.town.pipes.flow(1.)
            self.assertAlmostEqual(.6, self.barrels.volume)
            self.assertAlmostEqual(HOLDS - .6, tower.tank.volume)

    def test_saved(self):
        tower = self.tower(1.25)
        self.raised("rain_sheet", self.around(self.barrels, 3, 6))
        self.assertIsNone(self.town.lay([(50, 79), (tower.x, tower.z)], tower.tank))
        other = self.again().settlement
        self.assertEqual([1.25], [tank.volume for tank in other.yard.tanks])
        self.assertIs(other.yard.tanks[0], other.pipes.lines[0].end)
        self.assertIs(other.watering.barrels, other.receiver(other.yard.sheets[0].x, other.yard.sheets[0].z, other.yard.sheets[0].turn))


if __name__ == "__main__":
    unittest.main()
