"""Relief of the scarred land: a wide plain, rolling a little, with its craters, the trench of the place of memory, two torn banks, the pool and its ditch."""
from array import array
import math
from random import Random

from .land import here
from .pond import shape
from .terrain import Terrain, noise, smooth
from .valley import along

HIGH, LOW = 35.5, 30.4      # altitude of the ground in the north-west and in the south-east
BED, END = .35, 27.8        # metres of the bed of the ditch under the pool, and its altitude past the map
BANK = 1.6, 9.              # metres from the middle of the ditch where its bank begins and ends
STEP = 4.4                  # metres of a torn bank
TRENCH = (262., 142.), (268., 151.), (276., 147.), (283., 153.), (291., 148.), (300., 156.)        # it zigzags
DEEP = 1.15                 # metres of the trench, long since softened
# places which are almost flat: x, z, and metres where they are, then join the ground: the camp, the village
YARDS = ((164., 260., 26., 54.), (256., 214., 26., 52.))


def small_craters():
    """(x, z, radius, depth) of those which are only seen: always the same ones."""
    rng, found = Random(here.SEED), []
    kept = [(here.FIRE, 46.), (here.POND, 46.), (here.SOILED, 30.), *((ruin[:2], 20.) for ruin in ((252., 238.), (272., 230.), (246., 192.))), *((place, 20.) for place in here.REFUGES), *((crater[:2], crater[2] + 8) for crater in here.CRATERS),
            *((slope[:2], 24.) for slope in here.SLOPES)]
    while len(found) < 46:
        x, z, radius = rng.uniform(50, 470), rng.uniform(40, 470), rng.uniform(2.6, 6.)
        ways = [*zip(here.ROAD_WAY, here.ROAD_WAY[1:]), *zip(here.OUTLET_WAY, here.OUTLET_WAY[1:]), *zip(here.BROOK, here.BROOK[1:]), *zip(here.TRAIL_WAY, here.TRAIL_WAY[1:])]
        if all(math.dist((x, z), at) > far + radius for at, far in kept) and all(math.dist((x, z), other[:2]) > radius + other[2] + 2 for other in found) and all(aside((x, z), a, b) > radius + 5 for a, b in ways):
            found.append((x, z, radius, .17 * radius))
    return found


def aside(point, a, b):
    (x, z), dx, dz = point, b[0] - a[0], b[1] - a[1]
    t = min(1., max(0., ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
    return math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)


def course():
    """[(x, z, altitude)]: the bed of the ditch, from the pool to beyond the map."""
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
        self.holes = (*here.CRATERS, *small_craters())
        self.levels = [self.ground(x, z) for x, z, *_ in YARDS]

    def ground(self, x, z):
        rough = self.rough
        y = HIGH - (HIGH - LOW) * smooth(120, 420, (x + z) / 2) + 2.6 * rough(x / 95, z / 95 + 7) + .9 * rough(x / 34, z / 34 + 4)
        outside = math.hypot(max(0., -x, x - self.size_m), max(0., -z, z - self.size_m))
        if outside > 60:
            y += smooth(60, 1000, outside) * (26 * (rough(x / 610 + 5, z / 610) + .45) + 11 * rough(x / 240, z / 240 + 21)) + 110 * smooth(1400, 4000, outside) * (.55 + rough(x / 900, z / 900 + 3))
        return y

    def at(self, x, z):
        y, bare = self.ground(x, z), 0.
        for (a, b, inner, outer), level in zip(YARDS, self.levels):
            y += (level - y) * (1 - smooth(inner, outer, math.hypot(x - a, z - b)))
        y += .18 * self.rough(x / 7, z / 7)
        for a, b, up in here.SLOPES[:-1]:           # the torn banks
            dx, dz = x - a, z - b
            ahead, across = dx * math.sin(up) + dz * math.cos(up), abs(dx * math.cos(up) - dz * math.sin(up))
            if across < 34 and -16 < ahead < 80:
                part = 1 - smooth(12, 32, across)
                y += STEP * smooth(-11, 11, ahead) * (1 - smooth(22, 78, ahead)) * part
                bare = max(bare, .8 * part * smooth(-12, -4, ahead + 7 * self.rough(x / 13, z / 13 + 3)) * (1 - smooth(4, 12, ahead + 7 * self.rough(x / 13, z / 13 + 3))) * smooth(-.5, .2, self.rough(x / 9 + 5, z / 9)))
        for a, b, radius, depth in self.holes:
            away = math.hypot(x - a, z - b) / radius
            if away < 1.7:          # a bowl, and the earth which was thrown around
                y += -depth * (1 - away * away) ** 2 if away < 1 else 0.
                y += .17 * depth * math.exp(-((away - 1.12) / .24) ** 2)
                bare = max(bare, .75 * (1 - smooth(.7, 1.45, away)))
        if 236 < x < 326 and 116 < z < 186:
            away = min(aside((x, z), a, b) for a, b in zip(TRENCH, TRENCH[1:]))
            y += -DEEP * (1 - smooth(.5, 2.2, away)) + .30 * math.exp(-((away - 3.) / 1.) ** 2)
            bare = max(bare, .7 * (1 - smooth(.8, 3.4, away)))
        y, bare = shape(x, z, y, bare, self.finer)
        near, _, bed, _ = along(self.points, x, z)
        if near < BANK[1] + 8:          # the ditch
            carved = bed + (max(y, bed + .8) - bed) * smooth(*BANK, near)
            y = min(y, carved) if math.dist((x, z), here.POND) < 26 else carved
            bare = max(bare, 1 - smooth(1.8, 3.6, near))
        return y, bare


def scars(cells, cell_m, seed):
    """The map, corner by corner."""
    made, heights, bare = Plain(cells * cell_m, seed), array("f"), array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            y, dug = made.at(i * cell_m, j * cell_m)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, lambda x, z: made.at(x, z)[0])
