"""The ruins which are searched, the loader, its mound and its garage, the papers, and what each way to raise the old tank takes."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.basins import STONES, VOLUME
from mendlands.game import Game
from mendlands.hoist import MASS, RATIOS, RAISED, WAYS
from mendlands.engines import number_of
from mendlands.land import here
from mendlands.machines import BUCKET, HEAP, KITS, REPAIR, SHAPED, Drive
from mendlands.papers import PAPERS, WHERE
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, doing
from test_windows import Pointer

DAY = 720
NUMBER = {ruin.kind: n for n, ruin in enumerate(here.RUINS)}


class MachinesTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.machines, self.hoist = self.town.machines, self.town.hoist
        self.town.meals.portions = 5000.
        for item in self.town.items:
            item.gone |= item.ruin is None and math.dist((item.x, item.z), (85, 105)) < 22

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)
            world.missions.step()

    def again(self, state=None):
        return unpack(json.loads(json.dumps(state or pack(self.world, self.camera))), self.camera)

    def place(self, kind, x, z):
        self.assertIsNone(self.town.build(kind, x, z, math.pi))
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        self.town.open_ground()
        return place

    def test_searched(self):
        """Somebody leaves in the morning, looks inside and comes back with what was there."""
        for number in here.SEARCHED:
            self.machines.search(number)
        self.ticks(5 * DAY)
        self.assertEqual(set(here.SEARCHED), self.machines.searched)
        self.assertEqual((2, True, True), (self.machines.kits, self.hoist.winch, self.hoist.tub))
        here_found = {paper for ruin in here.RUINS for paper in WHERE.get(ruin.kind, ())}
        self.assertEqual(sorted(here_found), sorted(self.town.papers.found))
        self.assertTrue(all(agent.goal for agent in self.town.agents))

    def test_too_late(self):
        """What is scrapped cannot be searched any more."""
        number = NUMBER["truck"]
        for item in self.town.items:
            if item.ruin == number:
                item.ruin, item.gone = None, True
        self.town.count_ruins()
        self.machines.search(number)
        self.assertEqual(set(), self.machines.wanted)

    def test_repaired(self):
        self.assertEqual("kits_lacking", self.machines.order())
        self.machines.kits = KITS + 1
        self.assertIsNone(self.machines.order())
        self.assertEqual(1, self.machines.kits)
        self.assertIsNone(self.machines.order(False))
        self.assertEqual(KITS + 1, self.machines.kits)
        self.machines.order()
        self.ticks(4 * DAY)
        self.assertTrue(self.machines.works)
        self.assertIn(number_of("loader"), self.town.gone_ruins)
        self.assertEqual(1, self.town.records["machines"])

    def runs(self):
        self.machines.done = REPAIR
        self.town.records["machines"] = 1
        self.town.open_ground()

    def test_mound(self):
        """Every cubic metre taken from a heap is on the mound, no more."""
        self.runs()
        terrain, target = self.world.terrain, (150., 200.)
        target = next((x, z) for x in range(130, 180, 4) for z in range(90, 118, 4) if not self.machines.refusal(float(x), float(z)))
        target = tuple(map(float, target))
        before = sum(terrain.heights)
        self.assertIsNone(self.machines.dump_at(target))
        seen = set()
        for _ in range(4 * DAY):
            self.ticks(1)
            seen.add(self.machines.phase)
        self.assertTrue({"heap", "load", "carry", "dump"} <= seen, seen)
        self.assertGreater(self.machines.moved, 10)
        taken = len(self.machines.heaps) * HEAP - sum(self.machines.heaps.values())
        self.assertAlmostEqual(taken, self.machines.moved + self.machines.load)
        size = terrain.cell_m ** 2
        self.assertAlmostEqual(self.machines.moved - self.machines.waiting, size * (sum(terrain.heights) - before), delta=.2)
        self.assertLess(self.machines.waiting, SHAPED)

    def test_garage_and_stores(self):
        self.runs()
        garage = self.place("garage", 84., 98.)
        store = self.place("storage", 62., 74.)
        self.machines.dump_at(None)
        self.ticks(3 * DAY)
        self.assertGreater(store.held.get("gravel", 0) + self.town.depot.held["gravel"], 12)
        while self.town.hour != 23:
            self.ticks(1)
        self.assertEqual("parked", self.machines.phase)
        self.assertLess(math.dist((self.machines.x, self.machines.z), (garage.x, garage.z)), 9)
        self.assertFalse(any(isinstance(agent.item, Drive) for agent in self.town.agents))

    def test_saved(self):
        """A game goes on the same from any moment of the work."""
        self.runs()
        self.machines.search(NUMBER["workshop"])
        self.machines.dump_at(None)
        for _ in range(5):
            self.ticks(137)
            other = self.again()
            self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(pack(self.world, self.camera), pack(other, self.camera))

    def test_older_game(self):
        saved = pack(self.world, self.camera)
        for name in ("machines", "papers", "hoist"):
            del saved[name]
        town = self.again(saved).settlement
        self.assertEqual((False, False, []), (town.machines.works, town.hoist.up, town.papers.found))

    def test_told(self):
        for tr in map(translator, TEXTS):
            for number in range(len(here.RUINS)):
                self.assertTrue(describe(tr, self.town, ("ruin", number)))
        self.runs()
        self.machines.dump_at(None)
        for _ in range(DAY):
            self.ticks(1)
            for tr in map(translator, TEXTS):
                describe(tr, self.town, ("machine", 0))
                describe(tr, self.town, ("machine", 1))
                for agent in self.town.agents:
                    self.assertTrue(doing(tr, self.town, agent))

    # --- the excavator and the old pump

    def basin(self, near=(120., 100.)):
        """Order a basin and give it back."""
        x, z = min(((x, z) for x in range(60, 200, 4) for z in range(60, 130, 4) if not self.town.refuses_basin(float(x), float(z))), key=lambda at: math.dist(at, near))
        self.assertIsNone(self.town.dig(float(x), float(z)))
        return self.world.terrain.basins[-1]

    def digs(self):
        """The excavator runs, not far from the camp."""
        digger = self.machines.excavator
        digger.done, digger.x, digger.z = digger.effort, 100., 100.
        self.town.open_ground()
        self.town.tools["spade"] = 99           # nobody else digs
        return digger

    def test_excavator_repaired(self):
        digger, pump = self.machines.excavator, self.machines.pump
        self.assertEqual("kits_lacking", digger.order())
        self.assertIsNone(digger.order(False))
        self.assertEqual(0, self.machines.kits)
        self.machines.kits = digger.needs + pump.needs
        self.assertEqual((None, None, 0), (digger.order(), pump.order(), self.machines.kits))
        self.ticks(6 * DAY)
        self.assertTrue(digger.works and pump.works)
        self.assertEqual((1, 1), (self.town.records["machines"], self.town.records["pump"]))
        self.assertFalse(self.machines.works)
        self.assertEqual({digger.number, pump.number}, set(self.town.gone_ruins))

    def test_excavator_digs(self):
        """It moves what a spade does, and says so."""
        digger, basin = self.digs(), self.basin()
        other = self.basin((basin.x + 30, basin.z))
        before, stones, seen = sum(self.world.terrain.heights), sum(item.kg for item in self.town.items if item.kind == "gravel"), set()
        for _ in range(3 * DAY):
            self.ticks(1)
            seen.add(digger.phase)
        self.assertEqual({"parked", "way", "dig"}, seen)
        self.assertEqual((True, True, 0, 0), (basin.dug, other.dug, basin.under_way, other.under_way))
        self.assertAlmostEqual(2 * VOLUME, digger.moved)
        self.assertAlmostEqual(before, sum(self.world.terrain.heights), places=2)
        self.assertEqual("parked", digger.phase)
        self.assertFalse(any(isinstance(agent.item, Drive) for agent in self.town.agents))
        self.assertGreaterEqual(2 * STONES, sum(item.kg for item in self.town.items if item.kind == "gravel") - stones)

    def test_excavator_given_up(self):
        """The order is taken back while it digs."""
        digger, basin = self.digs(), self.basin()
        while digger.phase != "dig" or basin.stage < 1:
            self.ticks(1)
        self.town.stop_digging(basin.x, basin.z)
        done = basin.done
        self.ticks(DAY)
        self.assertEqual((done, 0, "parked"), (basin.done, basin.under_way, digger.phase))

    def test_excavator_saved(self):
        digger, basin = self.digs(), self.basin()
        while digger.phase != "way":
            self.ticks(1)
        for _ in range(5):
            other = self.again()
            self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))
            self.assertEqual(basin.under_way, other.terrain.basins[0].under_way)
            self.ticks(17)
            other.settlement.tools["spade"] = 99
            self.ticks(17, other)
            self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))

    def test_older_machines(self):
        """Games from before the excavator could be repaired, somebody driving the loader."""
        self.runs()
        self.machines.dump_at(None)
        while not self.machines.running:
            self.ticks(1)
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["machines"]["excavator"], saved["machines"]["old_pump"]
        for agent in saved["agents"]:
            if agent["chore"] == ["drive", "loader"]:
                agent["chore"] = ["drive"]
        town = self.again(saved).settlement
        self.assertEqual((True, True, False), (town.machines.works, town.machines.driver, town.machines.excavator.works))

    def test_motor(self):
        """The old pump fills the barrels without anybody, no more than the basin holds."""
        basin, pipes, pump = self.basin((70., 90.)), self.town.pipes, self.machines.pump
        basin.build(basin.effort)
        basin.pour(3.)
        pump.done = pump.effort
        self.assertEqual(1, pipes.free_pumps)
        barrels = self.town.watering.barrels
        line = pipes.drawn([(basin.x, basin.z), (barrels.x, barrels.z)], barrels)
        self.assertTrue(line.pumped)
        pipes.add(line)
        line.done = line.pieces
        self.assertEqual(0, pipes.free_pumps)
        barrels.volume, held = 0., basin.volume
        self.assertEqual("pipe_motor", pipes.state(line))
        self.assertIsNone(pipes.to_pump(plants=False))
        for _ in range(30):
            pipes.flow(1 / 30)
        self.assertAlmostEqual(min(1., held, .6), barrels.volume)
        self.assertAlmostEqual(held, basin.volume + barrels.volume)

    # --- the old tank

    def test_ways(self):
        """Each way has its own needs, and none of them closes the others."""
        self.assertEqual({"needs_gantry"}, {self.hoist.lacks(way) for way in WAYS})
        self.hoist.build()
        self.hoist.build()
        self.assertEqual(1, sum(place.kind == "gantry" for place in self.town.yard.places))
        self.hoist.gantry.done = self.hoist.gantry.plan.effort
        self.assertEqual(["needs_winch", "needs_tub", None], [self.hoist.lacks(way) for way in WAYS])
        self.hoist.ratio = RATIOS[-1]
        self.assertLess(self.hoist.force, MASS * 9.81)          # not at three
        while len(self.town.agents) < 6:
            self.town.arrivals.add()
        self.assertGreater(self.hoist.force, MASS * 9.81)

    def test_broken_then_up(self):
        self.hoist.build()
        self.hoist.gantry.done = self.hoist.gantry.plan.effort
        self.hoist.fail()
        self.assertEqual("needs_cable", self.hoist.lacks("arms"))
        self.assertTrue(self.hoist.mend())
        self.assertEqual(6, self.town.depot.held["scrap_metal"])
        self.assertIsNone(self.hoist.lacks("arms"))
        self.hoist.succeed()
        self.world.missions.step()
        self.assertIn("tank", self.world.missions.reached)
        tank = self.town.yard.tanks[-1]
        self.assertEqual(6., tank.holds)
        self.assertIn((tank.x, tank.z), RAISED)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(self.again(), self.camera)))
        self.assertEqual("tank_is_up", self.hoist.lacks("winch"))

    def test_windows(self):
        for page, texts in (("tank", "tank_story"), ("papers", "no_paper")):
            for language in TEXTS:
                self.game.chosen = page, 0
                window = self.game.windows[self.game.opened.kind]
                self.assertTrue(window.draw(Pointer(1, 1, 757), translator(language), self.game, self.game.opened, 757 / 600))
        for kind in WHERE:
            self.town.papers.find(kind)
        for language in TEXTS:
            for name in PAPERS:
                window.shown = name
                window.draw(Pointer(1, 1, 757), translator(language), self.game, self.town.papers, 757 / 600)
        self.assertEqual(0, self.town.papers.unread)
        self.assertTrue(BUCKET)


if __name__ == "__main__":
    unittest.main()
