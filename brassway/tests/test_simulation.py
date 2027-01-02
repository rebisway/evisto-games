"""State of the simulation, without Evisto."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages"), str(Path(__file__).parent)]

from brassway.sim.clock import STEP
from brassway.sim.level import SPAWN
from brassway.sim.player import STEEPEST, WALK, Player
from brassway.sim.simulation import Simulation
from fakes import Body


class SimulationTest(unittest.TestCase):
    def test_advance(self):
        simulation = Simulation()
        for _ in range(60):
            simulation.advance(STEP)
        self.assertEqual(60, simulation.ticks)
        self.assertAlmostEqual(1., simulation.time)

    def test_pause_freezes_the_walker(self):
        simulation = Simulation()
        simulation.paused = True
        self.assertEqual(0, simulation.advance(1., Body(), (1, 0, 0)))
        self.assertEqual(SPAWN, simulation.player.position)

    def test_eye_between_steps(self):
        simulation = Simulation()
        simulation.advance(1.5 * STEP, Body(), (0, 0, 60))
        self.assertAlmostEqual(0.5, simulation.alpha)
        self.assertAlmostEqual(0.5, simulation.player.eye(simulation.alpha)[2])

    def test_fall_returns_to_spawn(self):
        simulation, body = Simulation(), Body((0, -6, 0))
        simulation.advance(STEP, body)
        self.assertEqual((SPAWN, SPAWN), (simulation.player.position, body.position))

    def test_directions(self):
        player = Player()
        self.assertEqual((0, 0, WALK), player.velocity(1, 0))
        self.assertAlmostEqual(WALK, math.hypot(*player.velocity(1, 1)))
        player.look(math.pi / 2, 9)                 # turned right: ahead is +x, right is -z
        self.assertEqual(STEEPEST, player.pitch)
        self.assertAlmostEqual(WALK, player.velocity(1, 0)[0])
        self.assertAlmostEqual(-WALK, player.velocity(0, 1)[2])

    def test_restore(self):
        simulation = Simulation()
        simulation.advance(STEP, Body(), (1, 0, 2))
        simulation.player.look(1, 0.2)
        simulation.paused = True
        other = Simulation()
        other.restore(json.loads(json.dumps(simulation.state())))
        self.assertEqual(simulation.state(), other.state())

    def test_unknown_schema(self):
        with self.assertRaises(ValueError):
            Simulation().restore({"schema": 0})


if __name__ == "__main__":
    unittest.main()
