"""The visitor, whom the player leads on foot over the relief, around the buildings and the machines."""
from dataclasses import dataclass, field
import math

from .agents import MOST
from .pond import FLOODED, depth

WALK, RUN = 3.2, 8.         # metres in a second, whatever the speed of the game
CLIMB = .9                  # metres per metre: nobody goes up nor down a steeper ground
AHEAD = .4                  # metres over which the slope is looked at
BORDER = 1.5                # metres kept from the edge of the map
VISITOR = MOST              # after the numbers of the inhabitants


@dataclass
class Walker:
    x: float
    z: float
    heading: float = 0.
    along: float = 0.       # metres done, for the steps
    moving: bool = False
    # What people.py asks about an inhabitant
    id: int = VISITOR
    state: str = "visit"
    route: object = None
    tool: object = None
    ready: bool = False
    barrow: bool = False
    item: object = None
    load: dict = field(default_factory=dict)

    def settle(self, paths):
        """Go to the nearest place from which the camp can be reached."""
        if paths.far((self.x, self.z)) == math.inf:
            size = paths.terrain.size_m
            around = ((self.x + away * math.sin(k * math.tau / 16), self.z + away * math.cos(k * math.tau / 16))
                      for away in range(1, int(size), 2) for k in range(16))
            self.x, self.z = next((point for point in around if paths.terrain.cell(*point) and paths.far(point) < math.inf), paths.home)

    def move(self, terrain, solids, side, ahead, yaw, metres):
        """Walk towards `ahead` and `side` of the direction `yaw`, sliding along what is in the way."""
        length = math.hypot(side, ahead)
        self.moving = False
        if not length or not metres:
            return
        sin, cos = math.sin(yaw), math.cos(yaw)
        dx, dz = ((side * cos + ahead * sin) * metres / length, (ahead * cos - side * sin) * metres / length)
        for step in ((dx, dz), (dx, 0.), (0., dz)):
            x, z = around(solids, (self.x, self.z), (self.x + step[0], self.z + step[1]))
            x, z = (min(terrain.size_m - BORDER, max(BORDER, v)) for v in (x, z))
            done = math.dist((x, z), (self.x, self.z))
            if done > .1 * metres and self.easy(terrain, (x - self.x) / done, (z - self.z) / done):
                self.x, self.z, self.along, self.moving = x, z, self.along + done, True
                return

    def easy(self, terrain, dx, dz):
        rise = terrain.height(self.x + dx * AHEAD, self.z + dz * AHEAD) - terrain.height(self.x, self.z)
        ahead = depth(terrain, self.x + dx * AHEAD, self.z + dz * AHEAD)
        return abs(rise) < CLIMB * AHEAD and (ahead < 1.5 * FLOODED or ahead < depth(terrain, self.x, self.z))


def around(solids, start, end):
    """The end of a step, put back outside of the circles which it enters. Who is already inside may leave."""
    x, z = end
    for cx, cz, radius in solids:
        away = math.hypot(x - cx, z - cz)
        if 0 < away < radius <= math.dist(start, (cx, cz)) + 1e-6:
            x, z = cx + (x - cx) * radius / away, cz + (z - cz) * radius / away
    return x, z
