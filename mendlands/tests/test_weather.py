"""The showers, the thunderstorms, the dry spells and the sandstorms, and what they do."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.game import Game
from mendlands.record import pack, unpack
from mendlands.sky import Weather as Sky
from mendlands.texts import TEXTS, translator
from mendlands.weather import BLOWS, CALM, CYCLE, FIRST, HEAVY, LONG, QUIET, SHELTERED, SPELL, dry, raining, shower, thunder

DAY = 720


class WeatherTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world = self.game.world
        self.town = self.world.settlement
        self.game.camera.update(self.world.terrain, 1)
        self.weather, self.seed = self.town.weather, self.town.nature.seed

    def until(self, wanted):
        """Let time pass up to a minute of the game."""
        while self.world.clock.minutes < wanted:
            self.world.clock.tick += 1
            self.town.step(self.world.clock.minutes)

    def test_year(self):
        """Rain comes often enough, never during a dry spell, and every spell has its length."""
        days = range(200)
        wet, parched = [day for day in days if shower(self.seed, day) is not None], [day for day in days if dry(self.seed, day)]
        self.assertIn(FIRST, wet)
        self.assertFalse({*wet} & {*parched})
        self.assertTrue(.2 < len(wet) / 200 < .4)
        self.assertGreaterEqual(min(parched), CALM)
        self.assertAlmostEqual(200 * SPELL / CYCLE, len(parched), delta=SPELL + 2)
        storms = [day for day in days if thunder(self.seed, day)]
        self.assertTrue(4 < len(storms) < len(wet) / 2)
        self.assertTrue(all(raining(self.seed, day * 1440 + shower(self.seed, day) + LONG) for day in wet))

    def rained(self, day):
        """m³ a basin has received on a day."""
        self.town.minutes = day * 1440 + shower(self.seed, day)
        total = 0
        for _ in range(LONG // 2):
            self.town.minutes += 2
            total += self.weather.water
        return total

    def test_thunderstorm(self):
        usual = next(day for day in range(2, 99) if shower(self.seed, day) is not None and not thunder(self.seed, day))
        heavy = next(day for day in range(2, 99) if thunder(self.seed, day))
        self.assertAlmostEqual(HEAVY, self.rained(heavy) / self.rained(usual))

    def test_sandstorm(self):
        """It slows the work, comes and goes softly, and never blows over a living land."""
        self.assertIsNone(self.weather.sand)
        self.weather.sand = 600
        self.town.minutes = 5 * 1440 + 600 + BLOWS // 2
        self.assertEqual(1, self.weather.storm)
        self.assertLess(self.weather.pace, .7)
        self.town.minutes = 5 * 1440 + 600 + BLOWS + 2
        self.assertEqual((0, 1), (self.weather.storm, self.weather.pace))
        blown = {False: 0, True: 0}
        for alive in blown:
            self.town.nature.living = SHELTERED if alive else 0.
            for day in range(QUIET, 150):
                self.weather.step(day * 1440)
                blown[alive] += self.weather.sand is not None
        self.assertEqual(0, blown[True])
        self.assertTrue(10 < blown[False] < 45, blown)

    def test_saved(self):
        self.until(3 * 1440 + 30)
        self.weather.sand = 660
        other = unpack(json.loads(json.dumps(pack(self.world, self.game.camera))), self.game.camera)
        self.assertEqual(660, other.settlement.weather.sand)
        saved = pack(self.world, self.game.camera)
        del saved["weather"]
        self.assertIsNone(unpack(saved, self.game.camera).settlement.weather.sand)

    def test_sky(self):
        """The picture goes from a weather to another without passing by a third one."""
        sky = Sky()
        for _ in range(200):
            self.assertLessEqual(sky.update(1., .05), 1)
        self.assertAlmostEqual(1.5, sky.update(1.5, .05))
        self.assertLessEqual(sky.update(0., .05), 1)
        flashes = [sky.flash(True, .02) for _ in range(5000)]
        self.assertTrue(20 < sum(flashes) < 200, sum(flashes))
        self.assertTrue(sky.rolls)
        self.assertFalse(any(sky.flash(False, .02) for _ in range(500)))

    def test_told(self):
        for tr in map(translator, TEXTS):
            self.weather.sand = 600
            self.town.minutes = 5 * 1440 + 660
            self.assertTrue(self.game.sky(tr))
            self.weather.sand = None
            for name, value in (("dry_begins", 4), ("sand_comes", 0), ("thunder_comes", 0)):
                self.assertTrue(tr(name, value))


if __name__ == "__main__":
    unittest.main()
