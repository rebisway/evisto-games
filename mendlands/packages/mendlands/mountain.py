"""The mountain of waste. It is studied, then taken away by hand or with the lorry: it goes down and draws back as its kilograms leave,
and the ground which is free again is covered with compost. Its volume always follows what is left in it."""
import math

from .groundwork import Ground
from .land import here
from .terrain import noise, smooth

SIDES = 4               # from which it is studied
PICKERS = 4             # people who can take waste from it at once
ARMFUL = 60             # kg taken at once by hand, left at its foot
SHOWN = .05             # part of it which leaves before the relief follows
SOILED = .06            # kg of soiled earth which come with a kg of waste
TILE = 7.               # metres between two pieces of the ground under it
COVER, CAN, GROWS = 6, 6.4, 4.      # kg of compost of a piece, metres it comes alive to, and days it takes
EARTH = .30             # how bare the ground is which was under it
CROWD = 240             # kg of waste at its foot from which nobody takes more by hand
FOOT = 2.6              # metres from its edge to whoever works there


def heap(x, z, rough):
    """Metres of waste at a point when the game begins, `rough` being the noise of the relief."""
    if not here.MOUNTAIN:
        return 0.
    a, b, radius, high = here.MOUNTAIN
    away = math.hypot(x - a, z - b)
    if away > 1.4 * radius:
        return 0.
    edge = away / radius + .16 * rough(x / 26 + 3, z / 26) + .05 * rough(x / 9, z / 9 + 8)
    return max(0., high * (1 - smooth(.18, 1.02, edge)) * (1 + .12 * rough(x / 13 + 30, z / 13)))


class Mountain(Ground):
    """Its pieces: the sides it is studied from, then those who take waste from it, then the tiles of its ground."""
    name, kind, load = "mountain", "compost", COVER

    def __init__(self, terrain, nature):
        super().__init__()
        self.terrain, self.nature = terrain, nature
        self.known = set()          # sides which were studied
        self.covered = {}           # tile: days since it was covered
        self.left = float(here.MOUNTAIN_KG)        # kg
        self.shown = self.left      # the same when the relief was last drawn
        self.digging = True         # the player wants it taken away by hand too
        self.tiles, self.first, self.sunk = [], {}, 0.
        if not here.MOUNTAIN:
            return
        rough, size = noise(nature.seed + 1), terrain.cell_m
        x, z, radius, _ = here.MOUNTAIN
        for j in range(int((z - 1.4 * radius) / size), int((z + 1.4 * radius) / size) + 1):
            for i in range(int((x - 1.4 * radius) / size), int((x + 1.4 * radius) / size) + 1):
                high = heap(i * size, j * size, rough)
                if high > 0:
                    self.first[i, j] = high
        self.volume = sum(self.first.values())
        count = int(radius / TILE) + 1
        for b in range(-count, count + 1):
            for a in range(-count, count + 1):
                at = x + TILE * a, z + TILE * b
                if heap(*at, rough) > .4:
                    self.tiles.append((at, heap(*at, rough)))

    # --- its shape

    @property
    def gone(self):
        """Percent of it which was taken away."""
        return 100 * (1 - self.left / here.MOUNTAIN_KG) if here.MOUNTAIN_KG else 0.

    def sink(self, part):
        """Metres by which its surface is to go down for this part of its volume to be left."""
        low, high = 0., max(self.first.values())
        for _ in range(24):
            middle = (low + high) / 2
            low, high = (middle, high) if sum(max(0., y - middle) for y in self.first.values()) > part * self.volume else (low, middle)
        return high

    def settle(self):
        """The relief follows what is left."""
        sunk = self.sink(self.left / here.MOUNTAIN_KG) if self.left > 0 else max(self.first.values())
        for corner, high in self.first.items():
            delta = max(0., high - sunk) - max(0., high - self.sunk)
            if delta:
                self.terrain.raise_corner(*corner, delta)
        self.sunk, self.shown = sunk, self.left
        self.uncover()
        self.changes += 1

    def uncover(self):
        """Where no waste lies any more, the ground is plain earth again."""
        terrain, nature = self.terrain, self.nature
        for (i, j), high in self.first.items():
            n = j * terrain.side + i
            if high <= self.sunk and nature.first[n] > EARTH:
                nature.first[n] = EARTH
                terrain.bare[n] = EARTH * (1 - nature.life[n]) - nature.life[n]

    def take(self, kg):
        """Waste leaves the mountain. kg which were really there."""
        kg = min(kg, int(self.left))
        self.left -= kg
        if self.shown - self.left >= SHOWN * here.MOUNTAIN_KG or self.left < 1 <= self.shown:
            if self.left < 1:
                self.left = 0.
            self.settle()
        return kg

    def over(self, x, z):
        """Metres of waste over a point now."""
        size = self.terrain.cell_m
        return max(0., self.first.get((round(x / size), round(z / size)), 0.) - self.sunk)

    def foot(self, turn, out=FOOT):
        """A point at its foot in a direction from its middle."""
        x, z, radius, _ = here.MOUNTAIN
        away = 1.4 * radius
        while away > 0 and self.over(x + away * math.sin(turn), z + away * math.cos(turn)) < .15:
            away -= 1.
        return x + (away + out) * math.sin(turn), z + (away + out) * math.cos(turn)

    # --- work

    def spot(self, number):
        if number < SIDES:
            return self.foot(number * math.tau / SIDES)
        if number < SIDES + PICKERS:    # towards the camp
            x, z, *_ = here.MOUNTAIN
            return self.foot(math.atan2(here.HOME[0] - x, here.HOME[1] - z) + .22 * (number - SIDES - 1.5))
        return self.tiles[number - SIDES - PICKERS][0]

    def free(self, tile):
        """Whether no waste lies on a tile any more."""
        return self.tiles[tile][1] <= self.sunk

    def tasks(self):
        if not here.MOUNTAIN:
            return
        for number in range(SIDES):
            if number not in self.known:
                yield "survey", number
        for tile in range(len(self.tiles)):
            if tile not in self.covered and self.free(tile):
                yield "spread", SIDES + PICKERS + tile
        if self.digging and self.left > 0 and self.loose < CROWD:
            yield from (("pick", SIDES + n) for n in range(PICKERS))

    def did(self, town, task, number):
        if task == "survey":
            self.known.add(number)
        elif task == "spread":
            self.covered[number - SIDES - PICKERS] = 0.
        else:
            at = self.spot(number)
            kg = self.take(ARMFUL)
            town.drop("mixed_waste", kg, *at)
            self.spill(town, kg, at)

    def spill(self, town, kg, at):
        """The soiled earth which comes with some waste stays at its foot."""
        town.drop("soiled_earth", round(SOILED * kg), *at)

    def step(self, town, days):
        """One tick: what was covered comes alive."""
        if not here.MOUNTAIN:
            return
        self.loose = sum(item.kg for item in town.items[town.scattered:] if item.loose and item.kind == "mixed_waste") if self.ordered else 0
        grew = False
        for tile, age in self.covered.items():
            if age < GROWS:
                self.covered[tile] = age + days
                if int(8 * age / GROWS) != int(8 * (age + days) / GROWS):
                    self.quicken(tile)
                    grew = True
        if grew:
            self.nature.refresh()

    loose = 0               # kg of its waste which lie at its foot

    def quicken(self, tile):
        self.nature.quicken(self.tiles[tile][0], CAN, round(8 * min(1., self.covered[tile] / GROWS)) / 8)

    def cells(self):
        """Cells under the waste, where no seed comes up."""
        return {corner for corner, high in self.first.items() if high > self.sunk}

    def holds(self, x, z, margin=0.):
        """Whether waste lies there or close to it."""
        if not here.MOUNTAIN or math.dist((x, z), here.MOUNTAIN[:2]) > 1.4 * here.MOUNTAIN[2] + margin:
            return False
        return any(self.over(x + margin * a, z + margin * b) > .1 for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))

    # --- figures

    @property
    def area(self):
        """m² which were covered."""
        return TILE * TILE * len(self.covered)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.known), sorted(self.covered.items()), self.left, self.shown, self.sunk, self.digging]

    def restore(self, saved):
        """The relief is put back with that of the whole map."""
        self.ordered, known, covered, self.left, self.shown, self.sunk, self.digging = saved
        self.known, self.covered = set(known), dict(covered)
        if not self.known <= set(range(SIDES)) or not self.covered.keys() <= set(range(len(self.tiles))) or not 0 <= self.left <= here.MOUNTAIN_KG:
            raise ValueError("Unknown mountain")
        self.uncover()
        for tile in self.covered:
            self.quicken(tile)
        if self.covered:
            self.nature.refresh()
