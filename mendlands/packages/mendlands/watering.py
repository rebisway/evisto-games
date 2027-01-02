"""Water carried in buckets, from the barrels, a basin or the pond, to the young plants of the player."""
import math

from .land import here
from .pond import moisture

BUCKET = .01            # m³
CANS = .04              # m³ carried to the barrels at once, with a bucket in each hand and a yoke
FAR = 190.              # metres between the barrels and the water they are filled from
BARRELS = .6            # m³ the camp has at first, and at most
FURTHEST = 120.         # metres between the water and a plant
AROUND = 4.             # metres watered with a bucket
KEEPS = 3.              # days a watered plant finds water
SHOWER = 1.             # the same after a shower
THIRSTY = .5            # days left when it is watered again
DAMP = .6               # moisture of the ground which is enough


class Barrels:
    """The water the founders brought, then that of the rain."""

    def __init__(self, volume=BARRELS):
        self.volume = volume
        self.x, self.z = here.WATER[:2]

    @property
    def room(self):
        return BARRELS - self.volume

    def pour(self, volume):
        self.volume = min(BARRELS, max(0., self.volume + volume))


class Pond:
    """The pond never runs dry."""
    volume, room = math.inf, 0.

    def __init__(self):
        self.x, self.z = here.POND

    def pour(self, volume):
        pass


class Watering:
    def __init__(self, terrain, paths, nature, yard):
        self.terrain, self.paths, self.nature, self.yard = terrain, paths, nature, yard
        self.barrels, self.pond = Barrels(), Pond()
        self.targets = []           # places being watered
        self.refilling = 0          # people on their way for the barrels

    @property
    def growing(self):
        """All that can be watered."""
        return [*self.nature.plants, *self.yard.beds]

    @property
    def sources(self):
        found = [self.barrels, *self.terrain.basins]
        if self.terrain.water > -math.inf:
            found.append(self.pond)
        return found + self.yard.tanks

    def shore(self, source):
        """Where one stands to fill a bucket: the first dry place on the way to the camp, or None."""
        turn = math.atan2(here.HOME[0] - source.x, here.HOME[1] - source.z)
        for step in range(4, 90):
            for side in (0, .6, -.6, 1.2, -1.2, 2.2, -2.2, math.pi):
                point = source.x + .5 * step * math.sin(turn + side), source.z + .5 * step * math.cos(turn + side)
                if self.terrain.cell(*point) and self.paths.far(point) < math.inf:
                    return point
        return None

    def thirsty(self, plant):
        return (0 <= plant.wet < THIRSTY and not plant.ripe
                and moisture(self.terrain, plant.x, plant.z) < DAMP)

    def beside(self, plant):
        """Where one pours the water: on a plant, or from the side of a bed."""
        places = getattr(plant, "stands", ((plant.x, plant.z),))
        return next((place for place in places if self.paths.far(place) < math.inf), places[0])

    def next(self, taps=(), reach=0., growing=None):
        """(source, where to fill the bucket, place to water) of the next walk, or None. The plants closer than `reach` to a tap need none."""
        if len(self.targets) >= self.yard.count("bucket"):
            return None
        plants = [self.beside(plant) for plant in (self.growing if growing is None else growing) if self.thirsty(plant) and all(math.dist((plant.x, plant.z), tap) >= reach for tap in taps)]
        plants = [place for place in plants if all(math.dist(place, other) > AROUND for other in self.targets) and self.paths.far(place) < math.inf]
        if not plants:
            return None
        return self.way(plants)

    def way(self, places):
        """The same for the nearest of these places, wherever the water is to be poured."""
        if len(self.targets) >= self.yard.count("bucket"):
            return None
        ways = [(math.dist((source.x, source.z), place), n, place) for n, source in enumerate(self.sources) if source.volume >= BUCKET for place in places]
        away, n, place = min(ways, default=(math.inf, 0, None))
        shore = away < FURTHEST and self.shore(self.sources[n])
        return (self.sources[n], shore, place) if shore else None

    def to_refill(self):
        """(source, where to fill the cans, place next to the barrels) once these are half empty, or None."""
        barrels = self.barrels
        if barrels.volume + CANS * self.refilling > BARRELS / 2 or self.yard.count("bucket") < 2 * (self.refilling + 1):
            return None
        found = [source for source in self.sources if source is not barrels and source.volume >= 2 * CANS and math.dist((source.x, source.z), (barrels.x, barrels.z)) < FAR]
        source = min(found, key=lambda source: math.dist((source.x, source.z), (barrels.x, barrels.z)), default=None)
        shore, stand = source and self.shore(source), self.shore(barrels)
        return (source, shore, stand) if shore and stand else None

    def rain(self, volume):
        """A part of a shower."""
        self.barrels.pour(volume)
        for plant in self.growing:
            if plant.wet >= 0:
                plant.wet = max(plant.wet, SHOWER)

    def parch(self, days):
        """The dry air takes the water of these days from what grows."""
        for plant in self.growing:
            if plant.wet > 0:
                plant.wet = max(0., plant.wet - days)

    def soak(self, place, around=AROUND):
        """Water is poured there."""
        for plant in self.growing:
            if plant.wet >= 0 and math.dist((plant.x, plant.z), place) < around:
                plant.wet = KEEPS
