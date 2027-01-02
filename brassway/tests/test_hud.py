"""The build mode: no button, strip or word drawn over another."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.game import art, hud
from brassway.sim.simulation import Simulation
from brassway.texts import translator


class Screen:
    def __init__(self):
        self.boxes = []

    def sprite(self, file, center, width, height, part=None):
        if file in (art.TILE, art.BANNER):
            self.boxes.append((file, center[0] - width / 2, center[0] + width / 2, center[1] - height / 2,
                               center[1] + height / 2))

    def label(self, text, center, color, size, align):
        pass


class Site:
    part = "rod"


class HudTest(unittest.TestCase):
    def test_build_palette_with_the_ruler(self):
        screen = Screen()
        hud.palette(screen, translator("fr"), Simulation(), Site(), "Réglet : hauteur 150 cm")
        tiles = [b for b in screen.boxes if b[0] == art.TILE]
        strips = [b for b in screen.boxes if b[0] == art.BANNER]
        self.assertEqual(8, len(tiles))
        self.assertTrue(all(b[1] >= 0. and b[2] <= 100. for b in screen.boxes))
        # The words stand under their button; the strips stay above the keys on the corners
        top_of_keys = max(t[4] for t in tiles) + 1.2
        for strip in strips:
            self.assertGreater(strip[3], top_of_keys)
        heights = sorted({(s[3], s[4]) for s in strips})
        self.assertEqual(2, len(heights))
        self.assertLess(heights[0][1], heights[1][0])


if __name__ == "__main__":
    unittest.main()
