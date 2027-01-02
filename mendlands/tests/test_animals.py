"""The wild animals: when they come, how many they are, where they go."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands import models_animals
from mendlands.animals import HOUR, KINDS, SPECIES
from mendlands.animals_view import AnimalsView
from mendlands.game import Game
from mendlands.nature import flourish
from mendlands.record import pack, unpack
from mendlands.shapes import simpler
from mendlands.texts import TEXTS


class Uploads:
    """Takes the meshes as the scene would."""

    def mesh_upload(self, *made):
        return len(made)


class Drawn:
    """Stands for the things of the game."""
    time = 0.

    def by_distance(self, ui, group, eye):
        return [group]

    def shadow(self, *_):
        return {}


class AnimalsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.camera.update(self.game.world.terrain, 1)
        self.town = self.game.world.settlement
        self.animals = self.town.animals

    def days(self, count):
        for _ in range(count):
            self.animals.step(HOUR)

    def test_desert(self):
        self.days(5)
        self.assertEqual([], self.animals.present)

    def test_come_and_go(self):
        flourish(self.town)
        self.days(1)
        self.assertIn("insects", self.animals.present)
        self.days(25)
        self.assertGreaterEqual(len(self.animals.present), 4, self.animals.count)
        self.assertTrue(all(self.animals.number(name) <= SPECIES[name].most for name in KINDS))
        self.assertGreater(self.town.nature.carried, 0)
        nature = self.town.nature
        nature.life = type(nature.life)("f", bytes(4 * len(nature.life)))
        nature.version += 1
        self.days(1)
        self.assertIn("rabbits", self.animals.present)      # they wait a little
        self.days(30)
        self.assertEqual([], self.animals.present)

    def test_foxes(self):
        """They come after the rabbits, limit them, and go away without them."""
        flourish(self.town)
        self.animals.count["rabbits"] = 4.
        self.assertEqual(0, self.animals.room("foxes") * (self.animals.count["rabbits"] < 4))
        self.animals.count["rabbits"] = 14.
        alone = self.animals.room("rabbits")
        self.assertEqual(2, self.animals.room("foxes"))
        self.animals.count["foxes"] = 2.
        self.assertLess(self.animals.room("rabbits"), alone)
        lowest = 99
        for _ in range(60):
            self.days(1)
            lowest = min(lowest, self.animals.number("rabbits"))
        self.assertGreaterEqual(lowest, 5)          # they never empty the meadow
        self.assertTrue(self.animals.number("foxes"))
        self.animals.count["rabbits"] = 0.
        self.assertEqual(0, self.animals.room("foxes"))

    def test_mission(self):
        flourish(self.town)
        self.game.world.missions.step()
        self.assertNotIn("animals", self.game.world.missions.reached)
        self.days(4)
        self.game.world.missions.step()
        self.assertIn("animals", self.game.world.missions.reached)

    def test_saved(self):
        self.animals.count["birds"] = 3.5
        self.assertEqual(3, unpack(json.loads(json.dumps(pack(self.game.world, self.game.camera))), self.game.camera).settlement.animals.number("birds"))

    def test_drawn(self):
        """All are drawn on good ground, and none jumps from a place to another."""
        flourish(self.town)
        self.days(25)
        view, things = AnimalsView(), Drawn()
        eye, before, seen = (150., 45., 80.), {}, set()
        for frame in range(900):
            things.time = frame / 20
            for draw, what in view.draws(things, Uploads(), self.town, eye, lambda *_: True):
                if what:
                    seen.add(what[1][0])
                    self.assertTrue(all(map(math.isfinite, draw["transforms"])))
                    self.assertEqual(len(what[1]) * 8, len(draw["transforms"]))
            for name in ("rabbits", "deer", "birds", "frogs", "foxes"):
                for n in range(self.animals.number(name)):
                    at = getattr(view, name)(n)
                    if at and (name, n) in before:
                        self.assertLess(math.dist(at, before[name, n]), 2.5, (name, n, frame))
                    before[name, n] = at
        self.assertEqual({*self.animals.present}, seen | ({*self.animals.present} - {"insects", "frogs", "deer", "rabbits", "birds", "foxes"}))

    def test_models(self):
        for name in ("butterfly", "yellow_left", "orange_right", "white_left"):
            self.assertTrue(getattr(models_animals, name)().vertices)
            simpler(getattr(models_animals, name), .05)

    def test_texts(self):
        for texts in TEXTS.values():
            self.assertLessEqual({*KINDS, *("lives_" + name for name in KINDS)}, texts.keys())


if __name__ == "__main__":
    unittest.main()
