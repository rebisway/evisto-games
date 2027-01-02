"""The scenes: their views, their captions, how they end, and when they begin."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.film import STOP, Film, arrival, finale, mission
from mendlands.game import Game
from mendlands.journal import moments
from mendlands.missions import QUARRY
from mendlands.nature import flourish
from mendlands.texts import TEXTS


class FilmTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.town = self.game.world.settlement

    def play(self, shots):
        """Every caption is written, and the eye always stays above the ground. Gives the seconds of the scene."""
        film, terrain, time = Film(shots), self.game.world.terrain, 0.
        while not film.over:
            for texts in TEXTS.values():
                self.assertIn(film.shot.text, texts)
            film.step(terrain, .1)
            time += .1
            if not film.over:
                x, y, z = film.camera.eye
                self.assertGreater(y, terrain.ground(x, z) + 1)
        return time

    def test_arrival(self):
        self.assertTrue(100 < self.play(arrival()) < 170)
        film, places = Film(arrival()), []
        while not film.over:
            film.step(self.game.world.terrain, .1)
            if film.truck:
                places.append(film.truck)
        self.assertAlmostEqual(STOP, places[-1][3])
        self.assertTrue(all(a[3] <= b[3] for a, b in zip(places, places[1:])))
        self.assertLess(places[-1][0], 4)           # before the stones

    def test_time_to_read(self):
        """Each caption stays long enough for a quiet reader, in both languages."""
        for shot in arrival():
            for texts in TEXTS.values():
                self.assertGreater(shot.seconds, 1.3 + len(texts[shot.text]) / 17, shot.text)

    def test_skipped(self):
        """A click goes through the shots of the first scene, and past the last one; it ends the others at once."""
        film = Film(arrival())
        self.assertTrue(film.steps)
        self.assertFalse(Film(mission(self.town, "road")).steps)
        for n in range(len(film.shots)):
            film.step(self.game.world.terrain, .1)
            self.assertEqual(n, film.number)
            film.skip()
        film.step(self.game.world.terrain, .1)
        self.assertTrue(film.over)

    def test_missions(self):
        for grown in (False, True):
            for each in QUARRY:
                self.assertLess(self.play(mission(self.town, each.name)), 11)
            flourish(self.town, count=60)
        self.assertEqual(len(QUARRY), self.game.world.missions.count)        # none is only to come any more

    def test_finale(self):
        entries = [[moment.name, 0, list(moment.view(self.town))] for moment in moments()]
        bare, full = self.play(finale(self.town, {}, entries)), self.play(finale(self.town, {moment.name: b"" for moment in moments()}, entries))
        self.assertTrue(30 <= bare < full <= 65, (bare, full))

    def test_waits_for_the_player(self):
        game = self.game
        game.due, game.placing = "road", "storage"
        game.begin_scene()
        self.assertIsNone(game.film)
        game.placing = None
        game.begin_scene()
        self.assertEqual(("road", None), (game.film.name, game.due))

    def test_the_last_one(self):
        missions = self.game.world.missions
        missions.reached = {goal.name for each in QUARRY for goal in each.goals}
        self.game.due = "free"
        self.game.begin_scene()
        self.assertGreater(len(self.game.film.shots), 4)
        self.assertTrue(math.isfinite(self.game.film.fade))


if __name__ == "__main__":
    unittest.main()
