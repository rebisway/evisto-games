"""The mill in the stream and the bakery. The stones turn with the flow: they grind the grain, or give energy when there is none to grind.
The flour is then baked with water and a wood fire, and the bread is eaten first."""
import math

from .halls import Hall
from .land import here
from .places import PLANS, Place
from .workshop import RECIPES, Workshop

GRINDS = 14.            # kg of grain in an hour with the usual flow
POWER = 4.              # kW of its wheel with the same
MOST = 1.3              # times as much with a swollen stream, at best
LOT, FLOUR, BRAN = 10, 8, 2     # kg of grain, and what it becomes
TAKES = 200             # kg of grain in a mill
AWAY = 6.7              # metres from the middle of the stream to that of a mill: only its wheel is in the water
CLICK = 14.             # metres from the stream to a click which means its bank
CHOICES = "both", "flour", "power"
ENOUGH = 60             # kg of bread in the camp after which no more is baked
AHEAD = 2               # batches ordered at once


class Mill(Place):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, kept=("both", 0.)):
        super().__init__(kind, x, z, turn, held, done)
        self.choice, self.part = kept       # what it is for, and kg ground which do not make a lot yet
        self.grinding = False
        if self.choice not in CHOICES:
            raise ValueError("Unknown mill")

    def state(self):
        return [self.choice, self.part]

    def room_for(self, kind):
        if not self.built:
            return super().room_for(kind)
        return max(0, min(self.room, TAKES - self.held.get(kind, 0) - self.awaited.get(kind, 0))) if kind == "grain" and self.choice != "power" else 0

    def available(self, kind):
        return super().available(kind) if kind != "grain" or not self.built or self.choice == "power" else 0

    @property
    def ready(self):
        """Whether there is something to grind."""
        return self.built and self.choice != "power" and self.free("grain") >= LOT

    def gives(self, share):
        """kW for the camp with this part of the usual flow."""
        return 0. if not self.built or self.choice == "flour" or self.ready else POWER * min(MOST, share)

    def step(self, town, hours):
        """One tick of the stones."""
        share = min(MOST, town.river.share)
        self.grinding = self.ready and share > 0
        if not self.grinding:
            return
        self.part += GRINDS * share * hours
        if self.part >= LOT:
            self.part -= LOT
            self.promise("grain", LOT)
            self.take("grain", LOT)
            self.held["flour"] = self.held.get("flour", 0) + FLOUR
            self.held["organic_waste"] = self.held.get("organic_waste", 0) + BRAN
            town.records["flour"] += FLOUR


def beside(x, z):
    """(x, z, turn) of a mill on the bank nearest to a point, its wheel in the water, or None too far from any stream."""
    if not here.BROOK:
        return None
    a, b, heading = min(here.OUTLET, key=lambda piece: math.dist((x, z), piece[:2]))
    if math.dist((x, z), (a, b)) > CLICK:
        return None
    across = math.cos(heading), -math.sin(heading)          # from the middle to the left bank
    side = 1 if (x - a) * across[0] + (z - b) * across[1] > 0 else -1
    return a + side * AWAY * across[0], b + side * AWAY * across[1], math.atan2(side * across[1], -side * across[0])        # the wheel is on its side, towards +x


class OldMill(Hall):
    """The mill of the valley, which the camp gives a second life: it then is a mill like another."""
    effort, away, stays = 300, 5.4, False
    needs = 3

    def __init__(self, town):
        super().__init__(town, "old_mill")

    @property
    def spot(self):
        return self.x, self.z

    def start(self):
        self.town.records["old_mill"] += 1
        self.town.yard.add(Mill("mill", *here.ANNEXES[self.name], (), PLANS["mill"].effort))
        self.town.machines.news = "old_mill_runs", 0


class Bakery(Workshop):
    """An oven which orders its own bread as long as there is flour."""

    def plan_bread(self, town):
        places = town.yard.places
        flour = sum(place.available("flour") for place in places if place is not self) + self.held.get("flour", 0)
        bread = sum(place.held.get("bread", 0) for place in places)
        while len(self.orders) < AHEAD and flour >= RECIPES["bread"].inputs["flour"] * (len(self.orders) + 1) and bread < ENOUGH:
            self.orders.append("bread")


def step(town, hours):
    """One tick of all of them."""
    for place in town.yard.places:
        if place.built and isinstance(place, Mill):
            place.step(town, hours)
        elif place.built and isinstance(place, Bakery) and not place.busy:
            place.plan_bread(town)
