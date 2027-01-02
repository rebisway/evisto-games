"""Settings: kept between games, safe against anything kept, applied to the mouse."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.game.settings import KEY, Settings
from brassway.texts import translator


class Store:
    def __init__(self, data=None):
        self.data = data or {}


class SettingsTest(unittest.TestCase):
    def test_kept_and_applied(self):
        ui, settings = Store(), Settings()
        settings.cycle(ui, "mouse")
        settings.cycle(ui, "invert")
        other = Settings()
        other.read(ui)
        across, down = other.look(1., 1.)
        self.assertEqual((1.6, -1.6), (across, down))

    def test_nonsense_is_ignored(self):
        settings = Settings()
        for kept in ("x", {"effects": 7, "mouse": None}):
            settings.read(Store({KEY: kept}))
        self.assertEqual((60, 100, "normal", False), (settings["music"], settings["effects"], settings["mouse"], settings["invert"]))

    def test_labels_in_both_languages(self):
        for language in ("fr", "en"):
            for name in ("music", "effects", "mouse", "invert"):
                self.assertNotIn("set_", Settings().label(translator(language), name))


if __name__ == "__main__":
    unittest.main()
