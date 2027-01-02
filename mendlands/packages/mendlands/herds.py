"""Animals raised in a pen: some of the wild ones are tamed with hay and water, then they grow in number and give manure, eggs or milk.
A herd which lacks hay or water goes back to the wild; it never dies."""
from dataclasses import dataclass
import math

from .chores import Water
from .clock import MINUTES_PER_TICK
from .garden import Garden
from .grass import TILE, YIELD
from .land import here
from .places import Place
from .watering import BUCKET

FURTHEST = 110.         # metres between a pen and its hay
BUNDLE, RACK = YIELD, 18.       # kg of hay carried at once, and which the rack of a pen holds
TROUGH = 3 * BUCKET     # m³
DRIES = .003            # m³ a trough loses in a day
TRUST = 3.              # days with hay and water before the wild ones come in
BAIT = 1.               # kg of hay they eat in a day meanwhile
BIRTHS = .15            # part of a herd born in a day
PATIENCE = 1.5          # days without hay or water before one leaves, then each day
BASKET, WORTH = 12., 3. # portions kept in a pen, and worth a walk
MANURE = "organic_waste"


@dataclass(frozen=True)
class Kind:
    wild: int           # wild ones there must be: a small population is left alone
    first: int          # of them which come in
    most: int           # in a pen
    hay: float          # kg each eats in a day
    water: float        # m³ each drinks in a day
    manure: float       # kg each gives in a day
    food: float         # portions each gives in a day


KINDS = {"rabbits": Kind(6, 2, 8, .5, .0005, 1., 0.), "birds": Kind(8, 2, 8, .3, .0004, .25, .7), "deer": Kind(4, 2, 4, 2., .003, 1., 2.)}


class Pen(Place):
    """A fenced ground with a shelter, a rack and a trough. Its manure lies there until it is stored."""
    uneven = Garden.uneven

    def __init__(self, kind, x, z, turn=0., held=(), done=0, state=None):
        super().__init__(kind, x, z, turn, held, done)
        self.animal = None          # kind which is raised, or tamed as long as there is none
        self.count = 0.             # the part of one is a young one to come
        self.trust = 0.             # days they have come to eat
        self.hay, self.water = 0., 0.
        self.dung, self.food = 0., 0.       # kg which is not a whole kilogram yet, portions to collect
        self.missed = 0.            # days without hay or water
        self.hay_coming = self.water_coming = 0     # walks under way
        self.collecting = False
        if state:
            self.animal, self.count, self.trust, self.hay, self.water, self.dung, self.food, self.missed = state
            if self.animal not in (None, *KINDS) or self.count < 0:
                raise ValueError("Unknown herd")

    @property
    def number(self):
        return int(self.count)

    @property
    def fed(self):
        return self.hay > 0 and self.water > 0

    def room_for(self, kind):
        return 0 if self.built else super().room_for(kind)

    def floor(self, terrain):
        """The ground itself: the fence follows its middle."""
        return sum(terrain.height(*point) for point in self.corners) / len(self.corners)

    def state(self):
        return [self.animal, self.count, self.trust, self.hay, self.water, self.dung, self.food, self.missed]


class Mow(Water):
    """A bundle of hay to mow in the meadow, then to put in the rack of a pen."""
    kg = 24             # of what hands sort in the same time

    def __init__(self, herds, pen, plot, shore, full=False):
        self.herds, self.pen, self.plot, self.shore, self.full = herds, pen, tuple(plot), tuple(shore), full
        self.x, self.z = pen.front

    def pack(self):
        return ["mow", self.herds.index(self.pen), self.plot, self.shore, self.full]

    def begin(self):
        self.pen.hay_coming += 1
        self.herds.taken.add(self.plot)

    def fill(self):
        self.herds.town.grass.shorten(self.plot)
        self.full = True

    def give_up(self):
        self.pen.hay_coming -= 1
        self.herds.taken.discard(self.plot)

    def finish(self):
        self.give_up()
        self.pen.hay = min(RACK, self.pen.hay + BUNDLE)


class Fill(Water):
    """A bucket to pour into the trough of a pen."""

    def __init__(self, herds, pen, source, shore, full=False):
        super().__init__(herds.town.watering, source, shore, pen.front, full)
        self.herds, self.pen = herds, pen

    def pack(self):
        return ["fill", self.herds.index(self.pen), self.watering.sources.index(self.source), self.shore, self.full]

    def begin(self):
        super().begin()
        self.pen.water_coming += 1

    def give_up(self):
        super().give_up()
        self.pen.water_coming -= 1

    def finish(self):
        self.watering.targets.remove(self.place)
        self.pen.water_coming -= 1
        self.pen.water = min(TROUGH, self.pen.water + BUCKET)


class Collect(Water):
    """The eggs or the milk of a pen, to bring to the meals."""
    kg = 6              # of what hands sort in the same time

    def __init__(self, herds, pen, load=0., full=False):
        self.herds, self.pen, self.load, self.full = herds, pen, load, full
        self.shore, (self.x, self.z) = pen.front, here.COOK

    def pack(self):
        return ["collect_food", self.herds.index(self.pen), self.load, self.full]

    def begin(self):
        self.pen.collecting = True

    def fill(self):
        self.load, self.pen.food, self.full = self.pen.food, 0., True

    def give_up(self):
        self.pen.collecting = False
        self.pen.food += self.load
        self.load = 0.

    def finish(self):
        self.pen.collecting = False
        self.herds.town.meals.portions += self.load
        self.herds.town.records["herd_food"] += self.load


class Herds:
    def __init__(self, town):
        self.town = town
        self.taken = set()      # squares of the meadow which somebody goes to mow
        self.news = None        # text, then kind of animals

    @property
    def pens(self):
        return [place for place in self.town.yard.places if place.kind == "pen" and place.built]

    def index(self, pen):
        return self.town.yard.places.index(pen)

    # --- orders of the player

    def refusal(self, animal):
        """Why this kind cannot be tamed now, or None."""
        return None if self.town.animals.number(animal) >= KINDS[animal].wild else "too_few_wild"

    def tame(self, pen, animal):
        """Have a kind tamed in a pen, or nothing any more: what lives there is let go."""
        if animal and self.refusal(animal):
            return self.refusal(animal)
        self.free(pen, pen.number)
        pen.animal, pen.count, pen.trust, pen.missed = animal, 0., 0., 0.
        return None

    def free(self, pen, number):
        if pen.animal and number:
            self.town.animals.count[pen.animal] += number
            pen.count = max(0., pen.count - number)

    # --- time

    def step(self):
        days = MINUTES_PER_TICK / 1440
        for pen in self.pens:
            pen.water = max(0., pen.water - DRIES * days)
            if pen.animal:
                (self.raise_in if pen.number else self.approach)(pen, KINDS[pen.animal], days)

    def approach(self, pen, kind, days):
        """The wild ones come to eat, a little closer each day."""
        if not pen.fed or self.refusal(pen.animal):
            return
        pen.hay = max(0., pen.hay - BAIT * days)
        pen.trust += days
        if pen.trust >= TRUST:
            pen.count, pen.missed = float(kind.first), 0.
            self.town.animals.count[pen.animal] -= kind.first
            self.town.records["tamed"] += 1
            self.news = "herd_tamed", pen.animal

    def raise_in(self, pen, kind, days):
        if not pen.fed:
            pen.missed += days
            if pen.missed >= PATIENCE:
                pen.missed -= 1.
                self.free(pen, 1)
                self.news = "herd_leaves", pen.animal
                if not pen.number:
                    pen.count = pen.trust = 0.
            return
        pen.missed = max(0., pen.missed - days)
        pen.hay = max(0., pen.hay - kind.hay * pen.number * days)
        pen.water = max(0., pen.water - kind.water * pen.number * days)
        pen.food = min(BASKET, pen.food + kind.food * pen.number * days)
        pen.dung += kind.manure * pen.number * days
        if pen.dung >= 1:
            pen.dung -= 1
            if pen.room:
                pen.held[MANURE] = pen.held.get(MANURE, 0) + 1
        pen.count = min(float(kind.most), pen.count * (1 + BIRTHS * days))

    # --- work of the inhabitants

    def plot(self, pen):
        """(square, point) of the nearest grass to mow, or None."""
        far, grass = self.town.paths.far, self.town.grass
        ways = []
        for plot, corners in grass.meadow():
            away = math.dist(((plot[0] + .5) * TILE, (plot[1] + .5) * TILE), (pen.x, pen.z))
            if away < FURTHEST and grass.high(plot) and plot not in self.taken:
                ways.append((away, plot, corners))
        for _, plot, corners in sorted(ways):
            if stand := next((corner for corner in corners if far(corner) < math.inf), None):
                return plot, stand
        return None

    def to_do(self):
        """Something to do for a pen, or None."""
        for pen in self.pens:
            if pen.food >= WORTH and not pen.collecting:
                return Collect(self, pen)
            if not pen.animal or not pen.number and self.refusal(pen.animal):
                continue
            if pen.water + BUCKET * (pen.water_coming + 1) <= TROUGH and (way := self.town.watering.way([pen.front])):
                source, shore, _ = way
                return Fill(self, pen, source, shore)
            if pen.hay + BUNDLE * (pen.hay_coming + 1) <= RACK and (found := self.plot(pen)):
                return Mow(self, pen, *found)
        return None

    def lacks(self, pen):
        """Name, in the texts, of what the player has to see to, or None."""
        if not pen.animal:
            return None
        if not pen.number and self.refusal(pen.animal):
            return "too_few_wild"
        if pen.hay <= 0 and not pen.hay_coming and not self.plot(pen):
            return "no_grass"
        return "no_bucket" if pen.water <= 0 and not self.town.yard.count("bucket") else None

    # --- saved games

    def unpack(self, name, number, *values):
        """A chore of a saved game."""
        pen = self.town.yard.places[number]
        if name == "mow":
            return Mow(self, pen, *values)
        if name == "fill":
            return Fill(self, pen, self.town.watering.sources[values[0]], *values[1:])
        return Collect(self, pen, *values)
