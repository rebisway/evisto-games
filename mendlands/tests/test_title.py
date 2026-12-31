"""The menu of the title: what each choice does to the game and to its saves."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.game import Game
from mendlands.texts import TEXTS
from mendlands.title import HIGH, WIDE, Title
from test_saving import Disk


class Screen(Disk):
    """Stands for the ui: the saves, a key, a click on a text, and an answer to the question."""
    lang = "en"

    def __init__(self):
        super().__init__()
        self.labels, self.click, self.pressed, self.answer, self.left, self.hushed = {}, None, None, None, False, 0

    def saves(self, name):
        return [{"version": n, "label": f"game {n}", "time": 1e9 + n} for n in sorted(self.files)] if name == "mendlands" else []

    def mouse(self):
        x, y = self.click or (0, HIGH)
        return x, y, self.click is not None

    def label(self, text, at, *_):
        self.labels[text] = at

    def key(self, name):
        return name == self.pressed

    def message_box(self, title, text, buttons, fixed=False):
        return None if self.answer is None else buttons[self.answer]

    def quit(self):
        self.left = True

    def stop_sound(self, file=None):
        self.hushed += 1

    def begin_canvas(self, *_, **__):
        pass

    end_canvas = polygon = sprite = cells = capture_keys = begin_canvas


class TitleTest(unittest.TestCase):
    def setUp(self):
        self.ui, self.game, self.title = Screen(), Game(), Title()

    def frame(self, click=None, key=None, answer=None):
        """Draw the menu; the click is on a text of the frame before."""
        ui, before = self.ui, self.ui.labels
        ui.labels, ui.click, ui.pressed, ui.answer = {}, before[click] if click else None, key, answer
        self.title.down = False
        return self.title.draw(ui, self.game)

    def leave(self):
        """What the button of the bar does."""
        self.game.menu = True
        self.game.leave(self.ui)

    def test_first_game(self):
        self.frame()
        self.assertEqual({"Begin", "Quit"}, set(self.ui.labels))
        self.frame(key="escape")
        self.assertTrue(self.title.shown)
        self.frame("Begin")
        self.assertFalse(self.title.shown)
        self.assertFalse(self.frame())

    def test_quit(self):
        self.frame()
        self.assertFalse(self.ui.left)
        self.frame("Quit")
        self.assertTrue(self.ui.left)

    def test_back_and_on(self):
        """The game is written before the menu, and goes on as it was."""
        self.title.shown, self.game.begun = False, True
        self.game.camera.update(self.game.world.terrain, 1)
        self.game.world.clock.tick = 77
        self.assertFalse(self.frame())
        self.leave()
        self.assertEqual(77, json.loads(self.ui.files[1])["clock"]["tick"])
        world = self.game.world
        self.assertTrue(self.frame())
        self.assertEqual({"Continue", "New game", "Load a game", "Quit"}, set(self.ui.labels))
        self.frame(key="escape")
        self.assertFalse(self.title.shown)
        self.assertIs(world, self.game.world)

    def test_new_game(self):
        self.test_back_and_on()
        world = self.game.world
        self.leave()
        self.frame()
        self.frame("New game")
        self.frame(answer=1)
        self.assertIs(world, self.game.world)
        self.assertTrue(self.title.shown)
        self.frame("New game")
        self.frame(answer=0)
        self.assertIsNot(world, self.game.world)
        self.assertFalse(self.title.shown)
        self.game.camera.update(self.game.world.terrain, 1)
        self.leave()
        self.assertEqual([1, 2], sorted(self.ui.files))

    def test_load(self):
        """An older game goes on in a version of its own; what cannot be read changes nothing."""
        self.test_new_game()
        self.ui.files[3] = "{}"
        self.game.menu = True
        self.frame()
        self.frame("Load a game")
        self.frame()
        world = self.game.world
        self.frame("game 3")
        self.assertIs(world, self.game.world)
        self.assertTrue(self.title.shown)
        self.frame()
        self.assertIn("This game cannot be read.", self.ui.labels)
        self.frame("game 1")
        self.assertFalse(self.title.shown)
        self.assertEqual(77, self.game.world.clock.tick)
        self.leave()
        self.assertEqual([1, 2, 3, 4], sorted(self.ui.files))
        self.frame()
        self.frame("Load a game")
        self.frame()
        self.frame("Back")
        self.assertFalse(self.title.listed)

    def test_ten_games_fit(self):
        self.ui.files = dict.fromkeys(range(1, 11), "{}")
        self.title.listed = True
        self.title.versions = self.game.saving.versions(self.ui)
        self.frame()
        self.assertTrue(all(0 < y < HIGH and 0 < x < WIDE for x, y in self.ui.labels.values()))
        self.assertTrue(set(TEXTS["en"]) == set(TEXTS["fr"]))


if __name__ == "__main__":
    unittest.main()
