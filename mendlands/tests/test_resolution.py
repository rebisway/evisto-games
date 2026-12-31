"""How the picture gets smaller when the frames are slow, and sharp again."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.game import SCENE_SHAPE, Game
from mendlands.quality import LEVELS
from mendlands.resolution import HELD, LONGEST, SOON, STEPS, WAIT, WINDOW, Resolution
from mendlands.texts import translator
from mendlands.window import SHARE

LEAST = STEPS[-1]


class ResolutionTest(unittest.TestCase):
    def setUp(self):
        self.sharp = Resolution()

    def play(self, windows, cost, least=LEAST):
        """Values seen; `cost` gives the seconds of a frame from the part of the pixels worked out."""
        seen = []
        for _ in range(windows * WINDOW):
            self.sharp.watch(max(1 / 60, cost(self.sharp.value ** 2)), least)
            if not seen or seen[-1] != self.sharp.value:
                seen.append(self.sharp.value)
        return seen

    def test_smooth(self):
        self.assertEqual([1.], self.play(50, lambda pixels: 1 / 60))

    def test_heavy(self):
        """As small as needed, and no more."""
        self.assertEqual([1., .85], self.play(WAIT, lambda pixels: .021 * pixels))
        self.sharp.restart()
        self.assertEqual([1., .85, .7], self.play(WAIT, lambda pixels: .030 * pixels))

    def test_least_of_a_level(self):
        self.assertEqual([1., .85], self.play(20, lambda pixels: .030 * pixels, .85))
        self.sharp.step = len(STEPS) - 1
        self.sharp.watch(1 / 60, .85)
        self.assertEqual(.85, self.sharp.value)
        for level in LEVELS:
            self.assertIn(level.least, STEPS)

    def test_other_reasons(self):
        """The pixels are not what is slow, or the screen shows 50 frames a second: the picture stays sharp most of the time."""
        seen = [self.sharp.value for _ in range(4 * HELD * WINDOW) if self.sharp.watch(1 / 50, LEAST) is None]
        self.assertGreater(seen.count(1.) / len(seen), .85)

    def test_sharp_again(self):
        self.play(WAIT, lambda pixels: .030 * pixels)
        self.play(4 * WAIT, lambda pixels: 1 / 60)
        self.assertEqual(1., self.sharp.value)
        self.assertEqual(WAIT, self.sharp.wait)

    def test_fewer_and_fewer_tries(self):
        first, last = (len(self.play(300, lambda pixels: .021 * pixels)) for _ in range(2))
        self.assertLess(last, first)
        self.assertEqual(LONGEST, self.sharp.wait)

    def test_card_known(self):
        """The time of the graphics card tells at once whether the pixels are what is slow, and when there is room again."""
        def play(windows, seconds, card):
            for _ in range(windows * WINDOW):
                self.sharp.watch(max(seconds, card * self.sharp.value ** 2 / 1000), LEAST, card * self.sharp.value ** 2)
            return self.sharp.value
        self.assertEqual(1., play(20, 1 / 45, 6.))          # the processor is late, not the card
        self.assertEqual(LEAST, play(4, 1 / 60, 30.))
        self.assertEqual(1., play(2 * SOON + 1, 1 / 60, 9.))
        self.sharp.wait, self.sharp.tried, self.sharp.easy = LONGEST, False, 0
        self.sharp.step = 1
        self.assertEqual(.85, play(LONGEST - 1, 1 / 60, 15.))   # no room for more: it waits

    def test_one_slow_frame(self):
        for n in range(20 * WINDOW):
            self.sharp.watch(.2 if n % WINDOW == 7 else 1 / 60, LEAST)
        self.assertEqual(1., self.sharp.value)


class Box:
    """Stands for the ui: a question which is answered."""

    def __init__(self, answer=None):
        self.answer = answer

    def message_box(self, title, text, buttons, fixed=False):
        return None if self.answer is None else buttons[self.answer]


class AsideTest(unittest.TestCase):
    def test_not_hidden(self):
        """What a window shows is seen in the middle of what it leaves of the scene."""
        game = Game()
        camera = game.camera
        self.assertEqual(0., game.aside)
        game.open_page("journal")
        for yaw in (30., 200.):
            game.stand(90., 110., 40., yaw, 30.)
            right = math.cos(camera.yaw), -math.sin(camera.yaw)
            side = (90. - camera.x) * right[0] + (110. - camera.z) * right[1]
            wide = 2 * camera.distance * math.tan(math.radians(camera.fov / 2)) / SCENE_SHAPE
            self.assertAlmostEqual((1 - SHARE) / 2, .5 + side / wide, 2)


class NewGameTest(unittest.TestCase):
    def test_question(self):
        """Nothing is lost before the first button is chosen."""
        game, tr = Game(), translator("fr")
        world = game.world
        game.ask(Box(0), tr)
        self.assertIs(world, game.world)
        game.asking = True
        game.ask(Box(), tr)
        self.assertTrue(game.asking)
        game.ask(Box(1), tr)
        self.assertFalse(game.asking)
        self.assertIs(world, game.world)
        game.asking = True
        game.ask(Box(0), tr)
        self.assertFalse(game.asking)
        self.assertIsNot(world, game.world)


if __name__ == "__main__":
    unittest.main()
