"""The wild animals: each kind comes by itself once the place suits it, grows in number, and goes away when it does not any more."""
from dataclasses import dataclass

from .grass import EATS
from .land import here
from .missions import gained
from .pond import depth

HOUR = 7 * 60           # minute of the day when they are counted
BIRTHS, LOSSES = .25, .25       # part of them in a day, with room enough, or without
PATIENCE = 2            # days they stay in a place which has become too small
CARRIED = .02           # part of the seeds which each bird takes further away


@dataclass(frozen=True)
class Species:
    meadow: int         # least m² of meadow
    wood: int           # least m² of young wood
    each: float         # m² of what they live on for one of them
    most: int
    on: str = "meadow"  # what they live on: "meadow", "wood", "water", "lake" or the "rabbits"
    food: str = ""      # another kind they eat


SPECIES = {"insects": Species(150, 0, 12, 60), "frogs": Species(150, 0, 12, 12, "water"), "birds": Species(150, 120, 40, 24, "wood", "insects"),
           "rabbits": Species(500, 80, 90, 14), "deer": Species(1200, 1200, 700, 6, "wood"), "fish": Species(0, 0, 1, 24, "lake"),
           "foxes": Species(500, 200, 5, 2, "rabbits", "rabbits")}
HUNTED = .15            # part of the rabbits which each fox takes from the most there can be
KINDS = tuple(SPECIES)


class Animals:
    def __init__(self, town):
        self.town = town
        self.count = dict.fromkeys(SPECIES, 0.)
        self.crowded = dict.fromkeys(SPECIES, 0)        # days without room enough
        self.news = None        # the kind which has just come

    @property
    def water(self):
        """m² of open water, more or less."""
        terrain = self.town.terrain
        return sum(12 for basin in terrain.basins if basin.volume > 2) + 120 * (depth(terrain, *here.POND) > .5)

    def room(self, name):
        """How many of a kind can live here."""
        kind, (meadow, wood) = SPECIES[name], gained(self.town)
        if meadow < kind.meadow or wood < kind.wood or kind.food and self.count[kind.food] < 4:
            return 0
        most = kind.most
        if name in EATS:            # where the grass is short, there is not enough for all
            most *= self.town.grass.enough
        if name == "rabbits":
            most *= 1 - HUNTED * self.number("foxes")
        return min(int(most), int({"meadow": meadow, "wood": wood, "water": self.water, "lake": self.town.lake.fish, "rabbits": self.count["rabbits"]}[kind.on] / kind.each))

    def number(self, name):
        return int(self.count[name])

    @property
    def present(self):
        """The kinds which live here."""
        return [name for name in SPECIES if self.number(name)]

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        if minutes % 1440 != HOUR:
            return
        for name in SPECIES:
            here, room = self.count[name], self.room(name)
            self.crowded[name] = self.crowded[name] + 1 if here > room else 0
            if here < room:             # some come from the country around, some are born
                more = max(1., .1 * room) + BIRTHS * here * (1 - here / room)
                self.count[name] = min(room, here + more)
                if not here:
                    self.news = name
            elif self.crowded[name] > PATIENCE:
                here -= max(1., LOSSES * here)
                self.count[name] = max(float(room), here)
        self.town.nature.carried = CARRIED * self.number("birds")

    # --- saved games

    def pack(self):
        return [self.count, self.crowded]

    def restore(self, saved):
        count, crowded = saved
        if {*count, *crowded} - SPECIES.keys() or min(count.values(), default=0) < 0:
            raise ValueError("Unknown animals")
        self.count.update(count)
        self.crowded.update(crowded)
        self.town.nature.carried = CARRIED * self.number("birds")
