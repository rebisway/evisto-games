"""The messages of the bar and the window which sums up the commands."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.commands_window import SECTIONS
from mendlands.game import Game, Message
from mendlands.texts import TEXTS, translator
from test_windows import Pointer


class CommandsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()

    def test_window(self):
        """Every line is written in both languages, and all of them fit."""
        self.game.open_page("commands")
        window = self.game.windows[self.game.opened.kind]
        for language, texts in TEXTS.items():
            ui = Pointer(1, 1, 800)
            self.assertTrue(window.draw(ui, translator(language), self.game, self.game.opened, 800 / 600))
            self.assertGreater(min(ui.heights), 0)
            for section, count in SECTIONS:
                for n in range(1, count + 1):
                    key, action = texts[f"command_{section}_{n}"].split("|")
                    self.assertLessEqual({key, action}, {*ui.texts})
                    self.assertTrue(len(key) < 27 and len(action) < 52, (key, action))
                self.assertNotIn(f"command_{section}_{count + 1}", texts)
        self.game.open_page("commands")
        self.assertIsNone(self.game.opened)

    def told(self):
        message = Message()
        self.game.explain(message, translator("en"))
        return message

    def test_silent(self):
        """Nothing is written when there is nothing to tell."""
        message = self.told()
        self.assertEqual((None, ""), (message.line, message.alert))

    def test_told(self):
        self.game.collecting = True
        self.assertIn("left button", self.told().line[0])
        self.game.collecting, self.game.planting, self.game.refused = False, "oak", "steep"
        refused = self.told().line
        self.game.refused = None
        self.assertNotEqual(refused[1], self.told().line[1])
        town = self.game.world.settlement
        town.reason = "parched"
        self.game.message = self.told()
        self.assertTrue(self.game.message.alert)
        self.assertTrue(self.game.urgent)
        town.reason = "after_hours"
        self.assertFalse(self.game.urgent)


if __name__ == "__main__":
    unittest.main()
