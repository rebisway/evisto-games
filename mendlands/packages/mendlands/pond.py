"""The hollow of the quarry where a pond comes back: dry at first, it fills when the ground around it lives again."""
import math

from .land import here
from .terrain import smooth

WIDE, LONG = 13., 1.5       # metres of its half width, and how much longer it is along x
DEEP, BANK = 2.8, .8        # metres of the bottom under this level, and of the banks above it
REACH = 95.                 # metres around the pond where the hollow may change the ground
MOUTH = 3.4                 # metres around the first pieces of an open stream where one can wade, to clear it whatever the water
FLOODED = .35               # metres of water nobody walks through
MOIST = 45.                 # metres from the shore where plants still find its water
BESIDE = 22.                # the same from the stream
SHALLOWS = .4               # metres of water when the spring begins to run


def shore(x, z, rough):
    """Metres to the shore, below 0 in the hollow, `rough` being the noise of the relief."""
    return (math.hypot((x - here.POND[0]) / LONG, z - here.POND[1]) - WIDE + 3.4 * rough(x / 13, z / 13 + 50) + 1.1 * rough(x / 5, z / 5 + 20))


def shape(x, z, y, dug, rough):
    """Height and ground of a point, the hollow being dug, with the dried mud of its bottom."""
    if abs(x - here.POND[0]) > REACH or abs(z - here.POND[1]) > REACH:
        return y, dug
    away = shore(x, z, rough)
    aim = here.LEVEL + (BANK * (1 - math.exp(-away / 6)) if away > 0 else -DEEP * (1 - math.exp(away / 5)))
    return y + (aim - y) * (1 - smooth(5, 26, away)), max(dug, smooth(.2, 1.5, -away)) if away < -.2 else dug


def near_pond(x, z):
    return abs(x - here.POND[0]) <= 2.4 * WIDE and abs(z - here.POND[1]) <= 1.8 * WIDE


def in_hollow(terrain, x, z):
    """Whether the full pond covers a point."""
    return near_pond(x, z) and terrain.height(x, z) < here.LEVEL


def depth(terrain, x, z):
    """Metres of water at a point, below 0 when it is dry."""
    pond = terrain.water - terrain.height(x, z) if near_pond(x, z) else -math.inf
    return max(pond, *(basin.depth(x, z) for basin in terrain.basins)) if terrain.basins else pond


def moisture(terrain, x, z):
    """Water within the reach of the roots, from 0, far from any, to 1 on the shore."""
    around = max((basin.moisture(x, z) for basin in terrain.basins), default=0.)
    if terrain.water == -math.inf:
        return around
    if terrain.flowing:         # the stream waters its banks
        around = max(around, 1 - smooth(4, BESIDE, min(math.hypot(x - a, z - b) for a, b, _ in here.OUTLET)))
    away = math.hypot((x - here.POND[0]) / LONG, z - here.POND[1]) - WIDE
    return max(around, 1 - smooth(0, MOIST, away))


def level_for(life):
    """Altitude of the water for a part of living ground around, -inf when the spring is dry."""
    if life < .12:
        return -math.inf
    return here.LEVEL - (DEEP - SHALLOWS) * (1 - smooth(.12, .55, life))


def flooded_cells(terrain):
    size, found = terrain.cell_m, set()
    for basin in terrain.basins:
        if basin.level > -math.inf:
            found.update((i, j) for i in range(basin.i - 3, basin.i + 3) for j in range(basin.j - 3, basin.j + 3)
                         if basin.depth((i + .5) * size, (j + .5) * size) > FLOODED)
    if terrain.water == -math.inf:
        return found
    for j in range(int((here.POND[1] - 2 * WIDE) / size), int((here.POND[1] + 2 * WIDE) / size)):
        for i in range(int((here.POND[0] - 2.5 * WIDE) / size), int((here.POND[0] + 2.5 * WIDE) / size)):
            x, z = (i + .5) * size, (j + .5) * size
            if terrain.cell(i * size, j * size) and depth(terrain, x, z) > FLOODED and not (here.BROOK and any(math.dist((x, z), piece[:2]) < MOUTH for piece in here.OUTLET[:4])):
                found.add((i, j))
    return found
