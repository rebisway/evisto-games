"""The energy of the camp and the wear of its engines: what they use, how they get it back, and when they stop."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.energy import BATTERY, FIRST, KEEPS, MORE, PEAK, Supply
from mendlands.engines import WORN, Care
from mendlands.game import Game
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, doing

DAY = 720


class EnergyTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.energy, self.machines = self.town.energy, self.town.machines
        self.digger = self.machines.excavator
        self.town.meals.portions = 5000.
        for item in self.town.items:
            item.gone |= item.ruin is None
        self.digger.done, self.digger.x, self.digger.z = self.digger.effort, 100., 100.
        self.town.open_ground()

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)

    def place(self, kind):
        """Somewhere near the camp."""
        self.assertTrue(any(self.town.build(kind, float(x), float(z), math.pi) is None for x in range(60, 130, 4) for z in range(70, 120, 4)))
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        self.town.open_ground()
        return place

    def basins(self, count):
        for x in range(60, 200, 4):
            for z in range(60, 130, 4):
                if count and not self.town.dig(float(x), float(z)):
                    count -= 1
        self.assertEqual(0, count)
        self.town.tools["spade"] = 99           # nobody else digs

    def test_sun(self):
        """Nothing at night, the most at noon, and never more than the batteries keep."""
        self.assertEqual(0, self.energy.power)
        self.place("solar")
        powers = []
        for _ in range(3 * DAY):
            self.ticks(1)
            powers.append(self.energy.power)
        self.assertEqual(0, min(powers))
        self.assertAlmostEqual(PEAK, max(powers), delta=.2)
        self.assertEqual(KEEPS + MORE, self.energy.stock)

    def test_used(self):
        """The excavator stops with a reserve, then goes on with the batteries which are brought."""
        self.basins(5)
        self.digger.energy = 40.
        self.energy.stock = 0.
        self.ticks(DAY)
        self.assertFalse(self.digger.able)
        self.assertGreater(self.digger.energy, 0)
        self.assertLess(self.digger.state, 100)
        self.assertFalse(self.digger.wanted)
        moved, self.energy.stock = self.digger.moved, 60.
        self.ticks(DAY)
        self.assertGreater(self.digger.moved, moved)
        self.assertLess(self.energy.stock, 60)

    def test_told_why(self):
        """The player is told when what was asked waits for energy or for a maintenance."""
        self.basins(1)
        self.assertIsNone(self.machines.waits)
        self.digger.energy, self.energy.stock = 5., 0.
        self.assertEqual("no_energy", self.town.why())
        self.energy.stock = 30.
        self.assertIsNone(self.machines.waits)          # somebody will bring it
        self.digger.state = 0.
        self.assertEqual("engine_worn_out", self.town.why())
        self.digger.digging = False
        self.assertIsNone(self.machines.waits)

    def test_nothing_lost(self):
        """What a battery holds is in the camp, on the way or in the engine."""
        self.digger.energy, self.energy.stock = 10., 50.
        self.digger.digging = False
        for _ in range(DAY):
            self.ticks(1)
            carried = sum(agent.item.load for agent in self.town.agents if isinstance(agent.item, Supply))
            self.assertAlmostEqual(60., self.digger.energy + self.energy.stock + carried)
        self.assertEqual(10 + 2 * BATTERY, self.digger.energy)

    def test_garage(self):
        """It charges by itself, without anybody."""
        garage = self.place("garage")
        self.digger.x, self.digger.z = garage.front
        self.digger.digging = False
        self.digger.energy, self.energy.stock = 60., 30.
        for _ in range(DAY):
            self.energy.step()
        self.assertAlmostEqual(90., self.digger.energy)
        self.assertAlmostEqual(0., self.energy.stock)

    def test_worn(self):
        self.digger.state = WORN + .1
        self.assertEqual(1, self.digger.pace)
        self.digger.use(self.digger.digs)
        self.digger.use(self.digger.digs)
        self.assertEqual((.5, ("engine_worn", "excavator")), (self.digger.pace, self.machines.news))
        self.assertEqual("kits_lacking", self.digger.care())
        self.machines.kits = 1
        self.digger.care()
        self.digger.care(False)
        self.assertEqual(1, self.machines.kits)
        self.digger.care()
        self.ticks(DAY)
        self.assertEqual((100., False, 0), (self.digger.state, self.digger.cared, self.machines.kits))

    def test_worn_out(self):
        """It stops, but can always be maintained."""
        self.basins(1)
        self.digger.state = 0.
        self.ticks(DAY)
        self.assertEqual(0, self.digger.moved)
        self.machines.kits = 1
        self.digger.care()
        self.ticks(2 * DAY)
        self.assertGreater(self.digger.moved, 0)

    def test_pump(self):
        """It only uses energy to move water, and stops without any."""
        pipes, pump = self.town.pipes, self.machines.pump
        pump.done = pump.effort
        self.ticks(30)
        self.assertEqual(pump.tank, pump.energy)
        self.basins(1)
        basin, barrels = self.world.terrain.basins[0], self.town.watering.barrels
        basin.build(basin.effort)
        basin.pour(3.)
        line = pipes.drawn([(basin.x, basin.z), (barrels.x, barrels.z)], barrels)
        self.assertTrue(line.pumped)
        pipes.add(line)
        line.done, barrels.volume = line.pieces, 0.
        pump.step()
        self.assertLess(pump.energy, pump.tank)
        pump.energy = 0.
        self.assertEqual("pipe_no_power", pipes.state(line))
        self.assertFalse(pipes.runs(line))
        self.ticks(DAY)
        self.assertGreater(pump.energy, 0)

    def test_market(self):
        market = self.place("market")
        trade = self.town.trade
        self.assertTrue(trade.buy("energy"))
        trade.exchange()
        self.assertEqual(FIRST + 20, self.energy.stock)
        self.assertFalse(trade.sell("energy"))
        self.assertFalse(market.held.get("energy"))

    def test_saved(self):
        self.basins(3)
        self.digger.energy, self.digger.state, self.machines.kits = 45., 60., 2
        self.energy.stock = 90.
        seen = set()
        for step in range(9):
            self.ticks(97)
            if step == 4:
                self.digger.care()
            seen |= {type(agent.item) for agent in self.town.agents}
            state = json.dumps(pack(self.world, self.camera))
            other = unpack(json.loads(state), self.camera)
            self.assertEqual(state, json.dumps(pack(other, self.camera)))
        other.settlement.tools["spade"] = 99
        self.ticks(DAY // 2)
        self.ticks(DAY // 2, other)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))

    def test_older_game(self):
        """Its engines are full and as new."""
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["energy"]
        for engine in (saved["machines"], saved["machines"]["excavator"], saved["machines"]["old_pump"]):
            for name in ("energy", "state", "cared"):
                del engine[name]
        town = unpack(saved, self.camera).settlement
        self.assertEqual((FIRST, 100., 100.), (town.energy.stock, town.machines.excavator.energy, town.machines.excavator.state))

    def test_told(self):
        for engine in self.machines.engines:
            engine.done = engine.effort
        number = self.town.yard.places.index(self.place("solar"))
        for energy, state in ((50., 100.), (50., 10.), (0., 50.)):
            for tr in map(translator, TEXTS):
                for n, engine in enumerate(self.machines.engines):
                    engine.energy, engine.state = energy, state
                    self.assertTrue(describe(tr, self.town, ("machine", n)))
                self.assertTrue(describe(tr, self.town, ("place", number)))
        for chore in (Supply(self.energy, self.digger, 9., 9.), Care(self.digger, 9., 9.)):
            self.town.agents[0].item, self.town.agents[0].state = chore, "work"
            for tr in map(translator, TEXTS):
                self.assertTrue(doing(tr, self.town, self.town.agents[0]))


if __name__ == "__main__":
    unittest.main()
