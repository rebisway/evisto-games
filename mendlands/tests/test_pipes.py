"""Pipes: what goes down by itself, what a pump lifts, and that no water is made."""
import json
import math
from random import Random
import unittest

import test_water
from test_water import spots
from mendlands.camera import Camera
from mendlands.chores import Lay, Pump
from mendlands.game import Game
from mendlands.pipes import SPRAY
from mendlands.record import pack, unpack
from mendlands.town_panel import PIPE
from mendlands.watering import KEEPS


class PipesTest(unittest.TestCase):
    dug, run_ticks, again = (getattr(test_water.WaterTest, name) for name in ("dug", "run_ticks", "again"))

    def setUp(self):
        test_water.WaterTest.setUp(self)
        test_water.WaterTest.buckets(self, 0)
        self.made = self.town.yard.workshops[0].made
        self.made.update(pipe=40, pump=2)
        self.pipes, self.barrels = self.town.pipes, self.town.watering.barrels

    def basin(self, volume=0.):
        return self.dug(next(place for place in spots(self.town) if math.dist(place, (50, 79)) > 12), volume)

    def laid(self, points, end=None):
        self.assertIsNone(self.town.lay(points, end))
        line = self.pipes.lines[-1]
        line.done = line.pieces
        return line

    def low_basin(self):
        """A hollow low enough for the barrels to run to it."""
        for place in reversed(spots(self.town)):
            if self.terrain.height(*place) < self.terrain.height(50, 79) - 1.2:
                return self.dug(place)

    def test_goes_down(self):
        basin = self.low_basin()
        self.made["pipe"] = 99
        line = self.pipes.drawn([(50, 79), (basin.x, basin.z)], basin)
        self.assertFalse(line.pumped)
        line.done = line.pieces
        self.pipes.add(line)
        for _ in range(4):
            self.pipes.flow(.05)
        self.assertAlmostEqual(.6, self.barrels.volume + basin.volume)
        self.assertAlmostEqual(0, self.barrels.volume)
        self.assertEqual("pipe_dry", self.pipes.state(line))

    def test_valve(self):
        """Closed, nothing passes; between both, half of the source stays there."""
        basin = self.basin(0.)
        basin.pour(basin.most)
        self.barrels.volume = 0.
        line = self.laid([(basin.x, basin.z), (50, 79)], self.barrels)
        line.valve = "closed"
        self.assertEqual("pipe_closed", self.pipes.state(line))
        self.assertIsNone(self.pipes.to_pump(plants=False))
        self.pipes.pump(line)
        self.assertEqual(0, self.barrels.volume)
        line.valve = "half"
        while self.pipes.wanted(line):
            self.pipes.pump(line)
            self.barrels.volume = 0.
        self.assertAlmostEqual(basin.most / 2, basin.volume)
        self.assertEqual("pipe_keeps", self.pipes.state(line))
        line.valve = "open"
        self.assertTrue(self.pipes.wanted(line))
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        line.valve = "half"
        self.assertEqual("half", self.again().settlement.pipes.lines[0].valve)
        saved["pipes"][0].pop()         # from before the valves
        self.assertEqual("open", unpack(saved, self.camera).settlement.pipes.lines[0].valve)

    def test_pumped(self):
        """A hollow does not run up into the barrels, somebody has to pump."""
        basin = self.basin(3.)
        self.barrels.volume = 0.
        line = self.laid([(basin.x, basin.z), (50, 79)], self.barrels)
        self.assertTrue(line.pumped)
        self.pipes.flow(1.)
        self.assertEqual(0, self.barrels.volume)
        self.run_ticks(9 * 30)
        self.assertGreater(self.barrels.volume, .3)
        self.assertLessEqual(self.barrels.volume, .6)

    def test_laid_by_the_camp(self):
        basin = self.basin(3.)
        self.assertIsNone(self.town.lay([(basin.x, basin.z), (50, 79)], self.barrels))
        line, seen = self.pipes.lines[0], set()
        self.assertEqual(40 - line.pieces, self.pipes.free)
        self.assertEqual(1, self.pipes.free_pumps)
        self.barrels.volume = 0.
        for _ in range(10 * 30):
            self.run_ticks(1)
            seen |= {type(agent.item) for agent in self.town.agents}
        self.assertTrue(line.laid)
        self.assertLessEqual({Lay, Pump}, seen)
        self.assertEqual(0, line.under_way)

    def test_saved_at_work(self):
        basin = self.basin(3.)
        self.town.lay([(basin.x, basin.z), (50, 79)], self.barrels)
        for kind in (Lay, Pump):
            self.barrels.volume = 0.
            for _ in range(720):
                if any(isinstance(agent.item, kind) and agent.state == "work" for agent in self.town.agents):
                    break
                self.run_ticks(1)
            else:
                self.fail(kind)
            again = self.again()
            for _ in range(200):
                self.run_ticks(1)
                self.run_ticks(1, again)
            self.assertEqual(pack(self.world, self.camera)["agents"], pack(again, self.camera)["agents"])
            self.assertAlmostEqual(self.barrels.volume, again.settlement.watering.barrels.volume)

    def test_waters_plants(self):
        place = next(place for place in spots(self.town) if 15 < math.dist(place, (50, 79)))
        self.town.nature.plant("oak", *place, Random(1), wet=0.)
        plant = next(plant for plant in self.town.plants if (plant.x, plant.z) == place)
        line = self.laid([(50, 79), (place[0] + 2, place[1])])
        self.assertIn(line.points[-1], self.pipes.taps)
        self.pipes.move(line, 1.)
        self.assertEqual(KEEPS, plant.wet)
        self.assertAlmostEqual(.58, self.barrels.volume)
        self.assertFalse(self.pipes.move(line, 1.))
        self.assertAlmostEqual(.58, self.barrels.volume)
        plant.wet = 0.
        self.made["bucket"] = 1
        self.assertIsNone(self.town.watering.next(self.pipes.taps, SPRAY))
        self.assertIsNotNone(self.town.watering.next())

    def test_refused(self):
        basin = self.basin(3.)
        way = [(basin.x, basin.z), (50, 79)]
        self.made["pipe"] = 1
        self.assertEqual("pipe_lacking", self.town.lay(way, self.barrels))
        self.made["pipe"], self.made["pump"] = 40, 0
        self.assertEqual("pump_lacking", self.town.lay(way, self.barrels))
        self.assertEqual("pipe_short", self.town.lay([(50, 79), (51, 79.5)], self.barrels))
        self.assertEqual("pipe_blocked", self.town.lay([(50, 79), (90, 83)]))
        self.assertEqual([], self.pipes.lines)

    def test_taken_up(self):
        basin = self.basin(3.)
        self.town.lay([(basin.x, basin.z), (50, 79)], self.barrels)
        self.run_ticks(9 * 30)
        self.assertTrue(any(isinstance(agent.item, Lay) for agent in self.town.agents) or self.pipes.lines[0].done)
        self.town.take_up(*self.pipes.lines[0].at(8))
        self.assertEqual((40, 2, []), (self.pipes.free, self.pipes.free_pumps, self.pipes.lines))
        self.run_ticks(40)

    def test_ground_kept(self):
        basin = self.basin(3.)
        line = self.laid([(basin.x, basin.z), (50, 79)], self.barrels)
        self.assertIsNotNone(self.town.build("storage", *line.at(line.long / 2), 0.))

    def test_old_game(self):
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["pipes"]
        self.assertEqual([], unpack(saved, Camera(0, 0)).settlement.pipes.lines)

    def test_clicks(self):
        """The mouse: water, a bend, then twice the same place."""
        game = Game()
        game.world, game.placing = self.world, PIPE
        game.draw_pipe((60, 100))
        self.assertEqual("pipe_source", game.refused)
        for point in ((50, 79), (52, 70), (60, 66), (60.3, 66)):
            game.draw_pipe(point)
        self.assertIsNone(game.refused)
        self.assertEqual([], game.points)
        self.assertEqual(3, len(self.pipes.lines[0].points))
        self.assertIsNone(self.pipes.lines[0].end)


if __name__ == "__main__":
    unittest.main()
