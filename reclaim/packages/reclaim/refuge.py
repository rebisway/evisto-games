"""The last living corner of the quarry: a pond in its meadow, from which nature will come back."""
import math

from .terrain import smooth

POND = 168., 56.            # middle of the pond
WIDE, LONG = 13., 1.5       # metres of its half width, and how much longer it is along x
LEVEL = 32.7                # altitude of the water
DEEP, BANK = 2.8, .8        # metres of the bottom under the water, and of the banks above it
REACH = 95.                 # metres around the pond where the ground may be alive
FLOODED = .35               # metres of water nobody walks through


def shore(x, z, rough):
    """Metres to the shore, below 0 in the pond, `rough` being the noise of the relief."""
    return (math.hypot((x - POND[0]) / LONG, z - POND[1]) - WIDE + 3.4 * rough(x / 13, z / 13 + 50) + 1.1 * rough(x / 5, z / 5 + 20))


def shape(x, z, y, dug, rough):
    """Height and ground of a point, the pond being dug: the ground goes from -1, alive, to 0, dry grass, and 1, bare."""
    if abs(x - POND[0]) > REACH or abs(z - POND[1]) > REACH:
        return y, dug
    away = shore(x, z, rough)
    aim = LEVEL + (BANK * (1 - math.exp(-away / 6)) if away > 0 else -DEEP * (1 - math.exp(away / 5)))
    y += (aim - y) * (1 - smooth(5, 26, away))
    alive = 1 - smooth(30, 58, away + 14 * rough(x / 24, z / 24 + 8))
    ground = dug - alive * (1 - dug)
    return y, max(ground, smooth(.2, 1.5, -away)) if away < -.2 else ground


def depth(terrain, x, z):
    """Metres of water at a point, below 0 when it is dry."""
    if abs(x - POND[0]) > 2.4 * WIDE or abs(z - POND[1]) > 1.8 * WIDE:
        return -math.inf
    return LEVEL - terrain.height(x, z)


def flooded_cells(terrain):
    size, found = terrain.cell_m, set()
    for j in range(int((POND[1] - 2 * WIDE) / size), int((POND[1] + 2 * WIDE) / size)):
        for i in range(int((POND[0] - 2.5 * WIDE) / size), int((POND[0] + 2.5 * WIDE) / size)):
            if terrain.cell(i * size, j * size) and depth(terrain, (i + .5) * size, (j + .5) * size) > FLOODED:
                found.add((i, j))
    return found
