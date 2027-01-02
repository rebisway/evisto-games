"""The fourth land: its mountain which goes down, its lorry, its black waters, what the leftovers become, its missions and its saved games."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import missions_window
from mendlands.camera import Camera
from mendlands.engines import Drive
from mendlands.film import Film, mission, story
from mendlands.game import Game
from mendlands.hauler import LOAD
from mendlands.journal import moments
from mendlands.lake import FAR, RUNS
from mendlands.lake_view import STEP, bed_water, brook, levels, until
from mendlands.land import LANDS, enter, here
from mendlands.missions_landfill import MISSIONS, pollution_gone
from mendlands.model import World
from mendlands.mountain import ARMFUL, PICKERS, SIDES
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, growing
from mendlands.waste_places import GIVES, LOT, secured
from mendlands.workshop import new_place

DAY = 720


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


class LandfillLandTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])
        self.world = World("landfill")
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

    # --- the map and the mountain

    def test_everything_can_be_reached(self):
        town, far = self.town, self.town.paths.far
        places = [here.ENTRY, *(piece[:2] for piece in (*here.ROAD_PIECES, *here.OUTLET)), *town.lake.spots, *(town.ditches.spot(n) for n in range(len(town.ditches.spots))),
                  *(town.mountain.spot(n) for n in range(SIDES + PICKERS))]
        self.assertTrue(all(far(place) < math.inf for place in places))
        self.assertTrue(all(far((item.x, item.z)) < math.inf for item in town.items))

    def test_mountain_goes_down_with_its_waste(self):
        """The volume over the ground always follows the kilograms, and all its tiles are free at the end."""
        hill, terrain = self.town.mountain, self.terrain
        first = {corner: terrain.corner(*corner) - high for corner, high in hill.first.items()}        # the ground under it

        def volume():
            return sum(terrain.corner(*corner) - ground for corner, ground in first.items())
        whole, free = volume(), 0
        self.assertGreater(whole * 4, 15000)        # m³, for corners 2 m apart
        for _ in range(4):
            self.assertEqual(3000, hill.take(3000))
            self.assertAlmostEqual(hill.left / here.MOUNTAIN_KG, volume() / whole, 2)
            self.assertGreaterEqual(sum(map(hill.free, range(len(hill.tiles)))), free)
            free = sum(map(hill.free, range(len(hill.tiles))))
        self.assertEqual((0, 0), (hill.left, hill.take(50)))
        self.assertEqual(len(hill.tiles), free)
        self.town.open_ground()
        self.assertTrue(all(self.town.paths.far(hill.tiles[n][0]) < math.inf for n in range(len(hill.tiles))))

    def test_by_hand(self):
        town, hill = self.town, self.town.mountain
        before = sum(item.kg for item in town.items if item.kind == "mixed_waste")
        hill.did(town, "pick", SIDES)
        self.assertEqual(here.MOUNTAIN_KG - ARMFUL, hill.left)
        self.assertEqual(before + ARMFUL, sum(item.kg for item in town.items if item.kind == "mixed_waste"))
        self.assertGreater(sum(item.kg for item in town.items if item.kind == "soiled_earth"), 0)

    def test_nothing_on_the_waste(self):
        town, (x, z, *_) = self.town, here.MOUNTAIN
        self.assertEqual("under_waste", town.sow("birch", x, z))
        self.assertEqual("under_waste", town.refuses_basin(x, z))

    def test_covered_ground_lives(self):
        town, hill = self.town, self.town.mountain
        hill.take(here.MOUNTAIN_KG)
        for tile in range(20):
            hill.did(town, "spread", SIDES + PICKERS + tile)
        for _ in range(int(4.2 * DAY)):
            hill.step(town, 1 / DAY)
        self.assertEqual(20 * 49, hill.area)
        self.assertTrue(all(self.terrain.alive(*hill.tiles[tile][0]) > .5 for tile in range(20)))
        other = self.copy()[0]
        self.assertEqual(self.terrain.heights, other.terrain.heights)
        self.assertEqual(list(self.terrain.bare), list(other.terrain.bare))

    # --- the lorry

    def test_lorry(self):
        """It carries waste from the mountain to the store, and nothing is lost on the way."""
        town, lorry = self.town, self.town.machines.hauler
        town.machines.kits = 3
        self.assertIsNone(lorry.order())
        lorry.mend(lorry.effort)
        town.mountain.ordered = True
        self.assertEqual("storage", lorry.target.kind)
        world, agent = self.world, town.agents[0]
        world.clock.tick = 8 * 30
        town.minutes = world.clock.minutes
        drive = Drive(lorry)
        agent.item, agent.state = drive, "work"
        drive.begin()
        store = town.yard.places[1]
        for _ in range(240):
            lorry.work()
            self.assertEqual(here.MOUNTAIN_KG, town.mountain.left + lorry.held + store.held.get("mixed_waste", 0))
        self.assertGreaterEqual(lorry.carried, 2 * LOAD)
        self.assertEqual(lorry.carried, store.held["mixed_waste"])
        store.capacity = store.total
        self.assertIsNone(lorry.target)
        self.assertFalse(lorry.wanted)

    # --- the black water

    def test_ditches(self):
        town, ditches = self.town, self.town.ditches
        ditches.find(*here.DITCHES[1][0])
        self.assertEqual({1}, ditches.found)
        ditches.step(1., False)
        self.assertGreater(ditches.spilled, 1)
        for number in range(len(ditches.spots)):
            ditches.did(town, "dig_out", number)
            ditches.did(town, "spread", number)
        self.assertEqual((2, {0, 1}), (ditches.held, ditches.found))
        spilled = ditches.spilled
        self.terrain.water = here.LEVEL
        town.lake.taint = .2
        ditches.step(1., True)
        self.assertEqual((spilled, 1), (ditches.spilled, ditches.calm))
        wet = town.lake.taint - .2
        town.mountain.left = 1000.
        town.lake.taint = .2
        ditches.step(1., True)
        self.assertLess(town.lake.taint - .2, wet / 5)      # the less is left, the less it gives
        self.assertEqual(ditches.pack(), self.copy()[0].settlement.ditches.pack())

    # --- the brook

    def test_brook_runs_down(self):
        """Let out, its water goes on a little at each tick, and a saved game keeps where it is."""
        lake, terrain = self.town.lake, self.terrain
        lake.step(0, 0., 0)
        self.assertEqual(0, lake.ran)
        lake.opened, lake.firm, terrain.water = set(range(4)), set(range(len(here.OUTLET))), here.LEVEL
        for _ in range(10):
            lake.step(1, 0., 0)
        self.assertEqual(10 * RUNS, lake.ran)
        saved = lake.pack()
        lake.restore(saved[:-1])            # an older game
        self.assertEqual(FAR, lake.ran)
        lake.restore(saved)
        self.assertEqual(10 * RUNS, lake.ran)
        points = brook(terrain)
        heights = levels(terrain, points)
        self.assertEqual(heights, sorted(heights, reverse=True))
        self.assertGreater(FAR, len(points) * STEP)
        whole = bed_water(points, heights)
        part = until(whole, 24, 40, .3)
        self.assertEqual((40 * 24 * 8, whole[:28 * 24 * 8]), (len(part), part[:28 * 24 * 8]))
        self.assertLess(part[-7], whole[40 * 24 * 8 - 7] - .2)       # thin where it ends

    # --- what becomes of the leftovers

    def test_composter(self):
        town = self.town
        place = self.built("composter", 180., 240., organic_waste=100)
        self.assertEqual((50, 0), (place.room_for("organic_waste"), place.room_for("scrap_wood")))
        for _ in range(2 * DAY):
            place.step(town, 1 / DAY)
        lots = town.records["compost"] // GIVES
        self.assertEqual(9, lots)
        self.assertEqual((100 - LOT * lots, GIVES * lots), (place.held["organic_waste"], place.held["compost"]))
        self.assertEqual((0, GIVES * lots), (place.available("organic_waste"), place.available("compost")))
        self.assertEqual(place.ripe, next(other for other in self.copy()[0].settlement.yard.places if other.kind == "composter").ripe)

    def test_vault(self):
        town = self.town
        self.assertEqual(0, secured(town))
        town.drop("soiled_earth", 300, 200., 230.)
        self.assertEqual(0, secured(town))
        place = self.built("vault", 196., 232.)
        self.assertIs(place, town.yard.store("soiled_earth", 20, (200., 230.)))
        self.assertEqual(0, place.room_for("scrap_wood"))
        for item in town.items[town.scattered:]:
            if item.kind == "soiled_earth":
                item.gone = True
        place.held["soiled_earth"] = 300
        self.assertEqual((100, 0), (secured(town), place.available("soiled_earth")))
        self.assertEqual(0, pollution_gone(town))

    # --- saved games, missions and texts

    def test_goes_on_the_same(self):
        town = self.town
        town.brush((172., 284.), (212., 226.), 18.)
        town.work_on(town.mountain)
        town.work_on(town.ditches)
        town.machines.hauler.mend(1000)
        town.open_ground()
        run(self.world, 2 * DAY + 133)
        self.assertGreater(town.machines.hauler.carried, 0)
        other, saved = self.copy()
        self.assertEqual(saved, self.copy(other)[1])
        run(self.world, DAY)
        run(other, DAY)
        self.assertEqual(self.copy()[1], self.copy(other)[1])

    def test_ten_missions(self):
        goals = [goal for each in MISSIONS for goal in each.goals]
        self.assertEqual((10, len(goals)), (len(MISSIONS), len({goal.name for goal in goals})))
        names = {f"mission_{each.name}" for each in MISSIONS} | {f"film_{each.name}" for each in MISSIONS} | {f"{start}_{goal.name}" for goal in goals for start in ("goal", "hint")}
        names |= {"of_" + goal.unit for goal in goals} | {f"moment_{moment.name}{more}" for moment in moments() for more in ("", "_more")} | {"hauler_" + phase for phase in ("parked", "heap", "load", "carry", "dump", "full")}
        for texts in TEXTS.values():
            self.assertLessEqual(names, texts.keys())
        self.world.missions.step()
        self.assertEqual(set(), self.world.missions.reached)

    def test_each_goal_is_shown(self):
        game = Game()
        game.enter(self.world)
        for each in MISSIONS:
            for goal in each.goals:
                game.camera.approach = None
                missions_window.show(game, goal.name)
                self.assertIsNotNone(game.camera.approach, goal.name)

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

    def test_words(self):
        for kind in ("composter", "vault", "lookout"):
            self.built(kind, 200., 232.)
        for lang in TEXTS:
            tr = translator(lang)
            for number in range(len(here.RUINS)):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))
            for number in range(len(self.town.yard.places)):
                self.assertTrue(describe(tr, self.town, ("place", number)))
            self.assertTrue(describe(tr, self.town, ("machine", self.town.machines.engines.index(self.town.machines.hauler))))
            for x, z in (here.MOUNTAIN[:2], here.DITCHES[0][0], here.DITCHES[0][1]):
                self.assertTrue(growing(tr, self.town, x, z))


if __name__ == "__main__":
    unittest.main()
