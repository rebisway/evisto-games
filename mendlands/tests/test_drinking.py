"""Drinking water: thirst, the filter, its sand and its charcoal, and that no water is made nor lost."""
import json
import unittest

import test_water
from mendlands.camera import Camera
from mendlands.chores import Boil, Drink
from mendlands.drinking import HOLDS, MEDIA, PARCHED, POT, WORST
from mendlands.record import pack, unpack

DAY = 720


class DrinkingTest(unittest.TestCase):
    run_ticks, again = (getattr(test_water.WaterTest, name) for name in ("run_ticks", "again"))

    def setUp(self):
        test_water.WaterTest.setUp(self)
        test_water.WaterTest.buckets(self, 0)
        self.shop, self.drinking = self.town.yard.workshops[0], self.town.drinking
        self.barrels = self.town.watering.barrels

    def test_drinks(self):
        self.run_ticks(3 * DAY)
        self.assertTrue(all(agent.thirst < PARCHED for agent in self.town.agents))
        drunk = HOLDS - self.drinking.cask
        self.assertAlmostEqual(3 * 3 * .02, drunk + sum(agent.thirst for agent in self.town.agents))

    def test_parched(self):
        """Without a filter the cask is empty after some days; they work slower, and go on."""
        self.run_ticks(8 * DAY)
        self.assertEqual("parched", self.town.reason)
        self.assertTrue(all(PARCHED <= agent.thirst <= WORST for agent in self.town.agents))

    def test_filter_made(self):
        """One order asks for the sand and the charcoal, then the cask stays full."""
        self.shop.held = {"scrap_metal": 6, "gravel": 12, "scrap_wood": 15}
        self.assertTrue(self.town.yard.order(self.shop, "filter"))
        self.assertEqual(["sand", "charcoal", "filter"], self.shop.orders)
        lit = False
        for _ in range(DAY):
            self.run_ticks(1)
            lit |= self.town.fire and self.town.working
        self.assertTrue(lit)
        self.assertEqual(1, self.shop.made["filter"])
        self.run_ticks(8 * DAY)
        self.assertGreater(self.drinking.cask, HOLDS / 2)
        self.assertNotEqual("parched", self.town.reason)

    def test_no_water_lost(self):
        self.shop.made["filter"] = 1
        before = self.barrels.volume
        for _ in range(90):
            self.drinking.step(1 / 30)
        self.assertAlmostEqual(before, self.barrels.volume + self.drinking.clear)
        self.assertAlmostEqual(MEDIA, self.drinking.media + self.drinking.clear)
        self.drinking.cask = 0.
        boil = self.drinking.to_boil()
        boil.begin()
        self.assertIsNone(self.drinking.to_boil())
        boil.fill()
        boil.give_up()
        self.assertAlmostEqual(before, self.barrels.volume + self.drinking.clear)
        boil.full = False
        boil.begin()
        boil.fill()
        boil.finish()
        self.assertAlmostEqual(POT, self.drinking.cask)

    def test_worn(self):
        """A worn filter gives its metal back, the rest is waste."""
        self.shop.made["filter"] = 1
        self.drinking.step(.01)
        self.drinking.media = .0001
        count = len(self.town.items)
        self.run_ticks(1)
        self.assertEqual(0, self.shop.made["filter"])
        self.assertEqual({"scrap_metal": 6, "inert_residue": 15}, {item.kind: item.kg for item in self.town.items[count:]})

    def test_saved(self):
        self.shop.made["filter"] = 1
        self.drinking.cask = .1
        for kind in (Boil, Drink):
            for _ in range(DAY):
                if any(isinstance(agent.item, kind) for agent in self.town.agents):
                    break
                self.run_ticks(1)
            else:
                self.fail(kind)
            again = self.again()
            for _ in range(150):
                self.run_ticks(1)
                self.run_ticks(1, again)
            kept, found = pack(self.world, self.camera), pack(again, self.camera)
            for name in ("agents", "drinking", "barrels"):
                self.assertEqual(kept[name], found[name])

    def test_old_game(self):
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        del saved["drinking"]
        for agent in saved["agents"]:
            del agent["thirst"]
        self.assertEqual(HOLDS, unpack(saved, Camera(0, 0)).settlement.drinking.cask)


if __name__ == "__main__":
    unittest.main()
