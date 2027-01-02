"""What stands on the map and stops a walker. The places of the first camp are in land.py."""
import math

from .land import here
from .pond import flooded_cells
from .ruins import solid_circles


def solids(gone=()):
    """(x, z, radius) of all that stands on the map, without the ruins which are `gone`."""
    return *here.CAMP_SOLID, *solid_circles(gone)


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
