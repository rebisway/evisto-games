"""The painted buttons: a picture and a name for all that can be chosen."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.model import World
from mendlands.places import TO_BUILD
from mendlands.texts import TEXTS
from mendlands.toolbar import COLUMNS, ICONS, ROWS, SHEET
from mendlands.town_panel import BASIN
from mendlands.visit import VIEWS
from mendlands.workshop import RECIPES


class ToolbarTest(unittest.TestCase):
    def test_all_painted(self):
        town = World().settlement
        chosen = {*TO_BUILD, BASIN, *RECIPES, *town.nature.seeds}
        needed = {kind for recipe in RECIPES.values() for kind in recipe.inputs}
        self.assertLessEqual(chosen | needed | {f"person{agent.id}" for agent in town.agents} | {"view_" + (view or "above") for view in VIEWS}, set(ICONS))
        for texts in TEXTS.values():
            self.assertLessEqual(chosen | needed, texts.keys())

    def test_picture(self):
        self.assertLessEqual(len(ICONS), COLUMNS * ROWS)
        self.assertEqual(len(ICONS), len(set(ICONS)))
        head = (Path(__file__).parents[1] / SHEET).read_bytes()[:24]
        wide, high = struct.unpack(">II", head[16:])
        self.assertEqual(wide * ROWS, high * COLUMNS)


if __name__ == "__main__":
    unittest.main()
