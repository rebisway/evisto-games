"""Relief of the landfill: a broad valley, the mountain of waste which fills it, the basin and the bed of the brook."""
from array import array
import math

from .land import here
from .mountain import heap
from .pond import shape
from .terrain import Terrain, noise, smooth
from .valley import along

HIGH, LOW = 34.5, 30.3      # altitude of the ground in the north-west and in the south-east
BED, END = .35, 26.2        # metres of the bed of the brook under the basin, and its altitude past the map
BANK = 1.5, 8.              # metres from the middle of the brook where its bank begins and ends
# places which are almost flat: x, z, and metres where they are, then join the ground: the camp, the sorting hall
YARDS = ((146., 260., 30., 56.), (196., 196., 20., 40.))


def course():
    """[(x, z, altitude)]: the bed of the brook, from the basin to beyond the map."""
    way = [(here.OUTLET_WAY[0][0], here.OUTLET_WAY[0][1] - 10), *here.OUTLET_WAY, *here.BROOK, (700., 420.)]
    long = [0.]
    for a, b in zip(way, way[1:]):
        long.append(long[-1] + math.dist(a, b))
    return [(x, z, here.LEVEL - BED + (END - here.LEVEL + BED) * far / long[-1]) for (x, z), far in zip(way, long)]


class Valley:
    """Gives the height of a point and how bare it is, on the map and around it."""

    def __init__(self, size_m, seed):
        self.size_m, self.points = size_m, course()
        self.rough, self.finer = noise(seed), noise(seed + 1)
        self.levels = [self.ground(x, z) for x, z, *_ in YARDS]

    def ground(self, x, z):
        rough = self.rough
        side = .8 * (x - 290) - .6 * (z - 300)          # from the bottom of the valley, which goes down to the south-east
        y = HIGH - (HIGH - LOW) * smooth(150, 420, (x + z) / 2) + 15 * smooth(95, 290, abs(side)) + 2.2 * rough(x / 80, z / 80 + 7) + 1. * rough(x / 29, z / 29 + 4)
        outside = math.hypot(max(0., -x, x - self.size_m), max(0., -z, z - self.size_m))
        if outside > 60:
            y += smooth(60, 1000, outside) * (36 * (rough(x / 610 + 5, z / 610) + .45) + 15 * rough(x / 240, z / 240 + 21)) + 150 * smooth(1200, 3800, outside) * (.55 + rough(x / 900, z / 900 + 3))
        return y

    def at(self, x, z):
        y, bare = self.ground(x, z), 0.
        for (a, b, inner, outer), level in zip(YARDS, self.levels):
            y += (level - y) * (1 - smooth(inner, outer, math.hypot(x - a, z - b)))
        y += .2 * self.rough(x / 7, z / 7)
        high = heap(x, z, self.finer)
        y, bare = shape(x, z, y + high, max(bare, smooth(.05, .8, high)), self.finer)
        away, _, bed, _ = along(self.points, x, z)
        if away < BANK[1] + 8:          # the brook has cut its bed
            carved = bed + (max(y, bed + .8) - bed) * smooth(*BANK, away)
            y = min(y, carved) if math.dist((x, z), here.POND) < 26 else carved         # the basin keeps its depth
            bare = max(bare, 1 - smooth(1.8, 3.6, away))
        return y, bare


def landfill(cells, cell_m, seed):
    """The map, corner by corner."""
    made, heights, bare = Valley(cells * cell_m, seed), array("f"), array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            y, dug = made.at(i * cell_m, j * cell_m)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, lambda x, z: made.at(x, z)[0])
