"""The first camp of the quarry: what stands there, in metres, turned by an angle (0 looks towards +z)."""
import math

from .pond import flooded_cells
from .ruins import solid_circles

DEPOT = (73., 82.)
HOME = (72., 88.)           # in front of the depot: tools and loads are taken and left there
FIRE = (55., 97.)
HUT = (45., 84., 1.1)
TENTS = ((48., 106., 1.9), (55., 109., 2.7), (62., 108., 3.4))
RACK = (79., 87., -2.6)
BARROWS = tuple((77.8 + 1.1 * n, 83.6, .15 * (n % 2)) for n in range(4))     # where those nobody uses are left
WATER = (50., 79., .4)
CASK = FIRE[0] + 3.1, FIRE[1] + .9      # of drinking water
FILTER = 52.2, 79.9           # beside the barrels
COOK = FIRE[0] - .24, FIRE[1] - 1.48     # where one works at the fire
LOGS = tuple((FIRE[0] + 2.3 * math.sin(a), FIRE[1] + 2.3 * math.cos(a), a + math.pi) for a in (.4, 2.2, 4.4))
# the middle of each log, then both sides of it
SEATS = tuple((x - side * math.cos(turn), z + side * math.sin(turn), turn) for side in (0., -.55, .55) for x, z, turn in LOGS)
BEDS = tuple((x + 1.2 * math.sin(turn), z + 1.2 * math.cos(turn), turn) for x, z, turn in TENTS)
# x, z and radius of what nobody walks through
SOLID = ((*HUT[:2], 3.2), (*DEPOT, 3.6), (*FIRE, .9), (*RACK[:2], .9), (*WATER[:2], 1.2), (*CASK, .5), (*FILTER, .6))


def solids(gone=()):
    """(x, z, radius) of all that stands on the map, without the ruins which are `gone`."""
    return *SOLID, *solid_circles(gone)


def closed_cells(terrain, gone=(), more=()):
    """Cells under the camp, the deep water, `more` circles and the ruins, except those which are `gone`."""
    size = terrain.cell_m
    found = flooded_cells(terrain)
    for x, z, radius in (*solids(gone), *more):
        for j in range(int((z - radius) / size), int((z + radius) / size) + 1):
            for i in range(int((x - radius) / size), int((x + radius) / size) + 1):
                if math.hypot((i + .5) * size - x, (j + .5) * size - z) < radius:
                    found.add((i, j))
    return found
