"""The sixth land: its closed zones, which nobody enters, its craters, the earth washer, the path of memory, its missions and its saved games."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import missions_window, removal
from mendlands.camera import Camera
from mendlands.film import Film, mission, story
from mendlands.game import Game
from mendlands.journal import moments
from mendlands.land import LANDS, enter, here
from mendlands.missions_scars import MISSIONS
from mendlands.model import World
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, growing
from mendlands.washer import GRAVEL, LEFT, LOT
from mendlands.workshop import new_place
from mendlands.zones import OFFERED, PRICE, STATES, WOOD

DAY = 720


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


class ScarsLandTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])
        self.world = World("scars")
        self.town, self.terrain = self.world.settlement, self.world.terrain
        self.zones = self.town.zones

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

    def mapped(self):
        for number in range(len(here.ZONES)):
            self.zones.did(self.town, "survey", number)

    # --- the zones

    def test_what_is_reached(self):
        """All that the missions ask for can be reached once the zones are settled, and nothing lies inside them."""
        town, far = self.town, self.town.paths.far
        self.assertTrue(all(far((item.x, item.z)) < math.inf for item in town.items))
        self.assertTrue(all(far(self.zones.spot(n)) < math.inf and self.zones.holds(*self.zones.spot(n)) is None for n in range(len(here.ZONES))))
        self.assertTrue(all(math.inf == far(zone[:2]) for zone in here.ZONES))
        self.zones.states[:] = ["open"] * 4 + ["kept"]
        town.open_ground()
        places = [here.ENTRY, *(piece[:2] for piece in (*here.ROAD_PIECES, *here.OUTLET)), *town.lake.spots, *here.SOILED_SPOTS, *(town.trail.spot(n) for n in range(len(town.trail.spots))), *(crater[:2] for crater in here.CRATERS),
                  *(annex[:2] for annex in here.ANNEXES.values())]
        self.assertTrue(all(far(place) < math.inf for place in places))

    def test_nobody_enters(self):
        """Days of work, all the orders being given: nobody is ever inside a zone which is not open."""
        town = self.town
        for ground in (self.zones, town.road, town.soil, town.slopes, town.lake, town.trail):
            town.work_on(ground)
        town.brush((60., 290.), (340., 230.), 60.)
        for tick in range(4 * DAY):
            run(self.world, 1)
            if tick == 2 * DAY:
                self.assertIsNone(self.zones.call(0))
            for person in (*town.agents, *([self.zones.team] if self.zones.team.here else [])):
                self.assertIsNone(self.zones.holds(person.x, person.z, -2.), (tick, person.name))

    def test_nothing_is_done_inside(self):
        town, (x, z, _) = self.town, here.ZONES[1]
        self.assertEqual("zone_closed", town.sow("birch", x, z))
        self.assertEqual("zone_closed", town.refuses_basin(x, z))
        self.assertEqual("zone_closed", town.refuses(new_place("garden", x, z, 0.)))
        self.assertEqual("zone_closed", town.machines.refusal(x, z))

    def test_the_team(self):
        """It comes in the morning and stays a day; the first visits are offered, and the place of memory is not its concern."""
        town, zones = self.town, self.zones
        self.assertEqual("zone_not_mapped", zones.call(0))
        self.mapped()
        self.assertEqual("zone_memorial", zones.call(here.MEMORIAL))
        credits = town.trade.credits
        for number in range(3):
            self.assertEqual(0 if number < OFFERED else PRICE, zones.price())
            self.assertIsNone(zones.call(number))
            self.assertEqual("zone_team_busy", zones.call(number + 1))
            seen = False
            for _ in range(3 * DAY):
                run(self.world, 1)
                seen |= zones.team.here
                if not zones.coming:
                    break
            self.assertEqual(("open", True), (zones.states[number], seen))
            self.assertLess(town.paths.far(here.ZONES[number][:2]), math.inf)
        self.assertEqual(credits - PRICE, town.trade.credits)
        town.trade.credits = 0
        self.assertEqual("zone_credits", zones.call(3))
        self.assertEqual("zone_is_open", zones.call(0))

    def test_memory_is_kept(self):
        zones = self.zones
        self.assertFalse(zones.keep(here.MEMORIAL))             # not mapped
        self.mapped()
        self.assertTrue(zones.keep(here.MEMORIAL))
        self.assertFalse(zones.remembered)
        self.assertEqual([("spread", here.MEMORIAL)], list(zones.tasks()))
        self.assertEqual(("scrap_wood", WOOD), zones.brings(here.MEMORIAL))
        zones.did(self.town, "spread", here.MEMORIAL)
        self.assertTrue(zones.remembered)
        self.assertEqual((1, 0), (zones.settled, zones.opened))
        zones.keep(here.MEMORIAL, False)
        self.assertEqual(0, zones.settled)

    # --- craters, earth and houses

    def test_craters(self):
        craters, loader = self.town.craters, self.town.machines
        self.assertEqual(0, craters.filled)
        x, z, radius, depth = here.CRATERS[1]
        self.assertLess(self.terrain.height(x, z), self.terrain.height(x + radius + 3, z) - .6 * depth)
        loader.done = loader.effort
        self.assertIsNone(loader.dump_at((x, z)))
        loader.waiting = 18.
        loader.show_mound()
        self.assertAlmostEqual(18, craters.filled, 1)
        self.assertAlmostEqual(18, self.copy()[0].settlement.craters.filled, 1)

    def test_washer(self):
        """Nothing is lost, and it rests without energy."""
        town = self.town
        place = self.built("washer", 224., 292., soiled_earth=100)
        self.assertEqual((0, 0), (place.room_for("gravel"), place.available("soiled_earth")))
        town.energy.stock = 100.
        for _ in range(200):
            place.step(town, 1 / 30)
        self.assertEqual(100, sum(place.held.values()))
        self.assertEqual(GRAVEL * 10, place.held["gravel"] if "soiled_earth" not in place.held else 0)
        self.assertEqual((100, 100, LOT), (town.records["washed"], town.records["treated"], GRAVEL + LEFT))
        place.held["soiled_earth"], town.energy.stock = 50, 0.
        place.step(town, 1.)
        self.assertFalse(place.running)
        self.assertIs(place, town.yard.store("soiled_earth", 20, (220., 300.)))

    def test_houses(self):
        """Each opens its place, which cannot be taken down, and no waste is left under it."""
        town = self.town
        beds = town.arrivals.beds
        for hall in town.machines.halls:
            hall.mend(hall.effort)
        kinds = [next(place for place in town.yard.places if math.dist((place.x, place.z), annex[:2]) < 1).kind for annex in here.ANNEXES.values()]
        self.assertEqual(["storage", "mechanic", "quarters"], kinds)
        self.assertEqual(beds + 10, town.arrivals.beds)
        barn = next(place for place in town.yard.places if math.dist((place.x, place.z), here.ANNEXES["old_barn"][:2]) < 1)
        self.assertEqual("not_removable", removal.refusal(town, barn))
        self.assertIsNone(removal.refusal(town, next(place for place in town.yard.places if place.kind == "storage" and place is not barn)))
        self.assertTrue(all(town.paths.far((item.x, item.z)) < math.inf for item in town.items))

    # --- saved games, missions and texts

    def test_goes_on_the_same(self):
        town = self.town
        for ground in (self.zones, town.slopes, town.soil, town.trail):
            town.work_on(ground)
        self.mapped()
        self.zones.call(1)
        self.zones.keep(4)
        self.built("washer", 224., 292., soiled_earth=200)
        town.open_ground()
        run(self.world, DAY + 133)
        other, saved = self.copy()
        self.assertEqual(saved, self.copy(other)[1])
        run(self.world, DAY)
        run(other, DAY)
        self.assertEqual(self.copy()[1], self.copy(other)[1])
        self.assertEqual("open", self.zones.states[1])

    def test_ten_missions(self):
        goals = [goal for each in MISSIONS for goal in each.goals]
        self.assertEqual((10, len(goals)), (len(MISSIONS), len({goal.name for goal in goals})))
        names = {f"mission_{each.name}" for each in MISSIONS} | {f"film_{each.name}" for each in MISSIONS} | {f"{start}_{goal.name}" for goal in goals for start in ("goal", "hint")}
        names |= {"of_" + goal.unit for goal in goals} | {f"moment_{moment.name}{more}" for moment in moments() for more in ("", "_more")} | {"zone_state_" + state for state in STATES}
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
                self.assertIsNotNone(game.camera.approach or game.placing or game.opened, goal.name)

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
        self.built("washer", 224., 292.)
        for lang in TEXTS:
            tr = translator(lang)
            for number in range(len(here.RUINS)):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))
            for number in range(len(self.town.yard.places)):
                self.assertTrue(describe(tr, self.town, ("place", number)))
            for state in STATES:
                self.zones.states[:] = [state] * len(here.ZONES)
                self.assertTrue(describe(tr, self.town, ("zone", 4)))
            for x, z, *_ in (here.ZONES[2], here.CRATERS[0]):
                self.zones.states[:] = ["known"] * len(here.ZONES)
                self.assertTrue(growing(tr, self.town, x, z))


if __name__ == "__main__":
    unittest.main()
