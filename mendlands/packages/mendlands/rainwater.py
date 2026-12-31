"""Water kept and caught by what the player builds: sheets which send the rain to the barrels or to a hollow, and the water tower."""
import math

from .basins import RADIUS
from .places import Place

HOLDS = 2.              # m³ in the drum of a tower
LARGE = 6.              # the same in the old tank
OUTLET = 2.75           # metres from the foot of a tower to the bottom of its drum
INLET = 4.1             # the same to its top, where the water comes in
WET = .04               # metres of rain in a shower
SHEET = 3., 2.4         # metres of a sheet, seen from above
LIP = 1.3               # metres from the foot of a sheet to its low edge
TO_BARRELS = 6.         # metres from the middle of a sheet to the barrels
TO_BASIN = RADIUS + 7.5     # the same to the middle of a hollow
CAUGHT = WET * SHEET[0] * SHEET[1]      # m³ a sheet sends in a shower


class Tank:
    """The drum of a tower: a water like the barrels for the pipes and the buckets."""

    def __init__(self, tower, volume=0.):
        self.tower, self.volume, self.holds = tower, volume, HOLDS
        self.x, self.z = tower.x, tower.z

    @property
    def room(self):
        return self.holds - self.volume

    def pour(self, volume):
        self.volume = min(self.holds, max(0., self.volume + volume))


class Tower(Place):
    outlet, inlet = OUTLET, INLET

    def __init__(self, kind, x, z, turn=0., held=(), done=0, volume=0.):
        super().__init__(kind, x, z, turn, held, done)
        self.tank = Tank(self, volume)


class BigTank(Tower):
    """The old tank of the quarry, on its cradle: large, but low."""
    outlet, inlet = .45, 2.5

    def __init__(self, *values):
        super().__init__(*values)
        self.tank.holds = LARGE


class RainSheet(Place):
    """Roof on low posts, whose low edge is towards +z."""

    @property
    def edge(self):
        return self.at(0, SHEET[1] / 2)


def receiver(terrain, barrels, x, z, turn=None):
    """The nearest water a sheet can be turned to from a point, or the one it faces once it has its `turn`. None when there is none."""
    found = [(math.dist((x, z), (barrels.x, barrels.z)) / TO_BARRELS, 0, barrels)]
    found += [(math.dist((x, z), (basin.x, basin.z)) / TO_BASIN, n, basin) for n, basin in enumerate(terrain.basins, 1) if basin.dug]
    found = [(away, n, vessel) for away, n, vessel in found if away <= 1 and (turn is None or math.cos(math.atan2(vessel.x - x, vessel.z - z) - turn) > .999)]
    return min(found)[2] if found else None
