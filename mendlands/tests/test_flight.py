"""In flight: a double click brings the eye close to a place, and nothing takes it under the ground."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import HIGHEST, NEAREST, Camera
from mendlands.flight import DOUBLE, LASTS, DoubleClick
from mendlands.game import Game
from mendlands.model import World
from mendlands.visit import BEYOND, LOW, SHORT, TOP, Visit


class Keys:
    """What the visit asks of `ui`."""
    def __init__(self, *held, wheel=0):
        self.held, self.notches = held, wheel

    def key_down(self, name):
        return name in self.held

    def wheel(self):
        return self.notches


class FlightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.town = World().settlement
        cls.terrain = cls.town.terrain

    def above(self):
        camera = Camera(262, 262)
        camera.update(self.terrain, 1)
        return camera

    def flying(self):
        visit = Visit()
        visit.take_off(self.above())
        return visit

    def test_two_quick_presses(self):
        double = DoubleClick()
        self.assertIsNone(double.press(True, (1, 2), 5.))
        self.assertIsNone(double.press(True, (1, 2), 5.1))      # still held
        double.press(False, (3, 4), 5.15)
        self.assertEqual((1, 2), double.press(True, (3, 4), 5.2))
        double.press(False, None, 5.25)
        self.assertIsNone(double.press(True, (3, 4), 5.3))      # a third one begins again
        double.press(False, None, 5.4)
        self.assertIsNone(double.press(True, (3, 4), 5.4 + DOUBLE))

    def test_comes_close_from_above(self):
        camera = self.above()
        camera.fly_to(120, 90)
        distances = []
        for _ in range(int(60 * LASTS) + 2):
            camera.update(self.terrain, 1 / 60)
            distances.append(camera.distance)
        self.assertIsNone(camera.approach)
        self.assertEqual(sorted(distances, reverse=True), distances)
        self.assertLess(math.dist((camera.x, camera.z), (120, 90)), .01)
        self.assertLess(camera.distance, 20)
        for _ in range(4):
            camera.fly_to(120, 90)
            camera.update(self.terrain, LASTS)
        self.assertAlmostEqual(NEAREST, camera.distance)

    def test_the_player_takes_over(self):
        camera = self.above()
        camera.fly_to(120, 90)
        camera.update(self.terrain, .3)
        camera.update(self.terrain, .01, ahead=1)
        self.assertIsNone(camera.approach)
        self.assertGreater(camera.distance, 30)

    def test_flies_where_it_looks(self):
        visit = self.flying()
        before = visit.camera.eye
        aim = visit.ahead(self.terrain)
        self.assertLess(math.dist(aim, (262, 262)), 12)         # what the camera above was turned to
        visit.update(Keys("w"), self.town, 1, 0, .1)
        self.assertLess(math.dist(visit.camera.eye[::2], aim), math.dist(before[::2], aim))
        self.assertIsNone(visit.person(self.town))

    def test_ends_in_front_of_the_place(self):
        for x, z in ((120, 90), (262, 262), (425, 205)):
            visit = self.flying()
            visit.fly_to(self.terrain, x, z)
            for _ in range(int(60 * LASTS) + 2):
                visit.update(Keys(), self.town, 1, 0, 1 / 60)
            aim = x, self.terrain.height(x, z) + 1, z
            self.assertIsNone(visit.approach)
            self.assertLess(math.dist(visit.camera.eye, aim), SHORT + 4)
            way = [(a - b) / math.dist(aim, visit.camera.eye) for a, b in zip(aim, visit.camera.eye)]
            self.assertGreater(sum(a * b for a, b in zip(way, visit.camera.ahead)), .95)

    def test_stays_over_the_ground(self):
        visit = self.flying()
        visit.camera.rise = -1.2
        for n in range(1500):
            if n % 100 == 0:
                visit.camera.yaw += 1
            visit.update(Keys("w", "shift", wheel=n % 300 > 290), self.town, 1, 0, .05)
            x, y, z = visit.camera.eye
            self.assertGreaterEqual(y, self.terrain.ground(x, z) + LOW - 1e-6)
            self.assertLessEqual(y, self.terrain.ground(x, z) + TOP + 1e-6)
            self.assertTrue(all(-BEYOND <= v <= self.terrain.size_m + BEYOND for v in (x, z)))

    def test_back_above_the_same_place(self):
        visit, camera = self.flying(), self.above()
        visit.camera.x, visit.camera.z = 100., 120.
        visit.next_view(self.town, camera, None)
        self.assertIsNone(visit.view)
        self.assertEqual((100., 120.), (camera.x, camera.z))



class Held:
    """The right button of the mouse, as capture_mouse gives it: the moves of the frames to come."""
    def __init__(self, *moves):
        self.moves, self.captured = list(moves), True

    def capture_mouse(self, enabled=True, button="left"):
        self.captured = self.captured and enabled
        return self.moves.pop(0) if enabled and self.moves else None


class TurnTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.chosen = "item", 0

    def test_turned(self):
        """Held, the button turns the view, tilts it within its bounds, and keeps what is chosen."""
        camera, ui = self.game.camera, Held(*[(.02, -.01, False, True)] * 10, (0., 0., False, False))
        yaw, pitch = camera.yaw, camera.pitch
        while ui.moves:
            self.game.turn_view(ui)
        self.assertGreater(camera.yaw, yaw + .5)
        self.assertGreater(camera.pitch, pitch + .1)
        self.assertLessEqual(camera.pitch, HIGHEST)
        self.assertFalse(ui.captured)
        self.assertEqual(("item", 0), self.game.chosen)

    def test_short_click(self):
        """Without a move, it puts away what is in the hand, as before."""
        camera, ui = self.game.camera, Held((0., .001, False, True), (0., 0., False, False))
        yaw = camera.yaw
        while ui.moves:
            self.game.turn_view(ui)
        self.assertEqual((yaw, None), (camera.yaw, self.game.chosen))


if __name__ == "__main__":
    unittest.main()
