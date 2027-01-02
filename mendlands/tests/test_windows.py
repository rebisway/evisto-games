"""The windows of the store and of the workshop: when they open, and what a click does, without a picture."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.game import Game
from mendlands.place_view import PILES
from mendlands.texts import translator
from mendlands.toolbar import ICONS


class Pointer:
    """Stands for the ui: a pointer which clicks at a point of the window, from its top left corner."""

    def __init__(self, x, y, high):
        self.at, self.texts, self.heights = (x, high - y, True), [], []

    def mouse(self):
        return self.at

    def label(self, text, at, *_):
        self.texts.append(text)
        self.heights.append(at[1])

    def begin_canvas(self, *_, **__):
        pass

    end_canvas = polygon = sprite = cells = begin_canvas


class WindowsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.town = self.game.world.settlement

    def click(self, x=0, y=0):
        place = self.game.opened
        ui, window = Pointer(x, y, 750), self.game.windows[place.kind]
        window.down = False
        open_ = window.draw(ui, translator("en"), self.game, place, 1.25)
        return open_, ui.texts

    def test_all_painted(self):
        self.assertLessEqual({*PILES, *self.town.tools}, set(ICONS))

    def test_opened(self):
        self.assertIsNone(self.game.opened)
        self.game.open(self.town.depot)
        self.assertIs(self.town.depot, self.game.opened)
        opened, texts = self.click()
        self.assertTrue(opened)
        self.assertIn("30 kg", texts)
        self.assertFalse(self.click(560, 20)[0])        # the cross

    def test_not_by_itself(self):
        self.assertIsNone(self.town.build("storage", 84., 98., 0.))
        site = self.town.yard.places[-1]
        self.game.chosen = "place", 1
        self.assertIsNone(self.game.opened)
        site.done = site.plan.effort
        self.assertIsNone(self.game.opened)
        self.game.open(site)
        self.assertIs(site, self.game.opened)

    def test_seed_taken(self):
        self.game.open(self.town.depot)
        self.click(60, 512)
        self.assertEqual(next(iter(self.town.nature.seeds)), self.game.planting)
        self.assertIsNone(self.game.opened)

    def test_tool_followed(self):
        self.game.open(self.town.depot)
        self.click(50, 322)
        self.assertIs(self.town.depot, self.game.opened)        # nobody has it
        self.town.tools[next(iter(self.town.tools))] = 1
        self.click(50, 322)
        self.assertEqual(("agent", 1), self.game.chosen)


if __name__ == "__main__":
    unittest.main()
