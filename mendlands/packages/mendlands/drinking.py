"""What the inhabitants drink: the barrels run through a filter of sand and charcoal, then the water is boiled on the fire."""
from .chores import Boil, Drink
from .land import here

NEED = .02              # m³ somebody drinks in a day
SIP = .007              # m³ of thirst which makes one go and drink
PARCHED = .02           # the same when it slows the work down
WORST = .04             # the most it grows to
SLOWED = .5             # part of the work a parched one does
HOLDS = .3              # m³ of the cask of drinking water, full at first
POT = .02               # m³ boiled at once
FLOW = .015             # m³ which run through the filter in an hour
CLEAR = .12             # m³ of filtered water kept under it
MEDIA = 1.2             # m³ until its sand and charcoal are worn
WORN = .3               # the same when the next filter is to be made
SPARE = 2               # days of water left without any filter when the player is told


class Drinking:
    def __init__(self, watering, yard, beside):
        self.watering, self.yard, self.beside = watering, yard, beside    # beside(x, z): where one stands next to a point
        self.cask, self.clear = HOLDS, 0.
        self.media = 0.                 # m³ the filter can still clean
        self.boiling = False            # somebody brings a pot to the fire

    @property
    def low(self):
        return self.cask < HOLDS / 2

    @property
    def replaced(self):
        """Whether a filter is ready to take the place of the one in use, or ordered."""
        return self.yard.count("filter") > (self.media > 0) or any("filter" in shop.orders for shop in self.yard.workshops)

    def renew(self):
        """Have the next filter made: a camp which has had one goes on with it."""
        if not self.replaced and self.yard.workshops:
            self.yard.order(self.yard.workshops[0], "filter")

    def short(self, people):
        """Whether these people soon have nothing to drink, for want of a filter."""
        if self.replaced or self.media > WORN:
            return False
        return self.media > 0 or self.cask + self.clear < SPARE * NEED * people

    def step(self, hours):
        """Water runs through the filter. True when it has just worn out."""
        if self.media <= 0:
            if not self.yard.count("filter"):
                return False
            self.media = MEDIA
        volume = max(0., min(FLOW * hours, self.watering.barrels.volume, CLEAR - self.clear, self.media))
        self.watering.barrels.pour(-volume)
        self.clear += volume
        if self.media > WORN >= self.media - volume:
            self.renew()
        self.media -= volume
        if self.media > 1e-9:
            return False
        self.media = 0.
        next(shop for shop in self.yard.workshops if shop.made["filter"]).made["filter"] -= 1
        return True

    def to_drink(self, agent, far):
        """The way to the cask for somebody thirsty, or None. Those `far` away wait longer."""
        if agent.thirst < (PARCHED if far else SIP) or self.cask < SIP:
            return None
        stand = self.beside(*here.CASK)
        return stand and Drink(self, agent, *stand)

    def to_boil(self):
        """A pot to fill under the filter and to boil, or None."""
        if self.boiling or self.clear < POT or self.cask + POT > HOLDS:
            return None
        stand = self.beside(*here.FILTER)
        return stand and Boil(self, stand, here.COOK)

    def fill_pot(self, pots=1):
        """Take a pot of filtered water, or pour it back when below 0."""
        self.clear -= pots * POT

    def pour(self, volume):
        """Into the cask, or out of it when below 0."""
        self.cask = max(0., self.cask + volume)

    def boiled(self):
        self.cask += POT

    def drink(self, agent):
        volume = min(agent.thirst, self.cask)
        self.cask -= volume
        agent.thirst -= volume

    def pack(self):
        return [self.cask, self.clear, self.media]

    def restore(self, saved):
        self.cask, self.clear, self.media = saved
