"""Relief of the burnt forest: a valley which goes down to the south, the bed of its stream, and steep banks."""
from array import array
import math

from .land import here
from .pond import shape
from .terrain import Terrain, noise, smooth

AXIS = (270., -60.), (262., 60.), (248., 150.)      # of the valley above the pond; it then follows the stream
TOP, BED, END = 47., .35, 12.       # altitude of the valley in the north, metres of the bed under the pond, and its altitude past the map
FLANK = 27.                 # metres from the bed of the valley to the plateaus
BANKS = 1.1                 # metres of the banks of the stream
STEP = 5.2                  # metres of a steep bank
FLAT = 26., 62.             # metres around the fire: the ground is flat, then joins the valley


def course():
    """[(x, z, altitude)]: the lowest line of the valley, from the north to the south."""
    way = [(here.OUTLET_WAY[0][0], here.OUTLET_WAY[0][1] - 10), *here.OUTLET_WAY, *here.BROOK, (here.BROOK[-1][0] - 20, 700.)]
    long = [0.]
    for a, b in zip(way, way[1:]):
        long.append(long[-1] + math.dist(a, b))
    first = here.LEVEL - BED
    down = [(x, z, first + (END - first) * (along / long[-1]) ** .9) for (x, z), along in zip(way, long)]
    return [(*AXIS[0], TOP), (*AXIS[1], 40.), (*AXIS[2], here.LEVEL + 1.), *down]


def along(points, x, z):
    """(metres to the line, side of it, altitude of its nearest point, number of its stretch)."""
    best = math.inf, 1, 0., 0
    for n, ((ax, az, ay), (bx, bz, by)) in enumerate(zip(points, points[1:])):
        dx, dz = bx - ax, bz - az
        t = min(1., max(0., ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        u, v = x - ax - t * dx, z - az - t * dz
        away = math.hypot(u, v)
        if away < best[0]:
            best = away, 1 if u * dz - v * dx > 0 else -1, ay + t * (by - ay), n
    return best


def level(points, z):
    """Altitude of this line across from a point: away from the stream, the valley goes down evenly."""
    for (_, az, ay), (_, bz, by) in zip(points, points[1:]):
        if z < bz:
            return ay + (by - ay) * max(0., (z - az) / (bz - az))
    return points[-1][2]


class Valley:
    """Gives the height of a point and how bare it is, on the map and around it."""

    def __init__(self, size_m, seed):
        self.size_m, self.points = size_m, course()
        self.rough, self.finer = noise(seed), noise(seed + 1)
        mill = next(ruin for ruin in here.RUINS if ruin.kind == "sawmill")
        self.yards = ((here.FIRE[0] + 4, here.FIRE[1], *FLAT), (mill.x, mill.z, 9., 36.))       # x, z, and metres where they are flat, then join the valley
        self.flat = self.sides(*here.FIRE, *along(self.points, *here.FIRE))[0]

    def sides(self, x, z, away, side, bed, stretch):
        """The valley, its plateaus and the steep banks."""
        rough = self.rough
        bed += (level(self.points, z) - bed) * smooth(8, 60, away)
        winding = away + 14 * rough(x / 90 + 3, z / 90)
        y = bed + BANKS + (FLANK + 7 * rough(x / 170, z / 170 + 9)) * smooth(12, 190, winding) + .035 * away
        y += (2.6 * rough(x / 60 + 2, z / 60) + 1.2 * rough(x / 23, z / 23 + 4)) * smooth(8, 50, away) + .25 * rough(x / 7, z / 7)
        bare = 0.
        for a, b, up in here.SLOPES[:-1]:
            dx, dz = x - a, z - b
            ahead, across = dx * math.sin(up) + dz * math.cos(up), abs(dx * math.cos(up) - dz * math.sin(up))
            if across < 40 and -16 < ahead < 90:
                part = 1 - smooth(13, 38, across)
                y += STEP * smooth(-11, 11, ahead) * (1 - smooth(24, 90, ahead)) * part
                bare = max(bare, .8 * part * smooth(-12, -6, ahead) * (1 - smooth(6, 12, ahead)))
        outside = math.hypot(max(0., -x, x - self.size_m), max(0., -z, z - self.size_m))
        if outside > 60:
            y += smooth(60, 1100, outside) * (40 * (rough(x / 610 + 5, z / 610) + .5) + 17 * rough(x / 240, z / 240 + 21)) + 150 * smooth(1200, 3800, outside) * (.55 + rough(x / 900, z / 900 + 3))
        return y, bare

    def at(self, x, z):
        near = along(self.points, x, z)
        y, bare = self.sides(x, z, *near)
        for a, b, inner, outer in self.yards:
            y += (self.flat - y) * (1 - smooth(inner, outer, math.hypot(x - a, z - b)))
        y, bare = shape(x, z, y, bare, self.finer)
        away, _, bed, stretch = near
        if stretch >= len(AXIS) and away < 14:          # the stream has cut its bed
            y += (bed + BANKS * smooth(1.3, 4.6, away) - y) * (1 - smooth(4.6, 14, away))
            bare = max(bare, 1 - smooth(1.6, 3.4, away))
        return y, bare


def valley(cells, cell_m, seed):
    """The map, corner by corner."""
    made, heights, bare = Valley(cells * cell_m, seed), array("f"), array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            y, dug = made.at(i * cell_m, j * cell_m)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, lambda x, z: made.at(x, z)[0])
