"""What the inhabitants eat: a pot of vegetables is cooked on the fire, and everybody takes a portion three times a day."""
import math

from .chores import Cook
from .clock import MINUTES_PER_TICK
from .drinking import PARCHED, POT
from .garden import CROP, YIELD
from .land import here

PORTION = .35           # kg of vegetables
FIRST = 108.            # portions the founders bring: twelve days for three
HOURS = 7 * 60, 12 * 60 + 30, 19 * 60       # minutes of the day
LASTS = 30              # minutes of a meal
BATCH = 7               # kg cooked at once, in a pot of water
LEAST = 2               # kg worth a fire
BREAD = "bread"         # eaten first, as it is
HUNGRY = 2              # missed meals which slow the work down
WORST = 4               # the most which are counted
ALERT = 3.              # days of food left when the player is told


class Meals:
    def __init__(self, town):
        self.town = town
        self.portions = FIRST * len(here.BEDS) / 3
        self.foreign = self.portions        # portions which the camp has not grown, eaten first
        self.fed = 0.               # days in a row of a camp which lives on what it grows, and drinks enough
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
    def bread(self):
        """kg of bread which nobody else comes for."""
        return sum(place.free(BREAD) for place in self.town.yard.places if place.built)

    @property
    def food(self):
        """Portions which are ready or can be cooked."""
        return self.portions + (self.raw + self.bread) / PORTION

    @property
    def left(self):
        """Days until the camp has nothing to eat, with what the gardens hold ready."""
        ripe = YIELD * sum(bed.ripe for bed in self.town.yard.beds)
        return (self.food + ripe / PORTION) / self.day

    @property
    def short(self):
        """Whether food runs out soon: early enough for a garden to be built and to give."""
        return self.left < ALERT

    def step(self, minutes):
        """One tick: the hungriest are served first, and catch up on what they missed."""
        fine = self.foreign < 1 and all(agent.hunger == 0 and agent.thirst < PARCHED for agent in self.town.agents)
        self.fed = self.fed + MINUTES_PER_TICK / 1440 if fine else 0.
        if minutes % 1440 in HOURS:
            self.cut(math.ceil(PORTION * sum(agent.hunger + 1 for agent in self.town.agents)))
            for agent in sorted(self.town.agents, key=lambda agent: -agent.hunger):
                asked = agent.hunger + 1
                served = min(asked, int(self.portions + 1e-6))
                self.portions = max(0., self.portions - served)
                self.foreign = max(0., self.foreign - served)
                agent.hunger = min(WORST, asked - served)

    def cut(self, kg):
        """Take this much bread for a meal, or what there is."""
        for place in self.town.yard.places:
            if place.built and (part := min(kg, place.free(BREAD))) > 0:
                place.promise(BREAD, part)
                place.take(BREAD, part)
                self.portions += part / PORTION
                self.town.records["bread_eaten"] += part
                kg -= part

    def bring(self, portions):
        """Meals from elsewhere."""
        self.portions += portions
        self.foreign += portions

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
        if self.cooking or not self.water or self.portions >= 2 * self.day:
            return None
        source = max((place for place in self.town.yard.places if place.built), key=lambda place: place.available(CROP))
        kitchen = any(place.kind == "quarters" for place in self.town.yard.places)
        kg = min(BATCH * (1 + kitchen), source.available(CROP))         # a larger pot
        return Cook(self, source, kg) if kg >= LEAST else None
