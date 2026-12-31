"""Contracts with the villages of the region: so much of something before a day, against credits and a gift. The trader takes
what is ready at each visit. One which is not kept costs what was already given, and some days of trust."""
from collections import Counter
from dataclasses import dataclass
from random import Random

SIGNED = 2              # contracts at once
SHOWN = 3               # offers at once
CHANGES = 3             # days before other offers are made
RESTS = 6               # days before the same village asks again
SULKS = 3               # days without any offer after a broken contract


@dataclass(frozen=True)
class Deal:
    asks: str           # kind of goods, or "seeds", "kit" or "lake"
    amount: int         # kg, number, or days of good water
    days: int           # to do it
    credits: int
    gives: str          # what comes with the credits: kind of goods, "seeds", "kit" or "energy"
    gift: int
    once: bool = False


DEALS = {"road_menders": Deal("gravel", 200, 6, 12, "board", 20), "school": Deal("board", 60, 6, 26, "energy", 20),
         "glassworks": Deal("scrap_glass", 40, 8, 14, "kit", 1), "weavers": Deal("scrap_plastic", 40, 8, 14, "kit", 1),
         "canteen": Deal("vegetables", 40, 7, 16, "seeds", 5), "smithy": Deal("charcoal", 20, 6, 8, "energy", 20),
         "nursery": Deal("seeds", 15, 7, 6, "kit", 2), "mill": Deal("kit", 2, 7, 30, "energy", 20),
         "valley": Deal("lake", 3, 12, 50, "seeds", 10, True)}
COUNTED = "seeds", "kit", "lake"        # which do not go through the market


class Contracts:
    kind = "contracts"          # name of their window, see Game.windows

    def __init__(self, town):
        self.town = town
        self.signed = {}        # name: [amount already given, last day]
        self.rests = {}         # name: day from which it can be offered again
        self.trusted = 0        # day from which there are offers
        self.news = None

    @property
    def day(self):
        return self.town.minutes // 1440

    @property
    def offers(self):
        """The names of those which can be signed, the same for some days."""
        if self.day < self.trusted:
            return []
        names = list(DEALS)
        Random(self.town.nature.seed * 13 + self.day // CHANGES).shuffle(names)
        return [name for name in names if name not in self.signed and self.rests.get(name, 0) <= self.day][:SHOWN]

    def refusal(self):
        """Why no contract can be signed now, or None."""
        return "contracts_road" if not self.town.trade.open else "contracts_full" if len(self.signed) >= SIGNED else None

    def sign(self, name):
        """Take an offer. Why it cannot be, or None."""
        if refused := self.refusal():
            return refused
        if name not in self.offers:
            return "contracts_full"
        self.signed[name] = [0, self.day + DEALS[name].days]
        self.promise()
        return None

    def left(self, name):
        """What is still to be given."""
        return DEALS[name].amount - self.done(name)

    def done(self, name):
        deal = DEALS[name]
        return min(deal.amount, int(self.town.lake.good)) if deal.asks == "lake" else self.signed[name][0]

    def promise(self):
        """Tell the market what it has to keep for them."""
        if market := self.town.trade.market:
            market.pledged = Counter({DEALS[name].asks: self.left(name) for name in self.signed if DEALS[name].asks not in COUNTED and self.left(name) > 0})

    # --- time

    def step(self):
        """One tick: what is late is broken, good water is seen by everybody."""
        for name, (_, last) in list(self.signed.items()):
            if DEALS[name].asks == "lake" and self.left(name) <= 0:
                self.pay(name)
            elif self.day > last:
                del self.signed[name]
                self.rests[name], self.trusted = self.day + RESTS, self.day + SULKS
                self.news = "contract_broken", "deal_" + name
        self.promise()

    def collect(self, market):
        """The trader is there: whether something left for a contract."""
        moved = False
        for name in list(self.signed):
            deal = DEALS[name]
            if deal.asks == "lake":
                continue
            given = min(self.left(name), self.ready(deal.asks, market))
            if given > 0:
                self.take(deal.asks, given, market)
                self.signed[name][0] += given
                moved = True
            if self.left(name) <= 0:
                self.pay(name)
        self.promise()
        return moved

    def ready(self, kind, market):
        """How much of a kind the trader can take now."""
        if kind == "seeds":
            return sum(self.town.nature.seeds.values())
        return self.town.machines.kits if kind == "kit" else market.free(kind)

    def take(self, kind, amount, market):
        town = self.town
        if kind == "seeds":             # always of the kind there is most of
            seeds = town.nature.seeds
            for _ in range(amount):
                seeds[max(seeds, key=seeds.get)] -= 1
        elif kind == "kit":
            town.machines.kits -= amount
        else:
            town.trade.leave(market, kind, amount)

    def pay(self, name):
        deal, town = DEALS[name], self.town
        del self.signed[name]
        self.rests[name] = 10 ** 6 if deal.once else self.day + RESTS
        town.trade.credits += deal.credits
        if deal.gives == "seeds":
            kinds = list(town.nature.seeds)
            for n in range(deal.gift):
                town.nature.seeds[kinds[n % len(kinds)]] += 1
        elif deal.gives == "kit":
            town.machines.kits += deal.gift
        elif deal.gives == "energy":
            town.energy.stock += deal.gift
        else:
            place = town.trade.market
            if place and place.room >= deal.gift:
                place.held[deal.gives] = place.held.get(deal.gives, 0) + deal.gift
            else:
                town.depot.held[deal.gives] = town.depot.held.get(deal.gives, 0) + deal.gift
        town.records["contracts"] += 1
        self.news = "contract_kept", "deal_" + name

    # --- saved games

    def pack(self):
        return [self.signed, self.rests, self.trusted]

    def restore(self, saved):
        signed, rests, self.trusted = saved
        if {*signed, *rests} - DEALS.keys():
            raise ValueError("Unknown contract")
        self.signed, self.rests = {name: list(kept) for name, kept in signed.items()}, dict(rests)
