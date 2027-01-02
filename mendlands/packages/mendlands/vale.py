"""Relief of the valley of seeds: a wide valley which goes down to the south, terraces which were ploughed for centuries, the lake and the bed of the stream."""
from array import array
import math

from .land import here
from .pond import shape
from .terrain import Terrain, noise, smooth
from .valley import along

BED, END = .35, 24.5        # metres of the bed of the stream under the lake, and its altitude past the map
BANK = 1.6, 4.4             # metres from the middle of the stream where its bank begins and ends
HIGH = 1.05                 # metres of its banks
FLAT, EDGE = 62., 300.      # metres from the stream to the end of the terraces, and to the top of the sides
SIDES = 21.                 # metres of the sides
STEP = .9                  # metres from a terrace to the next


def course():
    """[(x, z, altitude)]: the bed of the stream, from the lake to beyond the map."""
    way = [(here.OUTLET_WAY[0][0], here.OUTLET_WAY[0][1] - 10), *here.OUTLET_WAY, *here.BROOK, (262., 700.)]
    long = [0.]
    for a, b in zip(way, way[1:]):
        long.append(long[-1] + math.dist(a, b))
    return [(x, z, here.LEVEL - BED + (END - here.LEVEL + BED) * far / long[-1]) for (x, z), far in zip(way, long)]


class Vale:
    """Gives the height of a point and how bare it is, on the map and around it."""

    def __init__(self, size_m, seed):
        self.size_m, self.points = size_m, course()
        self.rough, self.finer = noise(seed), noise(seed + 1)
        self.north = [(262., -700., 78.), (258., -60., 46.), (250., 60., 36.), *self.points]      # the whole line of the valley

    def at(self, x, z):
        rough = self.rough
        away, _, bed, _ = along(self.north, x, z)
        level = self.level(z)
        bed += (level - bed) * smooth(8, 60, away)
        winding = away + 30 * rough(x / 130 + 3, z / 130)
        y = bed + HIGH + .2 + (SIDES + 9 * rough(x / 170, z / 170 + 9)) * smooth(FLAT, EDGE, winding) ** 1.15
        y += 1.5 * rough(x / 70 + 2, z / 70) * smooth(FLAT - 10, EDGE, away)
        steps = (winding - FLAT) / 30          # what is left of the terraces, above the flat ground
        if 0 < steps < 4:
            y += STEP * (smooth(.35, .65, steps % 1) - steps % 1) * min(1., steps, 4 - steps)
        y += .10 * rough(x / 9, z / 9)
        outside = math.hypot(max(0., -x, x - self.size_m), max(0., -z, z - self.size_m))
        if outside > 60:
            y += smooth(60, 1100, outside) * (44 * (rough(x / 610 + 5, z / 610) + .5) + 17 * rough(x / 240, z / 240 + 21)) + 170 * smooth(1200, 3800, outside) * (.55 + rough(x / 900, z / 900 + 3))
        y, bare = shape(x, z, y, .25 * smooth(.45, .7, .5 + .5 * rough(x / 34 + 9, z / 34)) * (1 - smooth(FLAT, 1.6 * FLAT, away)), self.finer)
        near, _, bed, _ = along(self.points, x, z)
        if near < BANK[1] + 3:          # the stream has cut its bed
            carved = bed + (max(y, bed + HIGH) - bed) * smooth(*BANK, near)
            y = min(y, carved) if math.dist((x, z), here.POND) < 24 else carved         # the lake keeps its depth
            bare = max(bare, 1 - smooth(1.6, 3.4, near))
        return y, bare

    def level(self, z):
        """Altitude of the bottom of the valley at this distance to the south."""
        for (_, az, ay), (_, bz, by) in zip(self.north, self.north[1:]):
            if z < bz:
                return ay + (by - ay) * max(0., (z - az) / (bz - az))
        return self.north[-1][2]


def vale(cells, cell_m, seed):
    """The map, corner by corner."""
    made, heights, bare = Vale(cells * cell_m, seed), array("f"), array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            y, dug = made.at(i * cell_m, j * cell_m)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, lambda x, z: made.at(x, z)[0])
