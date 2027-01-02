"""The road, the market and the soiled terrace."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from mendlands.chores import Haul
from mendlands.game import Game
from mendlands.land import here
from mendlands.market import CREDITS, GOODS, MOST, SOILED
from mendlands.missions import QUARRY
from mendlands.pollution import CLEAN, WORST
from mendlands.record import pack, unpack
from mendlands.texts import TEXTS, translator
from mendlands.town_panel import describe, doing, growing
from test_windows import Pointer

GOALS = {goal.name: goal for mission in QUARRY for goal in mission.goals}

DAY = 720


class TradeTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera = self.game.world, self.game.camera
        self.camera.update(self.world.terrain, 1)
        self.town = self.world.settlement

    def ticks(self, count, world=None):
        world = world or self.world
        for _ in range(count):
            world.clock.tick += 1
            world.settlement.step(world.clock.minutes)
            world.missions.step()

    def again(self):
        return unpack(json.loads(json.dumps(pack(self.world, self.camera))), self.camera)

    def reopen(self):
        self.town.road.cleared, self.town.road.firm = set(range(len(here.ROAD_PIECES))), set(here.ROAD_SOFT)

    def market(self):
        for item in self.town.items:
            item.gone |= item.ruin is None and math.dist((item.x, item.z), (85, 105)) < 22
        self.assertIsNone(self.town.build("market", 84., 100., math.pi))
        place = self.town.yard.places[-1]
        place.done = 999
        self.town.open_ground()
        return place

    # --- road

    def test_road_reopened(self):
        """One order: the waste is collected, the stones cleared, the soft stretch firmed up."""
        town = self.town
        self.assertGreater(len(here.ROAD_PIECES) * 4, 100)
        self.assertFalse(town.road.open)
        town.work_on(town.road)
        for day in range(9):
            for _ in range(DAY // 4):
                self.ticks(4)
                for agent in town.agents:
                    doing(translator("fr"), town, agent)
            if town.road.open:
                break
        self.assertTrue(town.road.open, (day, town.road.pack(), town.reason, dict(town.depot.held)))
        self.assertLessEqual({"road_cleared", "road_firm"}, self.world.missions.reached)

    def test_nothing_on_the_road(self):
        x, z = here.ROAD_PIECES[8][:2]
        self.assertEqual("on_road", self.town.build("garden", x, z, 0.))
        self.assertEqual("taken", self.town.sow("oak", x, z))
        self.assertEqual("on_road", self.town.dig(x, z))

    # --- market

    def test_no_visit_without_road(self):
        self.market()
        self.ticks(DAY)
        self.assertEqual(0, self.town.records["exchanges"])

    def test_exchange(self):
        market, trade = self.market(), self.town.trade
        self.reopen()
        self.town.depot.held = {"scrap_metal": 45, "board": 10}
        self.assertTrue(trade.sell("scrap_metal", 2))
        self.assertFalse(trade.sell("gravel"))
        self.assertFalse(trade.sell("scrap_metal", MOST))
        portions, seeds = self.town.meals.portions, sum(self.town.nature.seeds.values())
        self.assertTrue(trade.buy("meals") and trade.buy("charcoal") and trade.buy("seeds"))
        self.assertEqual(CREDITS - 48, trade.credits)
        self.ticks(DAY // 2)
        self.assertEqual(20, 45 - sum(place.held.get("scrap_metal", 0) for place in self.town.yard.places) - self.town.carried)
        self.assertGreater(trade.credits, CREDITS - 48)
        self.assertEqual(seeds + 5, sum(self.town.nature.seeds.values()))
        self.assertGreater(self.town.meals.portions, portions - 6)
        self.assertEqual(1, self.town.records["exchanges"])
        self.assertFalse(market.sales)
        self.assertLess(trade.price("scrap_metal", True), GOODS["scrap_metal"].sells + 1)
        self.ticks(DAY)
        self.assertEqual(1, self.town.records["exchanges"])        # nothing more to exchange

    def test_order_taken_back(self):
        trade = self.town.trade
        self.assertFalse(trade.sell("board") or trade.buy("board"))
        self.market()
        self.assertTrue(trade.buy("board"))
        trade.give_back("board")
        trade.give_back("board")
        self.assertEqual((CREDITS, 0), (trade.credits, trade.bought["board"]))
        for _ in range(4):
            trade.buy("charcoal")
        self.assertEqual(MOST, trade.bought["charcoal"])

    def test_back_while_carried(self):
        """The load of an order which is taken back is still welcome, in a saved game too."""
        self.market()
        self.town.trade.sell("scrap_metal")
        for _ in range(DAY):
            self.ticks(1)
            if any(isinstance(agent.item, Haul) or agent.load.get("scrap_metal") for agent in self.town.agents):
                break
        self.town.trade.sell("scrap_metal", -1)
        world = self.again()
        self.ticks(DAY, world)
        self.ticks(DAY)

    def test_trader_walks(self):
        self.market()
        self.reopen()
        seen = set()
        self.town.trade.buy("meals")
        for _ in range(DAY):
            self.ticks(1)
            here = self.town.trade.visitor
            seen.add(here.state)
            if self.town.trade.here:
                self.assertTrue(self.world.terrain.cell(*here.place(.5)[:2]))
        self.assertEqual({"away", "walk", "trade"}, seen)

    # --- soiled terrace

    def test_leaks(self):
        worst, poor = sum(risk > WORST for risk in self.town.soil.first), sum(CLEAN < risk <= WORST for risk in self.town.soil.first)
        self.assertTrue(5 <= worst <= 10 and 3 <= poor <= 9, (worst, poor))
        self.assertTrue(all(self.town.paths.far(spot) < math.inf for spot in here.SOILED_SPOTS))
        self.assertEqual("soiled", self.town.sow("oak", *here.SOILED_SPOTS[max(range(24), key=lambda n: self.town.soil.first[n])]))

    def test_treated(self):
        """Study, digging, compost, then the trader takes the earth away."""
        self.market()
        self.reopen()
        soil = self.town.soil
        self.town.depot.held["organic_waste"] = 40
        self.town.work_on(soil)
        for _ in range(9 * DAY):
            self.ticks(1)
        self.assertTrue(soil.done, (list(soil.risk), soil.fed, self.town.reason))
        self.assertLessEqual({"surveyed", "removed", "healthy", "treated"}, self.world.missions.reached)
        self.assertEqual(self.town.records["treated"], 16 * sum(risk > WORST for risk in self.town.soil.first))
        self.assertFalse(any(place.held.get(SOILED) for place in self.town.yard.places))
        self.assertIsNone(self.town.sow("birch", *here.SOILED_SPOTS[0]))

    # --- saved games, windows

    def test_saved(self):
        self.market()
        self.town.road.cleared = {1, 2}
        self.town.work_on(self.town.road)
        self.town.work_on(self.town.soil)
        self.town.trade.sell("scrap_metal")
        self.town.trade.buy("meals")
        self.town.depot.held["gravel"] = 60
        for _ in range(40):
            self.ticks(9)
            world = self.again()
            town = world.settlement
            for name in ("road", "soil", "trade", "animals"):
                self.assertEqual(json.dumps(getattr(self.town, name).pack()), json.dumps(getattr(town, name).pack()))
            self.assertEqual([type(agent.item) for agent in self.town.agents], [type(agent.item) for agent in town.agents])
            self.assertEqual(self.town.road.busy, town.road.busy)

    def test_older_game(self):
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        for name in ("road", "soil", "trade", "animals"):
            del saved[name]
        self.assertEqual(CREDITS, unpack(saved, self.camera).settlement.trade.credits)

    def test_shown(self):
        market = self.market()
        self.town.soil.known.update(range(24))
        self.game.open(market)
        for language in TEXTS:
            tr = translator(language)
            for y in range(100, 700, 23):
                for x in (337, 397, 509, 569):
                    ui, window = Pointer(x, y, 750), self.game.windows["market"]
                    window.down = False
                    self.assertTrue(window.draw(ui, tr, self.game, market, 1.25))
            describe(tr, self.town, ("place", 1))
            for x, z in (*(piece[:2] for piece in here.ROAD_PIECES), *here.SOILED_SPOTS):
                self.assertTrue(growing(tr, self.town, x, z))
        self.assertGreaterEqual(self.town.trade.credits, 0)
        self.assertEqual(4, sum(name in GOALS for name in ("road_cleared", "exchange", "treated", "animals")))


if __name__ == "__main__":
    unittest.main()
