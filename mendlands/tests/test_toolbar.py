"""The painted buttons: a picture and a name for all that can be chosen."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.land import LANDS, enter
from mendlands.model import World
from mendlands.places import TO_BUILD
from mendlands.texts import TEXTS
from mendlands.toolbar import COLUMNS, FREE, ICONS, ROWS, SHEET, STEP
from mendlands.town_panel import BASIN, FAMILIES, kinds_of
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

    def test_families(self):
        """Every place is in one family, and none is too long for the bar."""
        kinds = [kind for _, kinds in FAMILIES.values() for kind in kinds]
        self.assertEqual(len(kinds), len(set(kinds)))
        self.assertLessEqual({*TO_BUILD, BASIN}, set(kinds))
        self.assertLessEqual({*FAMILIES, *kinds}, set(ICONS))
        self.addCleanup(enter, LANDS[0])
        for land in LANDS:
            enter(land)
            # the first buttons, the families, the places, both buttons of a place in the hand, and the gaps
            self.assertLess(STEP * (7 + len(FAMILIES) + max(len(kinds_of(family)) for family in FAMILIES) + 2) + 4 * 16, FREE - 50, land)
        for texts in TEXTS.values():
            self.assertLessEqual({name for name, _ in FAMILIES.values()}, texts.keys())

    def test_picture(self):
        self.assertLessEqual(len(ICONS), COLUMNS * ROWS)
        self.assertEqual(len(ICONS), len(set(ICONS)))
        head = (Path(__file__).parents[1] / SHEET).read_bytes()[:24]
        wide, high = struct.unpack(">II", head[16:])
        self.assertEqual(wide * ROWS, high * COLUMNS)


if __name__ == "__main__":
    unittest.main()
