"""The steep banks of the burnt forest, which the rain washes away. They are studied with a stretch of the stream, then held by bundles of
burnt branches: the seeds which the rain no longer carries off come up behind them."""
import math

from .groundwork import Ground
from .land import here

COLUMNS, ROWS, SIDE = 3, 2, 5.      # pieces of a slope, and metres along their side
AREA = SIDE * SIDE                  # m² of a piece
ZONE = COLUMNS * ROWS               # pieces of a slope
CAN, GROWS = 4.4, 4.                # metres a held piece comes alive to, and days it takes
FALLS = .6                          # part of the mud which comes from the slopes, the rest from the banks of the stream
LESS = 30.                          # percent of the mud which must be held back


def spots():
    """[(x, z, heading)] of the middle of each piece, slope after slope; the heading goes across the slope."""
    return [(x + SIDE * ((i - (COLUMNS - 1) / 2) * math.cos(up) + (j - (ROWS - 1) / 2) * math.sin(up)),
             z + SIDE * (-(i - (COLUMNS - 1) / 2) * math.sin(up) + (j - (ROWS - 1) / 2) * math.cos(up)), up)
            for x, z, up in here.SLOPES for j in range(ROWS) for i in range(COLUMNS)]


class Slopes(Ground):
    name, kind, load = "slopes", "scrap_wood", 6

    def __init__(self, terrain, nature, lake):
        super().__init__()
        self.terrain, self.nature, self.lake = terrain, nature, lake
        self.spots = spots()
        self.steep = max(0, len(self.spots) - ZONE)     # the first pieces are to be held, the last ones are only studied
        self.known = set()
        self.held = {}              # days since each piece was held
        self.calm = 0.              # days in a row with enough mud held back

    def spot(self, number):
        return self.spots[number][:2]

    def tasks(self):
        for number in range(len(self.spots)):
            if number not in self.known:
                yield "survey", number
        for number in range(self.steep):
            if number in self.known and number not in self.held:
                yield "spread", number

    def did(self, town, task, number):
        if task == "survey":
            self.known.add(number)
        else:
            self.held[number] = 0.

    def step(self, days):
        """One tick: the grass comes up behind the bundles."""
        grew = False
        for number, age in self.held.items():
            if age < GROWS:
                self.held[number] = age + days
                if int(8 * age / GROWS) != int(8 * (age + days) / GROWS):
                    self.quicken(number)
                    grew = True
        if grew:
            self.nature.refresh()
        self.calm = self.calm + days if self.less >= LESS else 0.

    def quicken(self, number):
        self.nature.quicken(self.spot(number), CAN, round(8 * min(1., self.held[number] / GROWS)) / 8)

    def near(self, x, z):
        """The number of the piece a point is on, or None."""
        return next((n for n, (a, b, _) in enumerate(self.spots) if abs(a - x) < SIDE / 2 and abs(b - z) < SIDE / 2), None)

    # --- figures

    @property
    def studied(self):
        """How many slopes and stretches are known."""
        return sum(all(n in self.known for n in range(first, first + ZONE)) for first in range(0, len(self.spots), ZONE))

    @property
    def area(self):
        """m² which are held."""
        return AREA * len(self.held)

    @property
    def less(self):
        """Percent of the mud of the first day which the slopes and the stream do not lose any more, whatever the weather."""
        if not self.steep:
            return 0.
        slopes = sum(min(1., age / GROWS) for age in self.held.values()) / self.steep
        return 100 * (FALLS * slopes + (1 - FALLS) * self.lake.sided)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.known), sorted(self.held.items()), self.calm]

    def restore(self, saved):
        self.ordered, known, held, self.calm = saved
        self.known, self.held = set(known), dict(held)
        if not self.known <= set(range(len(self.spots))) or not self.held.keys() <= set(range(self.steep)):
            raise ValueError("Unknown slope")
        for number in self.held:
            self.quicken(number)
        self.nature.refresh()
