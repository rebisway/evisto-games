"""The soiled terrace: an old fuel depot whose oil went into the ground. It is studied, then the worst is dug out
and compost brings back to life what is left."""
from array import array
import math

from .groundwork import Ground

MIDDLE = 68., 152.          # of the terrace, south of the road
COLUMNS, ROWS, SIDE = 6, 4, 5.      # pieces, and metres along their side
LEAKS = ((-6.5, -3., 1.05, 5.25), (4., 3.5, .95, 5.5), (10.5, -5., .75, 4.25))    # x, z, strength and reach of the old drums
TRACE = .06                 # of pollution everywhere
CLEAN = .25                 # risk under which the ground is good again
WORST = .5                  # risk from which it is to be dug out
LEFT = .10                  # part which stays under what was dug out
EARTH = 16                  # kg of soiled earth of a piece
HALF = 1.6                  # days in which the life of the compost halves what is left
ACRE = SIDE * SIDE          # m² of a piece


def spots():
    """[(x, z)] of the middle of each piece, row by row."""
    return [(MIDDLE[0] + SIDE * (i - (COLUMNS - 1) / 2), MIDDLE[1] + SIDE * (j - (ROWS - 1) / 2)) for j in range(ROWS) for i in range(COLUMNS)]


SPOTS = spots()


def leaked(x, z):
    """Risk at a point when the game begins, from 0 to 1."""
    x, z = x - MIDDLE[0], z - MIDDLE[1]
    return min(1., TRACE + sum(strong * math.exp(-((x - a) ** 2 + (z - b) ** 2) / (reach * reach)) for a, b, strong, reach in LEAKS))


FIRST = array("f", (leaked(x, z) for x, z in SPOTS))


def inside(x, z, margin=0.):
    return abs(x - MIDDLE[0]) < COLUMNS * SIDE / 2 + margin and abs(z - MIDDLE[1]) < ROWS * SIDE / 2 + margin


class Soil(Ground):
    name, kind, load = "soil", "organic_waste", 4

    def __init__(self):
        super().__init__()
        self.risk = array("f", FIRST)   # of each piece
        self.known = set()              # studied
        self.fed = set()                # with compost

    def spot(self, number):
        return SPOTS[number]

    @property
    def studied(self):
        return len(self.known) == len(SPOTS)

    @property
    def done(self):
        return self.studied and max(self.risk) <= CLEAN

    def tasks(self):
        for number in range(len(SPOTS)):
            if number not in self.known:
                yield "survey", number
        if self.studied:
            order = sorted(range(len(SPOTS)), key=lambda number: -self.risk[number])
            yield from (("dig_out", number) for number in order if self.risk[number] > WORST)
            yield from (("spread", number) for number in order if CLEAN < self.risk[number] <= WORST and number not in self.fed)

    def did(self, town, task, number):
        if task == "survey":
            self.known.add(number)
        elif task == "spread":
            self.fed.add(number)
        else:
            self.risk[number] *= LEFT
            town.drop("soiled_earth", EARTH, *SPOTS[number])

    def step(self, days):
        """The compost works by itself, down to the traces."""
        for number in self.fed:
            before = self.risk[number]
            if before > TRACE:
                self.risk[number] = max(TRACE, before * .5 ** (days / HALF))
                self.changes += (before > CLEAN) != (self.risk[number] > CLEAN)

    def soiled(self, x, z):
        """Whether nothing can be planted nor built there."""
        return inside(x, z) and any(risk > CLEAN and abs(x - a) <= SIDE / 2 and abs(z - b) <= SIDE / 2 for risk, (a, b) in zip(self.risk, SPOTS))

    def cells(self, terrain):
        """Cells of the pieces which are still soiled."""
        size, half = terrain.cell_m, SIDE / 2
        return {(i, j) for risk, (x, z) in zip(self.risk, SPOTS) if risk > CLEAN
                for i in range(int((x - half) / size), int((x + half) / size) + 1) for j in range(int((z - half) / size), int((z + half) / size) + 1)}

    # --- figures

    @property
    def area(self):
        """m² which were studied."""
        return ACRE * len(self.known)

    @property
    def removed(self):
        """Percent of the pollution which is gone."""
        return 100 * (1 - sum(self.risk) / sum(FIRST))

    @property
    def healthy(self):
        """Percent of the terrace which is good again, as far as it is known."""
        return 100 * sum(self.risk[number] <= CLEAN for number in self.known) / len(SPOTS)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.known), sorted(self.fed), list(self.risk)]

    def restore(self, saved):
        self.ordered, known, fed, risk = saved
        self.known, self.fed, self.risk = set(known), set(fed), array("f", risk)
        if len(self.risk) != len(SPOTS) or not self.known | self.fed <= set(range(len(SPOTS))):
            raise ValueError("Unknown ground")
