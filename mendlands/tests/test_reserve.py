"""The bare rock which is protected, and the version of the game kept when a mission ends."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.game import Game
from mendlands.missions import QUARRY
from mendlands.missions_window import WALLS, show
from mendlands.record import pack, unpack
from mendlands.reserve import ENOUGH, RADIUS
from mendlands.saving import Saving
from mendlands.town_panel import ROCK
from test_saving import Disk

GOALS = {goal.name: goal for mission in QUARRY for goal in mission.goals}


class ReserveTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.reserve = self.town.reserve

    def test_chosen(self):
        self.assertEqual(0, self.reserve.area)
        self.assertEqual("little_rock", self.reserve.choose((70., 100.)))
        self.assertEqual("outside", self.reserve.choose((-5., 100.)))
        self.assertIsNone(self.reserve.at)
        self.assertIsNone(self.reserve.choose(WALLS))
        self.assertGreaterEqual(self.reserve.area, ENOUGH)
        self.world.missions.step()
        self.assertIn("rocks", self.world.missions.reached)
        self.reserve.choose(None)
        self.world.missions.step()
        self.assertNotIn("rocks", self.world.missions.reached)

    def test_protected(self):
        """Nothing is planted, built nor dug there, and no seed comes up."""
        town = self.town
        flat = next((float(x), float(z)) for x in range(60, 200, 4) for z in range(60, 130, 4)
                    if not town.refuses_basin(float(x), float(z)) and not town.refuses(town.placed("storage", float(x), float(z), math.pi)) and not town.machines.refusal(float(x), float(z)))
        self.reserve.at = flat
        self.assertEqual("reserved", town.sow("oak", *flat))
        self.assertEqual("reserved", town.refuses(town.placed("storage", *flat, math.pi)))
        self.assertEqual("reserved", town.refuses_basin(*flat))
        self.assertEqual("reserved", town.machines.refusal(*flat))
        self.assertIn(self.world.terrain.cell(*flat), town.barren)
        self.assertLess(len(self.reserve.cells()) * 4, 1.1 * math.pi * RADIUS ** 2)

    def test_covered(self):
        """Living ground on the rock does not count any more."""
        self.reserve.choose(WALLS)
        life, before = self.town.nature.life, self.reserve.area
        for n in range(len(life)):
            life[n] = 1.
        self.town.nature.refresh()
        self.assertGreater(before, self.reserve.area)
        self.assertEqual(0, self.reserve.area)

    def test_saved(self):
        self.reserve.choose(WALLS)
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        other = unpack(saved, self.camera).settlement.reserve
        self.assertEqual((self.reserve.at, self.reserve.area), (other.at, other.area))
        del saved["reserve"]
        self.assertIsNone(unpack(saved, self.camera).settlement.reserve.at)

    def test_shown(self):
        show(self.game, "rocks")
        self.assertEqual(ROCK, self.game.placing)
        self.assertEqual(ENOUGH, GOALS["rocks"].target)

    def test_mission_kept(self):
        """The version of the end of a mission is not written over."""
        disk, saving = Disk(), Saving()
        saving.watch(disk, self.world, self.camera, 60, "first")
        self.world.clock.tick += 5
        saving.keep(disk, self.world, self.camera, "mission")
        kept = max(disk.files)
        self.assertEqual(self.world.clock.tick, disk.load("", kept)["clock"]["tick"])
        self.world.clock.tick += 5
        saving.watch(disk, self.world, self.camera, 60, "later")
        self.assertEqual(kept + 1, max(disk.files))
        self.assertEqual(self.world.clock.tick - 5, disk.load("", kept)["clock"]["tick"])


if __name__ == "__main__":
    unittest.main()
