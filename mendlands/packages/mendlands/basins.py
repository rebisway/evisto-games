"""Hollows dug with the spade. The ground taken from the middle makes the bank around: none is lost. The rain fills them."""
import math

from .land import here
from .pond import near_pond

STAGES = 4              # times the relief changes while somebody digs
EFFORT = 160            # against the speed of the spade, see agents.TOOLS
STONES = 48             # kg of gravel picked out of the ground of a basin
DEEP = .9               # metres dug in the middle
# part of the depth by distance from the middle, in cells, then part of the bank
DUG = {0: 1., 1: .82, 2: .45}               # squared distances
BANK = {4: 1., 5: .9, 8: .45, 9: .3, 10: .25}
RADIUS = 4.             # metres from the middle to the top of the bank
REACH = 6.5             # metres around which the ground moves
MOIST = 14.             # metres from the shore where plants find its water
LEAST = .05             # metres of water worth showing


def shape():
    """{(i, j): metres} the corners move by, from the one in the middle. They add up to 0."""
    cells = [(i, j) for i in range(-3, 4) for j in range(-3, 4)]
    dug = {(i, j): -DEEP * DUG[i * i + j * j] for i, j in cells if i * i + j * j in DUG}
    bank = {(i, j): BANK[i * i + j * j] for i, j in cells if i * i + j * j in BANK}
    high = -sum(dug.values()) / sum(bank.values())
    return {**dug, **{corner: part * high for corner, part in bank.items()}}


SHAPE = shape()
VOLUME = -4 * sum(delta for delta in SHAPE.values() if delta < 0)       # m³ dug in a basin, for corners 2 m apart


class Basin:
    """Stands for a site in what the inhabitants do, see chores.Dig."""

    def __init__(self, terrain, x, z, done=0, effort=EFFORT, volume=0.):
        self.terrain = terrain
        self.i, self.j = round(x / terrain.cell_m), round(z / terrain.cell_m)
        self.x, self.z = self.i * terrain.cell_m, self.j * terrain.cell_m
        self.done, self.effort = done, effort       # the effort goes down to what is done when the order is taken back
        self.volume = volume                        # m³ of water
        self.under_way = 0
        self.level = self.seen = -math.inf          # altitude of the water, now and when the plants around were last drawn
        self.measure()

    @property
    def stage(self):
        return min(STAGES, STAGES * self.done // EFFORT)

    @property
    def dug(self):
        """Whether nobody has to work there any more."""
        return self.done >= self.effort

    def at(self, x, z):
        return self.x + x, self.z + z

    def build(self, effort):
        """Some digging is done."""
        before = self.stage
        self.done = min(self.effort, self.done + effort)
        part = (self.stage - before) / STAGES
        if part:
            for (i, j), delta in SHAPE.items():
                self.terrain.raise_corner(self.i + i, self.j + j, part * delta)
        self.measure()

    # --- water

    @property
    def brim(self):
        """Altitude at which the water runs over the bank."""
        return min(self.terrain.corner(self.i + i, self.j + j) for i, j in SHAPE if 4 <= i * i + j * j <= 5) - .06

    def holds(self, level):
        """m³ of water under an altitude."""
        area = self.terrain.cell_m ** 2
        return area * sum(max(0., level - self.terrain.corner(self.i + i, self.j + j)) for i, j in SHAPE if i * i + j * j <= 2)

    @property
    def most(self):
        return self.holds(self.brim) if self.stage else 0.

    @property
    def room(self):
        return max(0., self.most - self.volume)

    def pour(self, volume):
        """Add water, or take some with a volume below 0. True when its level has changed enough to be seen."""
        if volume < 0 and not self.volume:
            return False
        self.volume = min(self.most, max(0., self.volume + volume))
        return self.measure()

    def measure(self):
        """Find the level of the water, by steps of 2 cm."""
        low = high = self.terrain.corner(self.i, self.j)
        if self.volume > 0:
            high = max(low, self.brim)
            for _ in range(14):
                middle = (low + high) / 2
                low, high = (middle, high) if self.holds(middle) < self.volume else (low, middle)
        level = round(50 * high) / 50
        if high - self.terrain.corner(self.i, self.j) < LEAST:
            level = -math.inf
        changed, self.level = level != self.level, level
        return changed

    def depth(self, x, z):
        """Metres of water at a point, below 0 when it is dry."""
        return self.level - self.terrain.height(x, z) if math.dist((x, z), (self.x, self.z)) < RADIUS + .5 else -math.inf

    def moisture(self, x, z):
        """Water within the reach of the roots, from 0 to 1 beside the shore."""
        if self.level == -math.inf:
            return 0.
        away = min(1., max(0., (math.dist((x, z), (self.x, self.z)) - RADIUS) / MOIST))
        return 1 - away * away * (3 - 2 * away)


def pack(basin):
    return [basin.x, basin.z, basin.done, basin.effort, basin.volume]


def refusal(town, x, z):
    """Why no basin can be dug there, or None."""
    terrain, basin = town.terrain, Basin(town.terrain, x, z)
    middle, edge = (basin.x, basin.z), REACH + 3
    if not all(edge < v < terrain.size_m - edge for v in middle):
        return "outside"
    if near_pond(*middle) and terrain.height(*middle) < here.LEVEL + 1:
        return "hollow"
    around = [(basin.i + i, basin.j + j) for i in range(-3, 3) for j in range(-3, 3)]
    if max(terrain.slope(cell) for cell in around) > .16:
        return "steep_basin"
    if any(cell in town.paths.closed for cell in around):
        return "taken"
    if any(math.dist(middle, point) < reach for reach, points in town.standing for point in points):
        return "taken"
    if any(item.loose and math.dist(middle, (item.x, item.z)) < REACH for item in town.items):
        return "waste_there"
    if town.paths.far(middle) == math.inf:
        return "far_away"
    return None
