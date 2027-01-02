"""The contracts with the villages: what is offered, how it is kept, and what a broken one costs."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.contracts import COUNTED, DEALS, RESTS, SHOWN, SIGNED, SULKS
from mendlands.game import Game
from mendlands.land import here
from mendlands.market import GOODS
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.toolbar import ICONS
from mendlands.town_panel import describe
from test_windows import Pointer

DAY = 720


class ContractsTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement
        self.town.meals.portions = 5000.
        for item in self.town.items:
            item.gone |= item.ruin is None
        self.town.road.cleared, self.town.road.firm = set(range(len(here.ROAD_PIECES))), set(here.ROAD_SOFT)
        self.assertIsNone(self.town.build("market", 84., 100., math.pi))
        self.market = self.town.yard.places[-1]
        self.market.done = self.market.plan.effort
        self.town.open_ground()
        self.contracts, self.trade = self.town.contracts, self.town.trade

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.drinking.cask = .3
            world.settlement.step(world.clock.minutes)

    def force(self, name):
        """Sign it, whatever is offered today."""
        self.contracts.signed[name] = [0, self.contracts.day + DEALS[name].days]
        self.contracts.promise()

    def test_deals(self):
        """Each asks for something which exists, and nobody can live on buying what a contract asks for."""
        for name, deal in DEALS.items():
            self.assertTrue(deal.asks in COUNTED or deal.asks in GOODS, name)
            self.assertIn(deal.asks if deal.asks != "seeds" else "gather", ICONS)
            good, gift = GOODS.get(deal.asks), GOODS[deal.gives]
            if good and good.buys:
                worth = deal.credits + gift.sells * deal.gift / gift.lot
                self.assertLess(worth, 1.3 * good.buys * deal.amount / good.lot + 1, name)
            for texts in TEXTS.values():
                self.assertIn("deal_" + name, texts)

    def test_offers(self):
        offers = self.contracts.offers
        self.assertEqual(SHOWN, len(offers))
        self.town.road.firm.clear()
        self.assertEqual("contracts_road", self.contracts.sign(offers[0]))
        self.town.road.firm = set(here.ROAD_SOFT)
        for name in offers[:SIGNED]:
            self.assertIsNone(self.contracts.sign(name))
        self.assertEqual("contracts_full", self.contracts.sign(offers[2]))
        self.assertFalse(set(self.contracts.offers) & set(self.contracts.signed))

    def test_kept(self):
        """The goods are carried to the market, taken by the trader in several visits, and paid once."""
        self.force("glassworks")
        self.town.depot.held["scrap_glass"] = 25
        kits, credits = self.town.machines.kits, self.trade.credits
        self.ticks(2 * DAY)
        self.assertEqual(25, self.contracts.done("glassworks"))
        self.assertEqual(credits, self.trade.credits)
        self.town.depot.held["scrap_glass"] = 40
        self.ticks(3 * DAY)
        self.assertEqual({}, self.contracts.signed)
        self.assertEqual((credits + 14, kits + 1, 1), (self.trade.credits, self.town.machines.kits, self.town.records["contracts"]))
        self.assertEqual(25, sum(place.held.get("scrap_glass", 0) for place in self.town.yard.places) + sum(agent.load.get("scrap_glass", 0) for agent in self.town.agents))
        self.assertEqual(0, self.market.pledged["scrap_glass"])
        self.assertNotIn("glassworks", self.contracts.offers)

    def test_not_sold(self):
        """What is promised is not sold, nor taken back to the store."""
        self.force("glassworks")
        self.market.held["scrap_glass"] = 30
        self.assertEqual(0, self.market.available("scrap_glass"))
        self.assertEqual(10, self.market.lacking("scrap_glass"))
        self.trade.sell("scrap_glass")
        self.trade.exchange()
        self.assertEqual(30, self.contracts.done("glassworks"))

    def test_broken(self):
        self.force("weavers")
        self.ticks((DEALS["weavers"].days + 1) * DAY)
        self.assertEqual(({}, []), (self.contracts.signed, self.contracts.offers))
        self.assertEqual(("contract_broken", "deal_weavers"), self.contracts.news)
        self.ticks(SULKS * DAY)
        self.assertTrue(self.contracts.offers)

    def test_counted(self):
        """Seeds and kits do not go through the market; the good water of the lake is only looked at."""
        for name in ("nursery", "mill"):
            self.force(name)
        self.town.machines.kits = 3
        seeds = sum(self.town.nature.seeds.values())
        self.trade.exchange()
        self.assertEqual({}, self.contracts.signed)
        self.assertEqual((seeds - 15, 3 - 2 + 2), (sum(self.town.nature.seeds.values()), self.town.machines.kits))
        self.assertGreaterEqual(min(self.town.nature.seeds.values()), 0)
        self.force("valley")
        self.contracts.step()
        self.assertIn("valley", self.contracts.signed)
        self.town.lake.good = 3.2
        self.contracts.step()
        self.assertGreater(self.contracts.rests["valley"], 1000 * RESTS)

    def test_saved(self):
        self.force("glassworks")
        self.town.depot.held["scrap_glass"] = 25
        for _ in range(4):
            self.ticks(307)
            state = json.dumps(pack(self.world, self.camera))
            other = unpack(json.loads(state), self.camera)
            self.assertEqual(state, json.dumps(pack(other, self.camera)))
        self.ticks(DAY)
        self.ticks(DAY, other)
        self.assertEqual(json.dumps(pack(self.world, self.camera)), json.dumps(pack(other, self.camera)))
        saved = json.loads(state)
        del saved["contracts"]
        self.assertEqual({}, unpack(saved, self.camera).settlement.contracts.signed)

    def test_window(self):
        self.force("valley")
        for language in TEXTS:
            self.game.open_page("contracts")
            self.game.chosen = "contracts", 0
            window, ui = self.game.windows["contracts"], Pointer(1, 1, 757)
            self.assertTrue(window.draw(ui, translator(language), self.game, self.game.opened, 757 / 600))
            self.assertGreater(min(ui.heights), 0)
            self.assertTrue(describe(translator(language), self.town, ("contracts", 0)))
        # a click on the first offer: 58 + 32 + 92 + 6 + 32 units down, then its button
        name = self.contracts.offers[0]
        window.down = False
        window.draw(Pointer(510, 58 + 32 + 92 + 38 + 64, 757), translator("en"), self.game, self.game.opened, 757 / 600)
        self.assertIn(name, self.contracts.signed)


if __name__ == "__main__":
    unittest.main()
