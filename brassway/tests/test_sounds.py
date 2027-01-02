"""Sounds: every file is there, loops start and stop, events are heard once."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "packages")]

from brassway.game.sounds import BOILER, FOLDER, Sounds
from brassway.sim.simulation import Simulation


class Ears:
    def __init__(self):
        self.calls = []

    def sound(self, file, **options):
        assert (ROOT / file).is_file(), file
        self.calls.append(Path(file).stem)

    def stop_sound(self, file):
        self.calls.append("-" + Path(file).stem)


class SoundsTest(unittest.TestCase):
    def test_the_engine_is_heard_and_silenced(self):
        ears, sounds, simulation = Ears(), Sounds(), Simulation()
        simulation.player.place((BOILER[0], 0.9, BOILER[1] - 2.))
        boiler = simulation.rail.lift.winch.boiler
        sounds.update(ears, simulation, music=0.)
        self.assertEqual([], ears.calls)
        boiler.required = boiler.open = True
        boiler.shovel()
        boiler.pressure = 5.
        sounds.update(ears, simulation, music=0.)
        self.assertEqual(["shovel", "clank", "chuff", "fire"], ears.calls)
        ears.calls.clear()
        sounds.update(ears, simulation, muted=True, music=0.)
        self.assertEqual(["-chuff", "-fire"], ears.calls)

    def test_music_plays_under_the_menus(self):
        ears, sounds, simulation = Ears(), Sounds(), Simulation()
        sounds.update(ears, simulation, muted=True)
        sounds.update(ears, simulation, muted=True, music=0.)
        self.assertEqual(["music", "-music"], ears.calls)

    def test_nothing_far_away(self):
        ears, sounds, simulation = Ears(), Sounds(), Simulation()
        simulation.player.place((40., 0.9, -20.))
        simulation.rail.lift.winch.boiler.shovel()
        sounds.update(ears, simulation, music=0.)
        self.assertEqual([], ears.calls)


if __name__ == "__main__":
    unittest.main()
