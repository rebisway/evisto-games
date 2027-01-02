"""The third land: its map, its halls, its conveyors, its energy, its missions and its saved games."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands import missions_window, removal
from mendlands.belts import METAL, Belt
from mendlands.camera import Camera
from mendlands.film import Film, mission, story
from mendlands.game import Game
from mendlands.halls import BEDS, HALLS
from mendlands.industry import MUD, MUD_OF
from mendlands.journal import moments
from mendlands.land import LANDS, enter, here
from mendlands.missions_works import MISSIONS
from mendlands.model import World
from mendlands.papers import WHERE
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe
from mendlands.workshop import new_place

DAY = 720


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


def matter(town):
    """kg in the places, without what the buildings are made of."""
    return sum(sum(place.held.values()) for place in town.yard.places)


class WorksLandTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(enter, LANDS[0])
        self.world = World("works")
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

    def open_hall(self, name):
        hall = next(hall for hall in self.town.machines.halls if hall.name == name)
        hall.mend(hall.effort)
        return next(place for place in self.town.yard.places if place.kind == HALLS[name])

    # --- the map and the beginning

    def test_everything_can_be_reached(self):
        town, far = self.town, self.town.paths.far
        places = [here.ENTRY, *here.SOILED_SPOTS, *(piece[:2] for piece in (*here.ROAD_PIECES, *here.OUTLET)), *town.lake.spots]
        self.assertTrue(all(far(place) < math.inf for place in places))
        self.assertTrue(all(far((item.x, item.z)) < math.inf for item in town.items))
        for hall in town.machines.halls:
            self.assertIsNotNone(hall.beside(hall.x, hall.z, hall.away))

    def test_beginning(self):
        town = self.town
        self.assertEqual((5, 8, 1), (len(town.agents), town.machines.kits, len(town.yard.workshops)))
        other = self.copy()[0].settlement
        self.assertEqual(1, len(other.yard.workshops))      # not once more in a saved game

    def test_ground(self):
        self.assertEqual((48, 1200), (len(here.SOILED_SPOTS), 25 * len(self.town.soil.first)))
        self.assertGreater(sum(risk > .5 for risk in self.town.soil.first) * here.EARTH, 500)

    # --- halls

    def test_halls(self):
        """Each opens its place, once, and is still there."""
        town = self.town
        beds = town.arrivals.beds
        for name, kind in ((name, HALLS[name]) for name in here.ANNEXES):
            place = self.open_hall(name)
            self.assertLess(town.paths.far(place.front), math.inf)
            self.assertEqual("not_removable", removal.refusal(town, place))
            self.assertEqual(1, town.records[name])
        self.assertEqual(beds + BEDS, town.arrivals.beds)
        self.assertEqual(3, town.records["halls"])
        self.assertFalse({hall.number for hall in town.machines.halls} & set(town.gone_ruins))
        other, saved = self.copy()
        self.assertEqual([place.kind for place in town.yard.places], [place.kind for place in other.settlement.yard.places])
        self.assertEqual(saved, self.copy(other)[1])

    def test_recycling(self):
        """It sorts by itself, without losing anything, and stops without energy."""
        town = self.town
        centre = self.open_hall("sorting_hall")
        centre.held["mixed_waste"] = 200
        town.energy.stock = 30.
        before = matter(town)
        for _ in range(60):
            town.industry.sort()
        self.assertEqual(before, matter(town))
        self.assertGreater(town.records["recycled"], 100)
        self.assertLess(town.energy.stock, 30)
        town.energy.stock = 0.
        done = town.records["recycled"]
        town.industry.sort()
        self.assertEqual((done, False), (town.records["recycled"], town.industry.running))

    def test_waste_goes_there_first(self):
        self.built("sorting", 180., 240.)
        centre = self.open_hall("sorting_hall")
        self.assertIs(centre, self.town.yard.store("mixed_waste", 10, (200., 250.)))

    # --- conveyors

    def test_belt(self):
        town = self.town
        centre, store = self.open_hall("sorting_hall"), self.built("storage", 318., 244.)
        self.assertEqual("belt_source", town.belts.refusal(store, centre))
        self.assertEqual("belt_end", town.belts.refusal(centre, centre))
        self.assertIsNone(town.belts.lay(centre, store))
        self.assertEqual("belt_same", town.belts.lay(centre, store))
        belt = town.belts.lines[0]
        store.held["scrap_metal"] = METAL * belt.pieces
        centre.held.update(scrap_metal=100, scrap_wood=100)
        before = matter(town)
        for number in range(belt.pieces):
            chore = town.belts.to_fit()
            self.assertEqual(number, chore.number)
            chore.begin()
            chore.fill()
            if not number:          # an interrupted work gives its metal back
                chore.give_up()
                self.assertEqual(before, matter(town))
                chore = town.belts.to_fit()
                chore.begin()
                chore.fill()
            chore.finish()
        self.assertTrue(belt.runs)
        self.assertIsNone(town.belts.to_fit())
        self.assertEqual(before - METAL * belt.pieces, matter(town))
        belt.choice, town.energy.stock = "scrap_wood", 30.
        for _ in range(30):
            town.belts.step()
        self.assertEqual((100, None), (store.held["scrap_wood"], centre.held.get("scrap_wood")))
        self.assertEqual(before - METAL * belt.pieces, matter(town))
        self.assertEqual({"scrap_wood": 100}, dict(town.belts.carried))
        other = self.copy()[0].settlement
        self.assertEqual(town.belts.pack(), other.belts.pack())

    def test_belt_needs_energy_and_goes_with_its_place(self):
        town = self.town
        shop, store = town.yard.workshops[0], self.built("storage", 200., 290.)
        town.belts.lines.append(Belt(shop, store, "all", 99))
        town.belts.lines[0].done = town.belts.lines[0].pieces
        shop.held["board"], town.energy.stock = 50, 0.
        town.belts.step()
        self.assertEqual(50, shop.held["board"])
        town.belts.forget(store)
        self.assertEqual([], town.belts.lines)
        self.assertGreater(sum(item.kg for item in town.items[-20:] if item.kind == "scrap_metal"), 0)

    # --- energy and water

    def test_energy(self):
        energy = self.town.energy
        self.assertEqual((0, 40), (energy.nominal, energy.capacity))
        self.town.machines.panels.mend(1000)
        self.built("battery", 200., 240.)
        self.assertEqual((6, 160), (energy.nominal, energy.capacity))
        self.built("wheel", 330., 380.)
        self.assertEqual(6, energy.nominal)
        self.terrain.flowing = True
        self.assertEqual(10, energy.nominal)
        self.assertEqual("wheel_far", self.town.refuses(new_place("wheel", 160., 250., 0.)))

    def test_mud_of_the_water(self):
        town, lake = self.town, self.town.lake
        for n in range(4):
            lake.did(town, "clear", n)
        for n in range(len(here.OUTLET)):
            lake.did(town, "spread", 4 + n)
        self.terrain.water = here.LEVEL
        self.built("filter_bed", 300., 318.)
        while town.industry.water < MUD_OF + .1:
            town.industry.clean()
        mud = [item for item in town.items if item.kind == "soiled_earth"]
        self.assertEqual((MUD, 0), (sum(item.kg for item in mud), town.industry.mud_away))
        for item in mud:
            item.gone = True
        self.assertEqual(100, town.industry.mud_away)

    # --- saved games, missions and texts

    def test_goes_on_the_same(self):
        town = self.town
        town.brush((262., 238.), (318., 196.), 20.)
        town.work_on(town.soil)
        for number in here.SEARCHED:
            town.machines.search(number)
        town.machines.panels.order()
        centre, store = self.open_hall("sorting_hall"), self.built("storage", 318., 244., scrap_metal=200)
        town.open_ground()
        town.belts.lay(centre, store)
        run(self.world, 2 * DAY + 77)
        other, saved = self.copy()
        self.assertEqual(saved, self.copy(other)[1])
        run(self.world, DAY)
        run(other, DAY)
        self.assertEqual(self.copy()[1], self.copy(other)[1])

    def test_ten_missions(self):
        goals = [goal for each in MISSIONS for goal in each.goals]
        self.assertEqual((10, len(goals)), (len(MISSIONS), len({goal.name for goal in goals})))
        names = {f"mission_{each.name}" for each in MISSIONS} | {f"film_{each.name}" for each in MISSIONS} | {f"{start}_{goal.name}" for goal in goals for start in ("goal", "hint")}
        names |= {"of_" + goal.unit for goal in goals} | {f"moment_{moment.name}{more}" for moment in moments() for more in ("", "_more")} | {f"searched_{here.RUINS[n].kind}" for n in here.SEARCHED}
        names |= {f"paper_{paper}{more}" for papers in WHERE.values() for paper in papers for more in ("", "_text")} | {engine.name + end for engine in self.town.machines.halls for end in ("_waits", "_state", "_runs")}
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
        for name in here.ANNEXES:
            self.open_hall(name)
        self.built("battery", 200., 240.)
        store = self.built("storage", 318., 244.)
        self.town.belts.lay(next(place for place in self.town.yard.places if place.kind == "recycler"), store)
        for lang in TEXTS:
            tr = translator(lang)
            for number in range(len(here.RUINS)):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))
            for number in range(len(self.town.yard.places)):
                self.assertTrue(describe(tr, self.town, ("place", number)))
            self.assertTrue(describe(tr, self.town, ("belt", 0)))


if __name__ == "__main__":
    unittest.main()
