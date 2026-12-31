"""The high grass of the meadow, by squares: it is mown for the pens and grazed by the wild animals, then grows again.
Where too many of them live, it stays short, and the deer eat the seedlings."""
import math
from random import Random

from .clock import MINUTES_PER_TICK
from .nature import TILE

LEAST_LIFE = .5         # life of the ground where the grass can be high
CORNERS = 8             # corners of a square which must be so
REGROWS = 3.            # days for the grass to come back once it is cut to the ground
HIGH = 1.               # days left under which it is high enough to be eaten or mown again
YIELD = 6.              # kg of a square
BITE = 1.5              # kg eaten at once, a quarter of a square
LOOKS = 4               # heights which are drawn
EATS = {"rabbits": .5, "deer": 2.}      # kg each eats in a day
SHORT = .35             # part of the meadow with high grass under which there is not enough for all
SEEDLING = .07          # growth of the wild plants which are small enough to be eaten
BROWSED = .5            # seedlings a deer eats in a day when the grass is short
DUSK = 20 * 60          # minute of the day when they do


class Grass:
    def __init__(self, town):
        self.town = town
        self.low = {}           # squares whose grass is short: days before it is fully back
        self.hungry = 0.        # kg the wild animals still have to find
        self.scarce = False     # the player has been told
        self.news = None
        self.known = None, []   # version of the plants, then the squares where the grass can be high

    # --- where it is

    def meadow(self):
        """[(square, its living corners)]"""
        nature, terrain = self.town.nature, self.town.terrain
        if self.known[0] != nature.version:
            found = {}
            for n, life in enumerate(nature.life):
                if life >= LEAST_LIFE:
                    x, z = n % terrain.side * terrain.cell_m, n // terrain.side * terrain.cell_m
                    found.setdefault((int(x // TILE), int(z // TILE)), []).append((x, z))
            self.known = nature.version, [(plot, corners) for plot, corners in sorted(found.items()) if len(corners) >= CORNERS]
        return self.known[1]

    def high(self, plot):
        return self.low.get(plot, 0.) <= HIGH

    @property
    def share(self):
        """Part of the meadow with high grass, 1 without any meadow."""
        plots = self.meadow()
        return sum(self.high(plot) for plot, _ in plots) / len(plots) if plots else 1.

    @property
    def enough(self):
        """From 0 to 1: what the animals which graze find of what they need."""
        return min(1., self.share / SHORT)

    def cut(self, x, z):
        """How short the grass is at a point, from 0 to 1, without steps from a square to the next."""
        i, j = x / TILE - .5, z / TILE - .5
        a, b = math.floor(i), math.floor(j)
        s, t = i - a, j - b
        return sum(part * self.look((m, n)) for m, n, part in ((a, b, (1 - s) * (1 - t)), (a + 1, b, s * (1 - t)), (a, b + 1, (1 - s) * t), (a + 1, b + 1, s * t))) / LOOKS

    def look(self, plot):
        return math.ceil(LOOKS * self.low[plot] / REGROWS) if plot in self.low else 0

    # --- what is taken from it

    def shorten(self, plot, kg=YIELD):
        self.change(plot, min(REGROWS, self.low.get(plot, 0.) + REGROWS * kg / YIELD))

    def change(self, plot, days):
        """The squares around are drawn again when it looks different."""
        before = self.look(plot)
        if days > 0:
            self.low[plot] = days
        else:
            self.low.pop(plot, None)
        if self.look(plot) != before:
            nature = self.town.nature
            nature.changes += 1
            for near in ((plot[0] + i, plot[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if near in nature.tiles:
                    nature.tiles[near] = nature.changes

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        days = MINUTES_PER_TICK / 1440
        for plot, left in list(self.low.items()):
            self.change(plot, left - days)
        animals = self.town.animals
        self.hungry += days * sum(kg * animals.number(kind) for kind, kg in EATS.items())
        while self.hungry >= BITE:
            self.hungry -= BITE
            self.graze(minutes)
        if minutes % 1440 == DUSK:
            share = self.share
            if share < SHORT:
                self.browse(minutes // 1440)
                if not self.scarce:
                    self.news = "grass_short", 0
            self.scarce = share < (1.5 * SHORT if self.scarce else SHORT)

    def graze(self, minutes):
        """They keep to a part of the meadow, which changes every few hours."""
        plots = self.meadow()
        if not plots:
            return
        rng = Random(self.town.nature.seed * 31 + minutes // 200)
        middle = rng.choice(plots)[0]
        eaten = min((plot for plot, _ in plots if self.high(plot)), key=lambda plot: (math.dist(plot, middle), plot), default=None)
        if eaten:
            self.shorten(eaten, BITE)

    def browse(self, day):
        """The deer eat the smallest wild plants, never those which somebody planted."""
        nature = self.town.nature
        young = [plant for plant in nature.plants if plant.kind != "rock" and plant.wet < 0 and plant.grown < SEEDLING]
        count = min(len(young), math.ceil(BROWSED * self.town.animals.number("deer")))
        if count:
            for plant in Random(nature.seed * 17 + day).sample(young, count):
                nature.plants.remove(plant)
            nature.settle()

    # --- saved games

    def pack(self):
        return [[[*plot, days] for plot, days in self.low.items()], self.hungry, self.scarce]

    def restore(self, saved):
        low, self.hungry, self.scarce = saved
        self.low = {(i, j): days for i, j, days in low}
