"""The window of the market: what is sold and bought, at the prices of the day, and when the trader comes."""
from .market import GOODS, MOST, SOILED
from .toolbar import EDGE, GOOD, PALE, PLATE, SHORT, TEXT
from .window import MARGIN, WIDE, Window

ROW, PICTURE = 43., 38.
SELL, BUY = 268., 440.      # x of the columns
SMALL = 30.


class MarketWindow(Window):
    title, key = "market", "Y"

    def fill(self, tr, game, market):
        town = game.world.settlement
        trade = town.trade
        y = self.heading(tr("credits", trade.credits), 58, tr("trader_here" if trade.visitor.state == "trade" else "trader_comes" if trade.here else "trader_daily" if trade.open else "road_closed"))
        self.text(tr("to_sell"), SELL, y + 8, PALE, .8)
        self.text(tr("to_buy"), BUY, y + 8, PALE, .8)
        y += 20
        for kind, good in GOODS.items():
            self.good(tr, town, trade, market, kind, good, y)
            y += ROW
        y = self.heading(tr("region"), y + 4)
        self.picture(SOILED, MARGIN, y, PICTURE)
        self.text(tr("region_takes"), MARGIN + 52, y + 13, TEXT, .82)
        self.text(tr("region_taken", market.held.get(SOILED, 0), town.records["treated"]), MARGIN + 52, y + 33, PALE, .78)
        if self.words(tr("to_contracts", len(town.contracts.signed)), MARGIN + 52, y + 46):
            game.open_page("contracts")

    def good(self, tr, town, trade, market, kind, good, y):
        """A line: the picture, what the camp has, then the lots to sell and to buy with their price."""
        self.box(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, ROW - 4, PLATE)
        self.picture(kind if kind != "seeds" else "plant", MARGIN, y + 1, PICTURE)
        self.text(tr("good_meals" if kind == "meals" else kind), MARGIN + 48, y + 14, TEXT, .85)
        if kind == "meals":
            held = tr("of_lot", int(town.meals.portions), good.lot)
        elif kind == "seeds":
            held = tr("of_lot", sum(town.nature.seeds.values()), good.lot)
        elif kind == "energy":
            held = tr("energy_held", town.energy.stock, town.energy.capacity, good.lot)
        elif kind == "kit":
            held = tr("of_lot", town.machines.kits, good.lot)
        else:
            held = tr("of_lot_kg", sum(place.held.get(kind, 0) for place in town.yard.places), good.lot)
        self.text(held, MARGIN + 48, y + 32, PALE, .72)
        if good.sells:
            lots = market.sales[kind] // good.lot
            self.column(tr, SELL, y, trade.price(kind, True), lots, lots < MOST, True, lambda more: trade.sell(kind, more), "sell_one", "sell_less")
        if good.buys:
            lots, price = trade.bought[kind], trade.price(kind, False)
            self.column(tr, BUY, y, price, lots, lots < MOST, price <= trade.credits, lambda more: trade.buy(kind) if more > 0 else trade.give_back(kind), "buy_one", "buy_less")

    def column(self, tr, x, y, price, lots, more, enough, act, one, less):
        """The price, then fewer and more lots."""
        self.text(tr("price", price), x, y + 22, TEXT if enough else SHORT, .85)
        for step, sign, left, able in ((-1, "−", x + 54, lots > 0), (1, "+", x + 114, more and enough)):
            over = able and self.over(left, y + 6, SMALL, SMALL)
            self.box(left, y + 6, SMALL, SMALL, "#3D4B53" if over else "#232C31", EDGE if over else "#46545B")
            self.text(sign, left + SMALL / 2, y + 21, TEXT if able else "#5A686F", 1.1, "center")
            if over:
                self.caption = tr(one if step > 0 else less), left + SMALL / 2, y + 48
                if self.clicked:
                    act(step)
        self.text(str(lots), x + 99, y + 22, GOOD if lots else PALE, .95, "center")
