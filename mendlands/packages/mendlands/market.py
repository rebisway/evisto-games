"""The market and the trader who comes along the road every day: what the camp sells, what it buys, and its credits."""
from collections import Counter
from dataclasses import dataclass

from .agents import MOST as MOST_PEOPLE
from .callers import Caller
from .places import Place

CREDITS = 80            # at the beginning, of use only once the road is open
HOUR = 9 * 60           # minute of the day when the trader comes on the map
STAY = 60               # minutes spent at the market
MOST = 3                # lots of a kind ordered at once, for sale or to buy
LOWEST, HIGHEST = .7, 1.6       # bounds of the prices, against the usual ones
STEP, BACK = .1, .1     # part by which a lot moves its price, and which comes back in a day
TRADER = MOST_PEOPLE + 1        # number of its look, after the visitor, see people.LOOKS
DELIVERY = 2            # credits for each visit which brings something
SOILED = "soiled_earth" # taken for nothing: the region pays for its treatment


@dataclass(frozen=True)
class Good:
    lot: int            # kg, or number
    buys: int           # credits the camp pays for a lot, 0 when it cannot be bought
    sells: int          # credits it gets for one, 0 when nobody wants it


GOODS = {"board": Good(10, 5, 2), "scrap_wood": Good(10, 3, 1), "scrap_metal": Good(10, 6, 3), "gravel": Good(20, 2, 0), "charcoal": Good(10, 8, 3),
         "vegetables": Good(10, 6, 3), "compost": Good(10, 5, 2), "scrap_glass": Good(10, 0, 2), "scrap_plastic": Good(10, 0, 2), "scrap_rubber": Good(10, 4, 2),
         "meals": Good(10, 30, 0), "seeds": Good(5, 10, 0), "grain": Good(10, 8, 4), "flour": Good(10, 0, 6), "bread": Good(10, 0, 9),
         "kit": Good(1, 20, 0), "energy": Good(20, 8, 0)}
FOODS = "vegetables", "grain", "flour", "bread"
SPARE = 3.              # days of food there must be for a sale not to take what the camp needs
AWAY = "meals", "seeds", "kit", "energy"         # which are not kept in the market


class Market(Place):
    """A counter: what is to be sold is brought there, what was bought waits there to be put away."""

    def __init__(self, kind, x, z, turn=0., held=(), done=0, sales=()):
        super().__init__(kind, x, z, turn, held, done)
        self.sales = Counter(dict(sales))       # kg to be sold
        self.pledged = Counter()               # kg which a contract still asks for, see contracts.py

    def lacking(self, kind):
        if kind == SOILED:
            return self.room
        return self.sales[kind] + self.pledged[kind] - self.held.get(kind, 0) - self.awaited.get(kind, 0)

    def room_for(self, kind):
        return max(0, min(self.room, self.lacking(kind))) if self.built else super().room_for(kind)

    def expect(self, kind, kg):
        """An order may be taken back while somebody is on the way: the load is still welcome."""
        self.awaited[kind] = self.awaited.get(kind, 0) + kg

    def available(self, kind):
        return max(0, self.free(kind) - self.sales[kind] - self.pledged[kind]) if self.built and kind != SOILED else 0

    @property
    def wanted(self):
        return [kind for kind in dict.fromkeys((SOILED, *self.pledged, *self.sales)) if self.room_for(kind) > 0]


class Trade:
    def __init__(self, town):
        self.town = town
        self.credits = CREDITS
        self.level = {}             # of each price which is not the usual one
        self.bought = Counter()     # lots which are paid and not here yet
        self.last = -1              # day of the last exchange
        self.news = None            # credits earned by the visit which has just been
        self.visitor = Caller(TRADER)       # the trader
        self.way = None, None       # the road to the market, and what it was found for

    @property
    def market(self):
        return next((place for place in self.town.yard.places if place.built and isinstance(place, Market)), None)

    @property
    def open(self):
        return bool(self.market) and self.town.road.open

    # --- prices and orders of the player

    def price(self, kind, selling):
        good = GOODS[kind]
        usual = good.sells if selling else good.buys
        return max(1, round(usual * self.level.get(kind, 1.))) if usual else 0

    def move(self, kind, part):
        self.level[kind] = min(HIGHEST, max(LOWEST, self.level.get(kind, 1.) + part))

    def sell(self, kind, lots=1):
        """Put lots on sale, or take them back below 0. Whether it changed something."""
        market, good = self.market, GOODS[kind]
        wanted = market.sales[kind] + lots * good.lot if market else -1
        if not good.sells or not 0 <= wanted <= MOST * good.lot:
            return False
        market.sales[kind] = wanted
        market.sales += Counter()       # forgets the zeros
        return True

    def buy(self, kind):
        """Pay a lot, which comes with the next visit. Whether there was enough money."""
        price = self.price(kind, False)
        if not self.market or not price or self.credits < price or self.bought[kind] >= MOST:
            return False
        self.credits -= price
        self.bought[kind] += 1
        self.move(kind, STEP)
        return True

    def give_back(self, kind):
        """Take back the order of a lot, with its money."""
        if self.bought[kind]:
            self.move(kind, -STEP)
            self.credits += self.price(kind, False)
            self.bought[kind] -= 1

    # --- the visit

    @property
    def route(self):
        """From the edge of the map to the market."""
        market, paths = self.market, self.town.paths
        known = market, paths.version, paths.closed
        if self.way[1] != known:
            self.way = paths.route(self.town.road.way[0], market.front), known
        return self.way[0]

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        if minutes % 1440 == 0:
            for kind, level in list(self.level.items()):
                self.level[kind] = min(1., level + BACK) if level < 1 else max(1., level - BACK)
        self.visitor.leave()
        since = minutes % 1440 - HOUR
        if since < 0 or not self.open or not (route := self.route):
            return
        if self.visitor.follow(route, since, STAY) and self.last < minutes // 1440:
            self.last = minutes // 1440
            self.exchange()

    @property
    def here(self):
        """Whether the trader is on the map."""
        return self.visitor.here

    def exchange(self):
        """Whole lots leave and are paid, what was bought is unloaded, as far as there is room."""
        market, town = self.market, self.town
        earned, moved = 0, town.contracts.collect(market)
        for kind, asked in list(market.sales.items()):
            good = GOODS[kind]
            for _ in range(min(asked, market.free(kind)) // good.lot):
                earned += self.price(kind, True)
                self.move(kind, -STEP)
                if kind in FOODS and town.meals.left >= SPARE:
                    town.records["exported"] += good.lot
                self.leave(market, kind, good.lot)
                market.sales[kind] -= good.lot
                moved = True
        market.sales += Counter()
        if soiled := market.free(SOILED):
            self.leave(market, SOILED, soiled)
            town.records["treated"] += soiled
            moved = True
        brought = False
        for kind, lots in list(self.bought.items()):
            for _ in range(lots):
                if kind == "meals":
                    town.meals.bring(GOODS[kind].lot)
                elif kind == "kit":
                    town.machines.kits += GOODS[kind].lot
                elif kind == "energy":
                    town.energy.stock += GOODS[kind].lot
                elif kind == "seeds":
                    for seed in town.nature.seeds:
                        town.nature.seeds[seed] += 1
                elif market.room >= GOODS[kind].lot:
                    market.held[kind] = market.held.get(kind, 0) + GOODS[kind].lot
                else:
                    break
                self.bought[kind] -= 1
                brought = True
        self.bought += Counter()
        self.credits += earned
        if brought:
            self.credits = max(0, self.credits - DELIVERY)
        if moved or brought:
            town.records["exchanges"] += 1
            self.news = earned

    @staticmethod
    def leave(market, kind, kg):
        market.promise(kind, kg)
        market.take(kind, kg)

    # --- saved games

    def pack(self):
        return [self.credits, self.level, dict(self.bought), self.last]

    def restore(self, saved):
        self.credits, level, bought, self.last = saved
        self.level, self.bought = dict(level), Counter(bought)
        if not {*self.level, *self.bought} <= GOODS.keys() or self.credits < 0:
            raise ValueError("Unknown goods")
