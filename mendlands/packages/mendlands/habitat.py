"""What the living land offers: its flowers, the ways between the places which are still alive and the pond, and what a dry spell leaves."""
import math

from .land import here
from .nature import LIVING
from .pond import moisture

SQUARE = 4                  # cells along the side of the squares a way goes through: 8 m
FULL = .75                  # part of a square which lives for an animal to go through
BLOOM = .55                 # life of the ground from which flowers come, as in nature_view.clumps()
FLOWERS = ("purple", 0, .62), ("white", 31, .42), ("yellow", 57, .34), ("pink", 83, .40)      # name, shift of its places, part of the clumps, the same
SOAKED = .55                # moisture of a wet ground
SEEN = 40.                  # m² of a flower for it to count
AWAY = 28.                  # metres from a refuge where the flowers are not new
NEAR = 18.                  # metres from a refuge where a click finds it
LEAST = 20                  # plants to look after for a dry spell to be worth something
KEPT = .7                   # part of them which must live through it


def patches(x, z):
    """Where a flower gathers, between -1 and 1."""
    return (math.sin(x * .31 + 1.7 * math.sin(z * .19)) + math.sin(z * .37 + 1.3 * math.sin(x * .23 + 2))) / 2


class Habitat:
    def __init__(self, town):
        self.town = town
        self.found = set()          # numbers of the refuges the player has found
        self.watched = self.lost = 0        # plants there were when the dry spell began, and those which have died of thirst since
        self.in_dry = False
        self.news = None
        self.known = {}             # figures by name: (version of the nature, value)

    def kept(self, name, work):
        version = self.town.nature.version
        if self.known.get(name, (None,))[0] != version:
            self.known[name] = version, work()
        return self.known[name][1]

    # --- refuges

    def find(self, x, z):
        """The player has clicked there."""
        for number, place in enumerate(here.REFUGES):
            if math.dist(place, (x, z)) < NEAR and number not in self.found:
                self.found.add(number)
                self.news = "refuge_found", len(self.found)

    @property
    def ways(self):
        """How many refuges are linked to the pond by living ground at least 8 m wide."""
        return self.kept("ways", self.count_ways)

    def count_ways(self):
        terrain, life = self.town.terrain, self.town.nature.life
        across, size = terrain.cells // SQUARE, SQUARE * terrain.cell_m
        least = FULL * (SQUARE + 1) ** 2

        def living(i, j):
            first = j * SQUARE * terrain.side + i * SQUARE
            return sum(life[first + b * terrain.side + a] >= LIVING for b in range(SQUARE + 1) for a in range(SQUARE + 1)) >= least

        wide = int(36 / size)
        i, j = int(here.POND[0] / size), int(here.POND[1] / size)
        # from the living banks of the pond, whose water is no obstacle
        reached = {(a, b) for a in range(i - wide, i + wide + 1) for b in range(j - wide, j + wide + 1) if math.hypot((a + .5) * size - here.POND[0], (b + .5) * size - here.POND[1]) < 34 and living(a, b)}
        left = list(reached)
        while left:
            a, b = left.pop()
            for square in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if square not in reached and 0 <= square[0] < across and 0 <= square[1] < across and living(*square):
                    reached.add(square)
                    left.append(square)
        return sum(any(math.hypot((a + .5) * size - x, (b + .5) * size - z) < here.ALIVE for a, b in reached) for x, z in here.REFUGES)

    # --- flowers

    @property
    def flowers(self):
        """{flower: m² of meadow where it grows, away from the refuges}"""
        return self.kept("flowers", self.count_flowers)

    def count_flowers(self):
        terrain, life, found = self.town.terrain, self.town.nature.life, dict.fromkeys((name for name, *_ in FLOWERS), 0.)
        canopy, size = terrain.canopy, terrain.cell_m
        for n, alive in enumerate(life):
            if alive <= BLOOM:
                continue
            j, i = divmod(n, terrain.side)
            x, z = i * size, j * size
            if any(abs(x - a) < AWAY and abs(z - b) < AWAY for a, b in here.REFUGES):       # they have always been there
                continue
            if canopy and canopy.light(x, terrain.heights[n], z) <= .5:
                continue
            for name, shift, part in FLOWERS:
                if part * min(1., max(0., 3 * (patches(x + shift, z - shift) - .12))) > .1:
                    found[name] += size * size
                    break
        return found

    @property
    def kinds(self):
        """How many flowers are seen."""
        return sum(area >= SEEN for area in self.flowers.values())

    # --- wet ground

    @property
    def wet(self):
        """m² of living ground whose roots are in the water."""
        return self.kept("wet", self.count_wet)

    def count_wet(self):
        terrain, size = self.town.terrain, self.town.terrain.cell_m
        return size * size * sum(alive >= LIVING and moisture(terrain, n % terrain.side * size, n // terrain.side * size) > SOAKED for n, alive in enumerate(self.town.nature.life))

    # --- dry spells

    def step(self):
        """One tick."""
        dry, nature = self.town.weather.dry, self.town.nature
        if dry and not self.in_dry:
            self.watched, self.lost = sum(plant.wet >= 0 for plant in nature.plants), 0
        self.lost += nature.withered
        nature.withered = 0
        if self.in_dry and not dry:
            if self.watched >= LEAST and self.left >= KEPT:
                self.town.records["dry_spells"] += 1
            self.news = "dry_ends", round(100 * self.left)
        self.in_dry = dry

    @property
    def left(self):
        """Part of the plants which have lived through the dry spell so far."""
        return max(0., 1 - self.lost / self.watched) if self.watched else 1.

    # --- saved games

    def pack(self):
        return [sorted(self.found), self.watched, self.lost, self.in_dry]

    def restore(self, saved):
        found, self.watched, self.lost, self.in_dry = saved
        self.found = set(found)
        if not self.found <= set(range(len(here.REFUGES))):
            raise ValueError("Unknown refuge")
