"""Nature: a desert at first, seeds planted by the inhabitants, a forest which goes on by itself, and models to draw it."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import Camera
from mendlands.flora import CLIMATES
from mendlands.land import here
from mendlands.model import World
from mendlands.models_nature import ORANGE
from mendlands.nature import TILE, flourish
from mendlands.nature_view import COVERS, TREES, clumps, corners, surface
from mendlands.plants import DAYS, KINDS, ROCKS, trunks
from mendlands.pond import FLOODED, WIDE, depth
from mendlands.record import pack, unpack
from mendlands.walker import Walker


PLACES = [(150 + 4 * i, 90 + 4 * j) for j in range(5) for i in range(8)]


def pass_days(world, days):
    for _ in range(720 * days):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


def camera_of(world):
    camera = Camera(60, 60)
    camera.update(world.terrain, 1)
    return camera


def planted():
    """A game where all the seeds are ordered."""
    world, places = World(), iter(PLACES)
    for kind, count in here.SEEDS.items():
        for _ in range(count):
            assert world.settlement.sow(kind, *next(places)) is None
    return world


class GrowthTest(unittest.TestCase):
    def test_begins_as_a_desert(self):
        town = World().settlement
        self.assertEqual({"rock"}, {plant.kind for plant in town.plants})
        self.assertEqual(-math.inf, town.terrain.water)
        self.assertGreaterEqual(min(town.terrain.bare), 0)
        self.assertLess(town.paths.far(here.POND), math.inf)
        self.assertFalse(town.nature.tiles)
        pass_days(world := World(), 3)
        self.assertEqual((0, 0), (world.settlement.nature.trees, world.settlement.nature.living))

    def test_planted_then_spreads(self):
        world = planted()
        town = world.settlement
        self.assertEqual(0, sum(town.nature.seeds.values()))
        pass_days(world, 6)
        self.assertFalse(town.spots)
        first = len(town.plants)
        self.assertGreaterEqual(first, ROCKS + sum(here.SEEDS.values()))        # some bushes have sown already
        self.assertGreater(town.terrain.alive(*PLACES[0]) + town.nature.living, 0)
        pass_days(world, 34)
        self.assertGreater(len(town.plants), 2 * first)
        for plant in town.plants[ROCKS:]:
            self.assertIsNotNone(town.terrain.cell(plant.x, plant.z))
            self.assertGreater(town.terrain.height(plant.x, plant.z), here.LEVEL)
        self.assertGreater(town.terrain.water, here.LEVEL - 3)       # the spring runs again

        # the same game, saved and taken up again, goes on the same way
        again = unpack(json.loads(json.dumps(pack(world, camera_of(world)))), Camera(0, 0))
        other = again.settlement
        self.assertEqual((town.nature.life, town.terrain.bare, town.terrain.water),
                         (other.nature.life, other.terrain.bare, other.terrain.water))
        for one in (world, again):
            pass_days(one, 2)
        self.assertEqual([(p.kind, p.x, p.z, p.age) for p in town.plants[ROCKS:]], [(p.kind, p.x, p.z, p.age) for p in other.plants[ROCKS:]])

    def test_forest_anywhere(self):
        """Three trees at the bottom of the quarry are enough, only slower than beside the water."""
        world = World()
        town, terrain = world.settlement, world.terrain
        low = [((i + .5) * 2, (j + .5) * 2) for j in range(20, 236, 3) for i in range(20, 236, 3)]
        low = [place for place in sorted(low, key=lambda place: terrain.height(*place)) if town.paths.far(place) < math.inf][:60]
        done = [place for place in low if town.nature.seeds["birch"] > 7 and town.sow("birch", *place) is None]
        self.assertEqual(3, len(done))
        self.assertLess(terrain.height(*done[0]), 12)
        pass_days(world, 40)
        self.assertGreater(town.nature.trees, 6)
        self.assertEqual(-math.inf, terrain.water)

    def test_faster_beside_water(self):
        town = World().settlement
        flourish(town)
        near, far = (min((p for p in town.plants if p.kind == "pine"), key=lambda p: way * math.dist((p.x, p.z), here.POND)) for way in (1, -1))
        ages = near.age, far.age
        town.nature.step(1440)
        self.assertGreater(near.age - ages[0], 1.5 * (far.age - ages[1]))

    def test_saved_while_planting(self):
        world = planted()
        town = world.settlement
        while not any(agent.item in town.spots and agent.state == "work" for agent in town.agents if agent.item):
            world.clock.tick += 1
            town.step(world.clock.minutes)
        again = unpack(json.loads(json.dumps(pack(world, camera_of(world)))), Camera(0, 0))
        for one in (world, again):
            pass_days(one, 1)
        self.assertEqual(town.plants, again.settlement.plants)
        self.assertEqual([spot.place for spot in town.spots], [spot.place for spot in again.settlement.spots])

    def test_saved_before_the_desert(self):
        saved = pack(world := World(), camera_of(world))
        for name in ("plants", "seeds", "spots", "water"):
            del saved[name]
        self.assertEqual(here.SEEDS, unpack(saved, Camera(0, 0)).settlement.nature.seeds)

    def test_refused(self):
        town = World().settlement
        x, z = PLACES[0]
        self.assertIsNone(town.sow("oak", x, z))
        self.assertEqual("close", town.sow("oak", x + .5, z))
        self.assertEqual("outside", town.sow("oak", 1, 1))
        self.assertEqual("hollow", town.sow("oak", *here.POND))
        self.assertEqual("taken", town.sow("oak", *((v + .5) * town.terrain.cell_m for v in next(iter(town.paths.closed)))))
        self.assertEqual(here.SEEDS["oak"] - 1, town.nature.seeds["oak"])
        town.leave_bare(x, z, 1)
        self.assertEqual((here.SEEDS, []), (town.nature.seeds, town.spots))
        town.nature.seeds["oak"] = 0
        self.assertEqual("no_seed", town.sow("oak", x, z))


class NatureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.town = World().settlement
        flourish(cls.town)
        cls.terrain = cls.town.terrain

    def test_dense(self):
        self.assertGreater(len(self.town.plants), 150)
        self.assertEqual(here.LEVEL, self.terrain.water)

    def test_where_plants_stand(self):
        for plant in self.town.plants[ROCKS:]:
            self.assertLess(depth(self.terrain, plant.x, plant.z), 0)
            self.assertGreater(self.terrain.alive(plant.x, plant.z), .3)

    def test_pond(self):
        """Deep in its middle, closed by its banks."""
        self.assertGreater(depth(self.terrain, *here.POND), 1.5)
        for k in range(48):
            a = k * math.tau / 48
            line = [depth(self.terrain, here.POND[0] + r * math.cos(a), here.POND[1] + r * math.sin(a)) for r in range(30)]
            self.assertLess(min(line), -.3)

    def test_nobody_walks_in_deep_water(self):
        self.assertEqual(self.town.paths.far(here.POND), math.inf)
        walker = Walker(here.POND[0] - 2.2 * WIDE, here.POND[1])
        for _ in range(400):
            walker.move(self.terrain, trunks(self.town.plants), 0, 1, math.pi / 2, .15)
            self.assertLess(depth(self.terrain, walker.x, walker.z), 1.5 * FLOODED + .1)
        self.assertLess(self.town.paths.far((here.POND[0] - 2.2 * WIDE, here.POND[1])), math.inf)

    def test_shade(self):
        """Dark behind a tree, full sun at the camp."""
        self.assertEqual(1, self.terrain.canopy.light(here.HOME[0], 36, here.HOME[1]))
        lights = [self.terrain.canopy.light(x, here.LEVEL + 1, z) for x in range(120, 230, 4) for z in range(20, 90, 4)]
        self.assertLess(min(lights), .3)
        self.assertGreater(sum(light > .95 for light in lights), len(lights) / 4)

    def test_models(self):
        self.assertEqual(set(TREES), {*KINDS, *(name for climate in CLIMATES.values() for name in climate.values())})
        self.assertEqual(set(DAYS), set(here.SEEDS))
        makers = [(name, fine, make(0, fine)) for name, make in TREES.items() for fine in range(1, 4)]
        makers += [(name, fine, make(fine)) for name, make in COVERS.items() for fine in (0, 1)]
        for name, fine, making in makers:
            with self.subTest(name=name, fine=fine):
                vertices, indices = [made for made in making if made][-1]
                self.assertEqual(max(indices) + 1, len(vertices) // 8)
                for n in range(0, len(vertices), 8):
                    *_, nx, ny, nz, matter, light = vertices[n:n + 8]
                    self.assertAlmostEqual(1, math.hypot(nx, ny, nz), delta=.01)
                    self.assertTrue(0 <= matter < ORANGE + 1 and 0 <= light < 16)

    def test_covers_and_water(self):
        i, j = int(here.POND[0] // TILE), int(here.POND[1] // TILE)
        for name, light in clumps(self.terrain, self.terrain.canopy, i - 4, j + 2):
            self.assertIn(name, COVERS)
            self.assertIn(light, range(4))
        vertices, indices = surface(corners(self.terrain), self.terrain.water, self.terrain.canopy.light)
        self.assertLess(max(indices), len(vertices) // 8)


if __name__ == "__main__":
    unittest.main()
