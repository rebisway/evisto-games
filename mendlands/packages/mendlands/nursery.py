"""The nursery: a seed and some compost in a tray give several young plants, of the kinds the camp has the fewest of."""
from .groundwork import Spread
from .places import Place

TRAYS = 6
COMPOST = 2             # kg of organic waste in a tray
GIVES = 4               # young plants of a seed
DAYS = 1.5              # in the tray
STAGES = 3              # looks of a tray


class Nursery(Place):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, trays=()):
        super().__init__(kind, x, z, turn, held, done)
        self.trays = [list(tray) if tray else None for tray in trays] or [None] * TRAYS       # [kind, days since it was sown]
        self.awaiting = set()       # numbers of the trays somebody fills
        if len(self.trays) != TRAYS:
            raise ValueError("Unknown nursery")

    def room_for(self, kind):
        return 0 if self.built else super().room_for(kind)

    @property
    def looks(self):
        return [-1 if tray is None else int(STAGES * min(.99, tray[1] / DAYS)) for tray in self.trays]


class Pot(Spread):
    """Compost to take from a place, then a tray to fill and to sow. The seed is kept from the beginning."""
    kg = 24                 # of what hands sort in the same time

    def __init__(self, town, nursery, number, kind, source, full=False):
        self.town, self.nursery, self.number, self.seed, self.source, self.full = town, nursery, number, kind, source, full
        self.shore, (self.x, self.z) = source.front, nursery.front
        self.kind, self.load = "organic_waste", COMPOST
        self.faces = nursery.x, nursery.z

    def pack(self):
        places = self.town.yard.places
        return ["pot", places.index(self.nursery), self.number, self.seed, places.index(self.source), self.full]

    def begin(self):
        self.nursery.awaiting.add(self.number)
        self.town.nature.seeds[self.seed] -= 1
        if not self.full:
            self.source.promise(self.kind, self.load)

    def give_up(self):
        """The seed and the compost go back where they come from."""
        self.nursery.awaiting.discard(self.number)
        self.town.nature.seeds[self.seed] += 1
        if self.full:
            self.source.held[self.kind] = self.source.held.get(self.kind, 0) + self.load
        else:
            self.source.keep(self.kind, self.load)

    def finish(self):
        self.nursery.awaiting.discard(self.number)
        self.nursery.trays[self.number] = [self.seed, 0.]


def nurseries(town):
    return [place for place in town.yard.places if place.built and isinstance(place, Nursery)]


def to_pot(town):
    """A tray to fill, or None."""
    seeds = town.nature.seeds
    for nursery in nurseries(town):
        number = next((n for n, tray in enumerate(nursery.trays) if tray is None and n not in nursery.awaiting), None)
        source = max((place for place in town.yard.places if place.built), key=lambda place: place.available("organic_waste"))
        if number is None or source.available("organic_waste") < COMPOST or not any(seeds.values()):
            continue
        growing = [tray[0] for tray in nursery.trays if tray]
        kind = min((kind for kind in seeds if seeds[kind]), key=lambda kind: (seeds[kind] + GIVES * growing.count(kind), kind))
        return Pot(town, nursery, number, kind, source)
    return None


def step(town, days):
    """One tick: the trays which are ready give their plants."""
    for nursery in nurseries(town):
        for number, tray in enumerate(nursery.trays):
            if tray:
                tray[1] += days
                if tray[1] >= DAYS:
                    town.nature.seeds[tray[0]] += GIVES
                    town.records["saplings"] += GIVES
                    nursery.trays[number] = None
