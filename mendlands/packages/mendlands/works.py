"""Relief of the rust works: a plain with yards of concrete, the basin of the plant and the cutting of its canal."""
from array import array
import math

from .land import here
from .pond import shape
from .terrain import Terrain, noise, smooth
from .valley import along

HIGH, LOW = 33.2, 30.2      # altitude of the plain in the north-west and in the south-east
BED, END = .35, 27.6        # metres of the bed of the canal under the basin, and its altitude past the map
BANK = 1.4, 10.             # metres from the middle of the canal where its bank begins and ends
# yards: x and z of two corners, and how bare they are: the halls, the soiled yard, the camp
YARDS = ((204., 196., 394., 304., 1.), (196., 318., 246., 364., .8), (122., 232., 196., 284., .25))
BLEND = 9.                  # metres from a yard to the plain


def course():
    """[(x, z, altitude)]: the bed of the canal, from the basin to beyond the map."""
    way = [(here.OUTLET_WAY[0][0], here.OUTLET_WAY[0][1] - 10), *here.OUTLET_WAY, *here.BROOK, (700., 412.)]
    long = [0.]
    for a, b in zip(way, way[1:]):
        long.append(long[-1] + math.dist(a, b))
    return [(x, z, here.LEVEL - BED + (END - here.LEVEL + BED) * far / long[-1]) for (x, z), far in zip(way, long)]


class Plain:
    """Gives the height of a point and how bare it is, on the map and around it."""

    def __init__(self, size_m, seed):
        self.size_m, self.points = size_m, course()
        self.rough, self.finer = noise(seed), noise(seed + 1)
        self.levels = [self.plain((x0 + x1) / 2, (z0 + z1) / 2) for x0, z0, x1, z1, _ in YARDS]

    def plain(self, x, z):
        rough = self.rough
        y = HIGH - (HIGH - LOW) * smooth(180, 430, (x + z) / 2) + 1.3 * rough(x / 90, z / 90 + 7) + .7 * rough(x / 31, z / 31 + 4)
        outside = math.hypot(max(0., -x, x - self.size_m), max(0., -z, z - self.size_m))
        if outside > 60:
            y += smooth(60, 900, outside) * (26 * (rough(x / 610 + 5, z / 610) + .5) + 10 * rough(x / 240, z / 240 + 21)) + 130 * smooth(1300, 3800, outside) * (.55 + rough(x / 900, z / 900 + 3))
        return y

    def at(self, x, z):
        y, bare = self.plain(x, z) + .18 * self.rough(x / 7, z / 7), 0.
        for (x0, z0, x1, z1, ground), level in zip(YARDS, self.levels):
            away = math.hypot(max(0., x0 - x, x - x1), max(0., z0 - z, z - z1))
            if away < BLEND:
                part = 1 - smooth(0, BLEND, away)
                y += (level + .05 * self.rough(x / 9, z / 9) - y) * part
                bare = max(bare, ground * smooth(.75, 1., part))
        y, bare = shape(x, z, y, bare, self.finer)
        away, _, bed, _ = along(self.points, x, z)
        if away < BANK[1] + 8:          # the cutting of the canal
            top = max(y, bed + .8)
            carved = bed + (top - bed) * smooth(*BANK, away)
            y = min(y, carved) if math.dist((x, z), here.POND) < 26 else carved         # the basin keeps its depth
            bare = max(bare, 1 - smooth(1.8, 3.6, away))
        return y, bare


def works(cells, cell_m, seed):
    """The map, corner by corner."""
    made, heights, bare = Plain(cells * cell_m, seed), array("f"), array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            y, dug = made.at(i * cell_m, j * cell_m)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, lambda x, z: made.at(x, z)[0])
