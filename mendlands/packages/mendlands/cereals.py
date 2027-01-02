"""The cereals: wild plants are observed then gathered without taking all of them, and sown in fields. Each harvest keeps the best seeds: the
plants give more and more. A field tires, and recovers with compost, with lentils, or when it rests."""
from dataclasses import dataclass
import math

from .chores import Sow
from .groundwork import Ground, Spread
from .land import here
from .places import Place
from .pond import near_pond
from .waste_places import KEPT

AREA = 100              # m² of a field
DAYS = 5.               # from the seed to the harvest, when the ground is wet
STAGES = 8              # looks of a crop while it grows
REACH = 55.             # metres from a field to the water which feeds it
UNEVEN = 1.1            # metres between its highest and its lowest corner, at most
RICH = .6               # fertility of a new field, out of 1
TIRED = .85             # fertility under which compost is of use
COMPOST, FEEDS = 10, .22        # kg of it for a field, and what it gives
RESTS = .04             # what a day of rest gives
AGAIN = .10             # what the same crop twice in a row takes besides
SIDE = 5.9              # metres from the middle of a field to somebody who works there
SHOWER = 1.             # days of water after a shower
SELECTED = 2            # harvests after which a plant gives all it can
GLEANED = .12           # part of the wild plants which are taken for a lot of seeds
SPARED, LEAST = .6, .05 # part of them which is left with a limit, and without
GROWS = .30             # part of what is missing which comes back in a day where enough are left
WANTED = 3              # lots of seeds after which nobody gathers wild ones any more
ROTATION, FALLOW = "rotation", "fallow"     # what a field can be asked for besides a crop


@dataclass(frozen=True)
class Crop:
    gives: str          # kind of its harvest
    kg: int             # of a field, at best
    tires: float        # fertility it takes; the lentils give some


CROPS = {"einkorn": Crop("grain", 50, .15), "emmer": Crop("grain", 60, .20), "lentils": Crop("vegetables", 30, -.15)}
CHOICES = *CROPS, ROTATION, FALLOW


class Field(Place):
    """Its harvest lies there until somebody takes it."""

    def __init__(self, kind, x, z, turn=0., held=(), done=0, kept=(ROTATION, None, 0., 0., RICH, None)):
        super().__init__(kind, x, z, turn, held, done)
        self.choice, self.crop, self.age, self.wet, self.rich, self.last = kept
        self.at_work = False        # somebody sows, harvests or feeds it
        self.watered = False        # the stream feeds it now
        if self.choice not in CHOICES or not {self.crop, self.last} <= {None, *CROPS}:
            raise ValueError("Unknown crop")

    def state(self):
        return [self.choice, self.crop, self.age, self.wet, self.rich, self.last]

    def room_for(self, kind):
        return 0 if self.built else super().room_for(kind)

    def uneven(self, terrain):
        heights = [terrain.height(*point) for point in self.corners]
        return max(heights) - min(heights) > UNEVEN

    @property
    def ripe(self):
        return self.crop is not None and self.age >= DAYS

    @property
    def stage(self):
        return int(STAGES * min(1., self.age / DAYS)) if self.crop else -1

    @property
    def stands(self):
        """Where one works."""
        return self.front, self.at(SIDE, 0), self.at(-SIDE, 0), self.at(0, -SIDE)


def by_water(x, z):
    """Whether a field there can be fed by the stream or by the pond."""
    return near_pond(x, z) or any(math.dist((x, z), piece[:2]) < REACH for piece in here.OUTLET)


class SowField(Sow):
    """A lot of seeds to sow. It is kept from the beginning."""
    kg = 60                 # of what hands sort in the same time

    def __init__(self, cereals, site, crop, x, z):
        self.cereals, self.site, self.crop, self.x, self.z = cereals, site, crop, x, z

    def pack(self):
        return ["sow_field", self.cereals.town.yard.places.index(self.site), self.crop, self.x, self.z]

    def begin(self):
        self.site.at_work = True
        self.cereals.lots[self.crop] -= 1

    def give_up(self):
        self.site.at_work = False
        self.cereals.lots[self.crop] += 1

    def finish(self):
        self.site.at_work = False
        self.site.crop, self.site.age, self.site.wet = self.crop, 0., SHOWER


class Reap(Sow):
    """A ripe field to harvest. `crop` is only there for the saved games."""
    kg = 90

    def __init__(self, cereals, site, crop, x, z):
        self.cereals, self.site, self.crop, self.x, self.z = cereals, site, crop, x, z

    def pack(self):
        return ["reap", self.cereals.town.yard.places.index(self.site), self.crop, self.x, self.z]

    def begin(self):
        self.site.at_work = True

    def give_up(self):
        self.site.at_work = False

    def finish(self):
        self.site.at_work = False
        self.cereals.reap(self.site)


class Feed(Spread):
    """Compost to take from a place, then to spread on a field."""
    kg = 30

    def __init__(self, town, field, kind, source, x, z, full=False):
        self.town, self.field, self.kind, self.source, self.x, self.z, self.full = town, field, kind, source, x, z, full
        self.shore, self.load = source.front, COMPOST
        self.faces = field.x, field.z

    def pack(self):
        places = self.town.yard.places
        return ["feed_field", places.index(self.field), self.kind, places.index(self.source), self.x, self.z, self.full]

    def begin(self):
        self.field.at_work = True
        if not self.full:
            self.source.promise(self.kind, self.load)

    def give_up(self):
        self.field.at_work = False
        if self.full:
            self.source.held[self.kind] = self.source.held.get(self.kind, 0) + self.load
        else:
            self.source.keep(self.kind, self.load)

    def finish(self):
        self.field.at_work = False
        self.field.rich = min(1., self.field.rich + FEEDS)


class Cereals:
    """The seeds of the camp and its fields."""

    def __init__(self, town):
        self.town = town
        self.lots = dict.fromkeys(CROPS, 0)         # of seeds: one sows a field
        self.harvests = dict.fromkeys(CROPS, 0)     # of each plant since the beginning
        self.means = []             # fertility of the fields at the last midnights
        self.fertile = 0            # days in a row without any loss of it

    @property
    def fields(self):
        return [place for place in self.town.yard.places if place.built and isinstance(place, Field)]

    @property
    def bank(self):
        return any(place.built and place.kind == "seed_bank" for place in self.town.yard.places)

    @property
    def kept(self):
        """Kinds with a lot in the seed bank, which is never sown."""
        return sum(lots > 0 for lots in self.lots.values()) if self.bank else 0

    @property
    def selected(self):
        """Rounds of selection of the plant which had the most."""
        return max(min(SELECTED, count) for count in self.harvests.values())

    @property
    def grown(self):
        """How many kinds were harvested."""
        return sum(count > 0 for count in self.harvests.values())

    @property
    def sown(self):
        """m² of cereals which were sown since the beginning."""
        return self.town.records["sown"]

    @property
    def rich(self):
        """Mean fertility of the fields."""
        fields = self.fields
        return sum(field.rich for field in fields) / len(fields) if fields else 0.

    def yields(self, field, crop):
        """kg this crop gives there, if it is harvested now."""
        return round(CROPS[crop].kg * (.5 + .5 * min(SELECTED, self.harvests[crop]) / SELECTED) * (.3 + .7 * field.rich))

    def next_crop(self, field):
        """What is sown there next, or None."""
        ready = [crop for crop in CROPS if self.lots[crop] > self.bank]
        if field.choice == FALLOW or not ready:
            return None
        if field.choice in CROPS:
            return field.choice if field.choice in ready else None
        others = [crop for crop in ready if crop != field.last]
        if field.last in ("einkorn", "emmer") and "lentils" in others:
            return "lentils"
        return max(others, key=lambda crop: (CROPS[crop].gives == "grain", self.lots[crop]), default=ready[0])

    def to_do(self):
        """Something to do in the fields, or None."""
        town = self.town
        for field in self.fields:
            if field.at_work or field.crop and not field.ripe:
                continue
            stand = next((point for point in field.stands if town.paths.far(point) < math.inf), None)
            if not stand:
                continue
            if field.ripe:
                if field.total + CROPS[field.crop].kg <= field.capacity:
                    return Reap(self, field, field.crop, *stand)
                continue
            if field.rich < TIRED and field.choice != FALLOW:
                for kind in ("compost", "organic_waste"):
                    source = max((place for place in town.yard.places if place.built), key=lambda place: place.available(kind))
                    spare = kind == "compost" or sum(place.available(kind) for place in town.yard.places) > KEPT and not any(kind in site.missing for site in town.yard.sites)
                    if spare and source.available(kind) >= COMPOST:
                        return Feed(town, field, kind, source, *stand)
            if crop := self.next_crop(field):
                return SowField(self, field, crop, *stand)
        return None

    def unpack(self, name, *values):
        places = self.town.yard.places
        if name == "feed_field":
            field, kind, source, *more = values
            return Feed(self.town, places[field], kind, places[source], *more)
        return (SowField if name == "sow_field" else Reap)(self, places[values[0]], *values[1:])

    def reap(self, field):
        """The harvest lies on the field, its best seeds are kept for the next time."""
        crop = CROPS[field.crop]
        kg = self.yields(field, field.crop)
        field.held[crop.gives] = field.held.get(crop.gives, 0) + kg
        field.rich = min(1., max(0., field.rich - crop.tires - AGAIN * (field.last == field.crop)))
        self.lots[field.crop] += 2
        self.harvests[field.crop] += 1
        self.town.records["grain" if crop.gives == "grain" else "harvested"] += kg
        self.town.records["sown"] += AREA * (crop.gives == "grain")
        field.last, field.crop, field.age, field.wet = field.crop, None, 0., 0.

    def step(self, days):
        """One tick: the stream, the rain and the sun do the rest."""
        town = self.town
        for field in self.fields:
            field.watered = False
            if field.crop is None:
                if field.choice == FALLOW:
                    field.rich = min(1., field.rich + RESTS * days)
                continue
            if field.ripe:
                continue
            if town.rain:
                field.wet = SHOWER
            if field.wet < SHOWER / 2 and town.river.gives():
                field.watered = True
                field.wet = min(SHOWER, field.wet + 12 * days)
            if field.wet > 0:
                field.age = min(DAYS, field.age + days)
            field.wet = max(0., field.wet - days * town.weather.lost)
        if town.minutes % 1440 == 0 and self.fields:
            self.means = [*self.means[-3:], self.rich]
            self.fertile = self.fertile + 1 if len(self.means) > 1 and self.means[-1] >= self.means[0] - .005 else 0

    # --- saved games

    def pack(self):
        return [self.lots, self.harvests, self.means, self.fertile]

    def restore(self, saved):
        lots, harvests, means, self.fertile = saved
        if {*lots, *harvests} - CROPS.keys() or min(lots.values()) < 0:
            raise ValueError("Unknown seeds")
        self.lots.update(lots)
        self.harvests.update(harvests)
        self.means = list(means)


class Stands(Ground):
    """The places where the cereals grow wild: each has its plant. They are observed, then gathered, lot after lot."""
    name = "stands"

    def __init__(self, cereals):
        super().__init__()
        self.cereals = cereals
        self.known = set()
        self.share = [.9] * len(here.WILD)      # part of the plants which stand there
        self.limited = False                    # never gather under SPARED

    def spot(self, number):
        x, z = here.REFUGES[number]
        return x, z + 11.

    def tasks(self):
        for number in range(len(here.WILD)):
            if number not in self.known:
                yield "survey", number
        floor = SPARED if self.limited else LEAST
        for number, crop in enumerate(here.WILD):
            if number in self.known and self.share[number] - GLEANED >= floor and self.cereals.lots[crop] < WANTED:
                yield "glean", number

    def did(self, town, task, number):
        if task == "survey":
            self.known.add(number)
            return
        self.share[number] -= GLEANED
        self.cereals.lots[here.WILD[number]] += 1
        town.records["gleaned"] += 1

    @property
    def least(self):
        return min(self.share, default=1.)

    def step(self, days):
        """One tick: what is left sows itself, all the less as few are left."""
        self.share = [part + GROWS * part * (1 - part) * days for part in self.share]

    def pack(self):
        return [self.ordered, sorted(self.known), self.share, self.limited]

    def restore(self, saved):
        self.ordered, known, share, self.limited = saved
        self.known, self.share = set(known), list(share)
        if len(share) != len(here.WILD) or not self.known <= set(range(len(here.WILD))):
            raise ValueError("Unknown stand")
