"""The shelter and the newcomers: who can come, where they sleep, and a saved game which goes on the same."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.agents import MOST
from mendlands.arrivals import EVERY, HOUR
from mendlands.camp import SEATS
from mendlands.game import Game
from mendlands.people import LOOKS
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.toolbar import ICONS
from mendlands.walker import VISITOR
from test_windows import Pointer

SHELTERS = (84., 98.), (72., 104.)


class ArrivalsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.arrivals = self.town.arrivals

    def tick(self, world=None):
        world = world or self.world
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)
        world.missions.step()

    def until(self, minutes):
        while self.world.clock.minutes < minutes:
            self.tick()

    def shelter(self, at=SHELTERS[0]):
        self.assertIsNone(self.town.build("shelter", *at, math.pi))
        place = self.town.yard.places[-1]
        place.done = place.plan.effort
        return place

    def ready(self):
        """All that newcomers ask for."""
        self.shelter()
        self.town.drinking.media, self.town.watering.barrels.volume = .6, .6
        next(item for item in self.town.items if item.ruin is not None).marked = True

    def test_everybody_has_a_look(self):
        self.assertEqual((MOST, MOST + 1, MOST), (VISITOR, len(LOOKS), len(SEATS)))
        self.assertLessEqual({f"person{n}" for n in range(MOST)}, set(ICONS))

    def test_built(self):
        """The founders build it with what they have and what lies on the road."""
        self.assertIsNone(self.town.build("shelter", *SHELTERS[0], math.pi))
        self.town.brush((66, 110), (80, 130), 20)
        self.until(3 * 1440)
        self.assertTrue(self.town.yard.places[-1].built)
        self.assertEqual(6, self.arrivals.beds)

    def test_nobody_without_a_bed(self):
        self.until(2 * EVERY)
        self.assertEqual(3, len(self.town.agents))
        self.assertFalse(self.arrivals.conditions["free_bed"])

    def test_every_condition_counts(self):
        self.ready()
        self.assertGreater(self.arrivals.room, 0)
        self.arrivals.welcome = False
        self.assertEqual(0, self.arrivals.room)
        self.arrivals.welcome = True
        self.town.drinking.media = self.town.drinking.clear = self.town.drinking.cask = 0.
        self.assertEqual(0, self.arrivals.room)
        self.town.drinking.cask = .3
        self.assertEqual(2, self.arrivals.room)         # .30 m³ for five, .36 for six
        for item in self.town.items:
            item.marked = False
        self.assertEqual(0, self.arrivals.room)

    def test_wait(self):
        self.town.minutes = 8 * 60
        self.assertEqual(EVERY + 60, self.arrivals.wait)
        self.town.minutes = HOUR + EVERY - 10
        self.assertEqual(10, self.arrivals.wait)

    def test_they_come_and_sleep_inside(self):
        self.ready()
        self.until(HOUR + EVERY - 2)
        self.town.drinking.media, self.town.watering.barrels.volume = .6, .6
        next(item for item in self.town.items if item.ruin is not None and not item.gone).marked = True
        self.assertEqual(3, len(self.town.agents))
        self.tick()
        self.assertGreater(len(self.town.agents), 3)
        self.assertEqual(tuple(agent.name for agent in self.town.agents[3:]), self.arrivals.news)
        self.game.guide.watch(self.world.missions, self.arrivals, .1)
        self.assertIn("Omar", self.game.guide.line(translator("fr"), self.world.missions)[0])
        self.assertTrue(all(agent.route for agent in self.town.agents[3:]))
        before = len(self.town.agents)
        self.tick()
        self.assertEqual(before, len(self.town.agents))
        self.until(HOUR + EVERY + 17 * 60)                  # the middle of the night
        self.assertEqual([n >= 3 for n in range(before)], [self.arrivals.indoors(agent) for agent in self.town.agents])

    def test_never_too_many(self):
        for at in SHELTERS:
            self.shelter(at)
        while len(self.town.agents) < MOST:
            self.arrivals.enter(0)
        self.assertEqual((0, True, MOST), (self.arrivals.room, self.arrivals.full, self.arrivals.beds))

    def test_saved(self):
        self.ready()
        self.arrivals.enter(0)
        self.arrivals.enter(1)
        self.arrivals.welcome = False
        for _ in range(40):
            self.tick()
        again = unpack(json.loads(json.dumps(pack(self.world, self.camera))), self.camera)
        self.assertEqual((5, False), (len(again.settlement.agents), again.settlement.arrivals.welcome))
        for _ in range(200):
            self.tick()
            self.tick(again)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(again, self.camera)))
        saved = pack(self.world, self.camera)
        saved["places"] = []                                # nobody without a bed
        self.assertRaises(ValueError, unpack, saved, self.camera)

    def test_window(self):
        place = self.shelter()
        for language in TEXTS:
            for count in (3, 6):
                while len(self.town.agents) < count:
                    self.arrivals.enter(0)
                self.game.open(place)
                self.assertTrue(self.game.windows["shelter"].draw(Pointer(1, 1, 757), translator(language), self.game, place, 757 / 600))


if __name__ == "__main__":
    unittest.main()
