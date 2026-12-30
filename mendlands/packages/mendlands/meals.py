"""What the inhabitants eat: a pot of vegetables is cooked on the fire, and everybody takes a portion three times a day."""
from .camp import COOK
from .chores import Cook
from .drinking import POT
from .garden import CROP

PORTION = .35           # kg of vegetables
FIRST = 72.             # portions the founders bring: eight days for three
HOURS = 7 * 60, 12 * 60 + 30, 19 * 60       # minutes of the day
LASTS = 30              # minutes of a meal
BATCH = 7               # kg cooked at once, in a pot of water
LEAST = 2               # kg worth a fire
HUNGRY = 2              # missed meals which slow the work down
WORST = 4               # the most which are counted


class Meals:
    def __init__(self, town):
        self.town = town
        self.portions = FIRST
        self.cooking = False        # somebody brings vegetables to the fire

    @property
    def day(self):
        """Portions for a day."""
        return len(HOURS) * len(self.town.agents)

    @property
    def low(self):
        return self.portions < self.day

    @property
    def raw(self):
        """kg of vegetables in the camp."""
        return sum(place.held.get(CROP, 0) for place in self.town.yard.places)

    @property
    def food(self):
        """Portions which are ready or can be cooked."""
        return self.portions + self.raw / PORTION

    def step(self, minutes):
        """One tick: the hungriest are served first, and catch up on what they missed."""
        if minutes % 1440 in HOURS:
            for agent in sorted(self.town.agents, key=lambda agent: -agent.hunger):
                asked = agent.hunger + 1
                served = min(asked, int(self.portions + 1e-6))
                self.portions = max(0., self.portions - served)
                agent.hunger = min(WORST, asked - served)

    def eating(self, agent):
        """Whether somebody at rest is having a meal."""
        return agent.state == "rest" and agent.hunger < HUNGRY and any(0 <= self.town.minutes % 1440 - start < LASTS for start in HOURS)

    @property
    def water(self):
        """What the pot is filled from: the cask, else the barrels, for the fire makes their water safe. None when both are empty."""
        drinking = self.town.drinking
        if drinking.cask >= 2 * POT:
            return drinking
        return self.town.watering.barrels if self.town.watering.barrels.volume >= POT else None

    def cooked(self, kg):
        if water := self.water:
            water.pour(-POT)
        self.portions += kg / PORTION

    def to_cook(self):
        """Vegetables to bring to the fire, or None."""
        drinking = self.town.drinking
        if self.cooking or drinking.boiling or not self.water or self.portions >= 2 * self.day:
            return None
        source = max((place for place in self.town.yard.places if place.built), key=lambda place: place.available(CROP))
        kg = min(BATCH, source.available(CROP))
        return Cook(self, source, kg) if kg >= LEAST else None
