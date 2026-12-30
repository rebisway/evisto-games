"""The drowned lands: relief, sea, buildings and plants of the fourth campaign."""

from array import array
from functools import lru_cache
import math

from .orma import Blueprint, lattice, smooth
from .realms import scatter
from .voxels import (BLUE, BRONZE, DARK, FRAME, GLASS, GROUND, HULL, ORE, PAD, PIPE, RELIC, ROCK, SAND, SOIL, TUFTS,
                     Terrain, VoxelWorld)

SIZE = 608
FLOOR = GROUND+1
HIGH, LOW = GROUND+.55, GROUND-23.45     # surface of the sea, before and after the finale
FLOAT = 1.3                              # depth of the feet of a swimmer at the surface
# Materials of this campaign, read by its shader.
(TOWER, ROOFTOP, CORAL, KELP, DECK, CANVAS, WEED, LAMP, GLOW, YELLOW, PAVE, RUST, BUBBLE, MEADOW) = range(120, 134)

ISLE, PORT, CAMP, WRECK = (74, 118), (164, 174), (124, 148), (228, 106)
CITY, LIGHT, YARD, RIFT = (324, 226), (462, 146), (458, 292), (524, 414)
COLONY, LANDING = (188, 458), (252, 300)
REGULATORS = ((104, 340), (334, 362), (442, 512))
CAPES = ((196, 236), (96, 206), (246, 172))     # headlands of the second mission
BUOYS = ((424, 118), (424, 176), (500, 170))    # measuring points of the strait
RIVERBED, DEPTH, RIFT_BED, SHALLOWS = 42, 31, 14, 47
# Places made level: centre, flat radius, height and width of the slope around them.
LEVELS = ((ISLE, 12, GROUND, 24), (PORT, 22, GROUND, 26), (CAMP, 17, GROUND, 26), (WRECK, 26, SHALLOWS, 16),
          (CITY, 44, RIVERBED, 14), (LIGHT, 15, GROUND, 24), (YARD, 24, GROUND, 26), (COLONY, 34, GROUND-3, 24),
          (LANDING, 34, RIVERBED, 14), *((site, 17, DEPTH, 20) for site in REGULATORS))
# Summits of the old mountains, still above the sea: centre, radius and height.
PEAKS = ((74, 100, 10, 66), (138, 196, 26, 74), (394, 74, 34, 90), (274, 44, 26, 80), (566, 236, 30, 94), (44, 262, 28, 84),
         (268, 556, 32, 86), (120, 560, 24, 78), (560, 548, 30, 88), (396, 428, 24, 74), (462, 128, 9, 69), (464, 254, 24, 74),
         (196, 236, 9, 65), (96, 206, 9, 67), (246, 172, 9, 66), (540, 74, 26, 80), (72, 420, 22, 76))
BASIN = (YARD[0]+7, YARD[1]+1, YARD[0]+60, YARD[1]+13)      # dock of the shipyard, open to the sea
BASIN_BED = 47
# Solid buildings: first corner from the site, width, depth and height of the roof.
CITY_BLOCKS = ((13, -16, 10, 11, 72), (26, -13, 11, 9, 55), (13, -33, 10, 11, 57), (26, -30, 9, 12, 78), (13, 6, 10, 10, 63),
               (26, 5, 9, 11, 71), (13, 20, 12, 10, 54), (29, 20, 9, 9, 48), (-12, 13, 9, 10, 58), (-25, 13, 10, 11, 69),
               (-37, 13, 9, 9, 51), (17, 34, 9, 9, 49), (4, 31, 10, 10, 75), (-27, -30, 11, 11, 64), (-39, -26, 9, 10, 55),
               (-15, -30, 7, 9, 50))
LANDING_BLOCKS = ((-31, -24, 9, 8, 49), (22, -26, 9, 10, 53), (-33, 14, 8, 9, 47), (24, 15, 9, 9, 50), (-8, -33, 10, 7, 47))
TOWERS = tuple((site[0]+x, site[1]+z, site[0]+x+w-1, site[1]+z+d-1, top)
               for site, blocks in ((CITY, CITY_BLOCKS), (LANDING, LANDING_BLOCKS)) for x, z, w, d, top in blocks)
# Avenues of the old city.
AVENUES = (((CITY[0], CITY[1]-20), (CITY[0], CITY[1]+28)), ((CITY[0]-13, CITY[1]), (CITY[0]+42, CITY[1])),
           ((CITY[0], CITY[1]+28), (LANDING[0]+20, LANDING[1]-6)), ((LANDING[0]-30, LANDING[1]), (LANDING[0]+30, LANDING[1])),
           ((LANDING[0], LANDING[1]-24), (LANDING[0], LANDING[1]+30)), ((LANDING[0]+4, LANDING[1]+26), (REGULATORS[1][0]-20, REGULATORS[1][1]-8)))
# Dry rooms: site, box from it as (x0, y0, z0, x1, y1, z1), and the objective from which they are dry.
ROOMS = ((WRECK, (-5, SHALLOWS+1, 14, 1, SHALLOWS+4, 20), (0, 0)), (WRECK, (9, SHALLOWS+1, 14, 20, SHALLOWS+4, 20), (0, 0)),
         (CITY, (-29, RIVERBED+1, -7, -14, RIVERBED+7, 7), (3, 5)), (CITY, (-3, RIVERBED+1, -28, 3, RIVERBED+7, -21), (3, 9)),
         (RIFT, (-7, RIFT_BED+1, -17, 7, RIFT_BED+7, -7), (6, 8)), (REGULATORS[2], (-6, DEPTH+1, -16, 6, DEPTH+7, -7), (0, 0)))
BOXES = tuple((site[0]+a, b, site[1]+c, site[0]+d+1, e, site[1]+f+1) for site, (a, b, c, d, e, f), _ in ROOMS)
# Springs of air on the bed of the sea.
SPRINGS = tuple((site[0]+x, site[1]+z) for site, places in
                ((WRECK, ((-14, 9), (4, 9))), (CITY, ((-10, 5), (6, -9), (1, 18))), (LANDING, ((-5, 6), (17, 8), (-19, -8))),
                 (REGULATORS[0], ((8, 8),)), (REGULATORS[1], ((8, 8),)), (REGULATORS[2], ((8, 4),)), (RIFT, ((-9, 3), (9, -2))))
                for x, z in places)
SPRING_REACH = 3.4


def noise(x, z):
    a, b = math.floor(x), math.floor(z)
    u, v = x-a, z-b
    u, v = u*u*(3-2*u), v*v*(3-2*v)
    return ((lattice(a, b)*(1-u)+lattice(a+1, b)*u)*(1-v)+(lattice(a, b+1)*(1-u)+lattice(a+1, b+1)*u)*v)


def segment(x, z, a, b):
    """Distance to the segment from a to b."""
    dx, dz = b[0]-a[0], b[1]-a[1]
    share = max(0., min(1., ((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)))
    return math.hypot(x-a[0]-dx*share, z-a[1]-dz*share)


def avenue(x, z):
    return min(segment(x+.5, z+.5, a, b) for a, b in AVENUES)


@lru_cache(maxsize=None)
def elevation(x, z):
    """Height of the ground, without the buildings."""
    x0, z0, x1, z1 = BASIN
    if x0 <= x <= x1 and z0 <= z <= z1 and x < YARD[0]+44:
        return BASIN_BED
    height = 40+11*(.62*noise(x/47., z/47.)+.28*noise(x/17.+30, z/17.)+.10*noise(x/6., z/6.+9))
    height -= 15*smooth(.60, .80, noise(x/70.+5, z/70.+60))             # basins which stay under water
    edge = min(x, z, SIZE-1-x, SIZE-1-z)+14*(noise(x/20., z/20.+3)-.5)
    height += (22-height)*(1-smooth(4, 52, edge))
    # The rift: a long trench.
    along = segment(x, z, (RIFT[0]-34, RIFT[1]+34), (RIFT[0]+34, RIFT[1]-36))
    height += (RIFT_BED-height)*(1-smooth(17, 34, along+3*(noise(x/7., z/7.)-.5)))
    for a, b, radius, top in PEAKS:
        away = math.hypot(x-a, z-b)
        reach = radius*1.9
        if away < reach:
            share = 1-away/reach
            height = max(height, height+(top-height)*min(1., share*1.35)**1.15+3*(noise(x/4., z/4.)-.5)*share)
    road = avenue(x, z)
    if road < 9:
        height += (RIVERBED-height)*(1-smooth(3.4, 9, road))
    for (a, b), flat, level, slope in LEVELS:
        away = math.hypot(x-a, z-b)
        if away < flat+slope:
            height = level+(height-level)*smooth(flat, flat+slope, away)
    return round(height)


@lru_cache(maxsize=None)
def tower(x, z):
    """Height of the roof of the solid building over a column, or None."""
    for x0, z0, x1, z1, top in TOWERS:
        if x0 <= x <= x1 and z0 <= z <= z1:
            # A crumbled corner, and a narrower last part.
            worn = round(7*max(0., noise(x/3., z/3.+x0)-.62)/.38*(1-smooth(0, 5, min(x-x0, x1-x)+min(z-z0, z1-z))))
            step = 4 if top > 66 and min(x-x0, x1-x, z-z0, z1-z) < 2 else 0
            return top-worn-step
    return None


def open_ground(x, z, margin=0):
    """Whether wild plants may grow there."""
    if avenue(x, z) < 4 or tower(x, z) is not None or any(math.hypot(x-a, z-b) < flat-4+margin for (a, b), flat, *_ in LEVELS):
        return False
    return not (BASIN[0]-1 <= x <= BASIN[2] and BASIN[1]-1 <= z <= BASIN[3]+1)


# Plants by zone: deep sea, shallows, land. The last ones replace the first two once the sea is gone.
WILD = (("kelp", "tall kelp", "kelp", "reef rock"), ("coral fan", "coral bush", "kelp", "reef rock"), ("palm tree", "shrub", "shrub", "boulder"))
DRIED = {"kelp": "sapling", "tall kelp": "sapling", "coral fan": "shrub", "coral bush": "shrub"}


@lru_cache(maxsize=60000)
def plant(gx, gz):
    """Wild plant of a 6 x 6 cell: (x, z, kind), or None."""
    seed = (gx*73856093 ^ gz*19349663) & 0x7fffffff
    x, z = gx*6+1+seed % 4, gz*6+1+(seed//11) % 4
    if seed % 5 < 2 or not 6 < x < SIZE-6 or not 6 < z < SIZE-6 or not open_ground(x, z) or any(a <= x < d and c <= z < f for a, _, c, d, _, f in BOXES):
        return None
    top = elevation(x, z)
    if top in (GROUND-1, GROUND) or any(abs(elevation(x+a, z+b)-top) > 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return None
    kinds = WILD[2 if top > GROUND else 1 if top > 46 else 0]
    return x, z, kinds[(seed//7) % len(kinds)]


class Bare:
    """The relief without its buildings, for the distant view."""

    size = SIZE
    height = staticmethod(elevation)


class Relief(Terrain):
    def distant(self, ui, world):
        super().distant(ui, Bare)


class Drowned(VoxelWorld):
    size = SIZE

    def __init__(self):
        super().__init__()
        self.climate = self.grown = 0.       # share of the way down of the sea
        self.progress = 0, 0                 # mission and objective reached, which open the dry rooms
        self.grouped = {}
        for cells in structures():
            self.structure(cells)

    # Sea.
    @property
    def sea(self):
        return HIGH+(LOW-HIGH)*min(1., self.climate/.99)

    def room(self, x, y, z):
        """Number of the dry room around a point, or None."""
        for index, (a, b, c, d, e, f) in enumerate(BOXES):
            if a <= x < d and b-.6 <= y < e and c <= z < f and self.progress >= ROOMS[index][2]:
                return index
        return None

    def wet(self, x, y, z):
        return y < self.sea and self.room(x, y, z) is None

    def swims(self, x, y, z):
        """Whether someone whose feet are there swims."""
        return self.sea-y > FLOAT-.1 and self.room(x, y+.5, z) is None

    def free(self, x, y, z, tall=1.6):
        """Whether a body holds with its feet at a height which may lie between two blocks."""
        return not any(self.solid(a, level, b) for a, b in self.footprint(x, z)
                       for level in range(math.floor(y+.001), math.floor(y+tall)+1))

    def spring(self, x, y, z):
        """Whether a spring of air is in reach."""
        return any(math.hypot(x-a-.5, z-b-.5) < SPRING_REACH and y < elevation(a, b)+7 for a, b in SPRINGS)

    # Terrain.
    def height(self, x, z):
        return max(elevation(x, z), tower(x, z) or 0)

    def floor(self, x, z):
        return self.height(x, z)

    def ground(self, x, y, z, top):
        base = elevation(x, z)
        if y > base:
            return ROOFTOP if y == top else TOWER
        if y == base:
            if avenue(x, z) < 3 and base == RIVERBED:
                return PAVE
            if base > GROUND+9 or base < 24:
                return ROCK
            return MEADOW if base >= GROUND else SAND
        return ROCK if y < base-2 or base > GROUND+9 else SAND if base < GROUND else SOIL

    def trunk(self, x, y, z):
        found = plant(x//6, z//6)
        if found is None or found[0] != x or found[1] != z or found[2] != "palm tree":
            return False
        return 0 < y-elevation(x, z) <= 2

    def walk(self, x, y, z):
        """No step into the depths: swimming takes over there."""
        level = super().walk(x, y, z)
        return None if level is not None and self.swims(x, level, z) and not self.swims(x, y, z) else level

    def settle(self, position):
        x, y, z = position
        if self.swims(x, y, z):
            if self.free(x, y, z):
                return [x, y, z]
            return super().settle(position) if not self.free(x, math.floor(y)+1., z) else [x, math.floor(y)+1., z]
        x, level, z = super().settle(position)
        if self.swims(x, level, z):                  # it fell into the water
            level = max(level, min(y, self.sea-FLOAT))
        return [x, float(level), z]

    # Plants.
    def decorate(self, vertices, chunk):
        if not self.grass:
            return
        size = self.CHUNK
        x0, z0 = chunk[0]*size, chunk[1]*size
        for x in range(x0, x0+size):
            for z in range(z0, z0+size):
                y = elevation(x, z)
                land = y >= GROUND
                share = .34 if land else .16 if y > 28 else 0.
                chance = scatter(x, z)
                if chance >= 2*share*smooth(.3, .75, noise(x/5.+9, z/5.)) or avenue(x, z) < 3 or tower(x, z) is not None:
                    continue
                if any((x, level, z) in cells for level in (y, y+1) for cells in (self.base, self.changes)):
                    continue
                tall, turn = (.42 if land else .55)+.4*scatter(z, x), .6*scatter(x+7, z)
                for angle in (.45+turn, -1.05+turn):         # never close to the z axis: the blades are cut along x
                    c, d = .5+.52*math.cos(angle), .5+.52*math.sin(angle)
                    a, b = 1-c, 1-d
                    corners = tuple((*corner, 0, 1, 0, TUFTS, 0 if land else 1) for corner in
                                    ((x+a, y+1, z+b), (x+c, y+1, z+d), (x+c, y+1+tall, z+d), (x+a, y+1+tall, z+b)))
                    for corner in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0):
                        vertices.extend(corners[corner])

    def copies(self, chunk):
        """Plants of a chunk: kind -> 8 numbers each, from the corner of the chunk."""
        dry = self.climate > .97
        if (chunk, dry) not in self.grouped:
            size, found = self.CHUNK, {}
            x0, z0 = chunk[0]*size, chunk[1]*size
            for gx in range(x0//6, (x0+size)//6+1):
                for gz in range(z0//6, (z0+size)//6+1):
                    entry = plant(gx, gz)
                    if entry and x0 <= entry[0] < x0+size and z0 <= entry[1] < z0+size:
                        x, z, kind = entry
                        y, turn = elevation(x, z)+1, math.pi*noise(z*1.7, x*1.3)
                        if dry and y > LOW:
                            kind = DRIED.get(kind, kind)
                        found.setdefault(kind, array("f")).extend((
                            x+.5-x0, y-GROUND, z+.5-z0, .85+.6*noise(x*1.1, z*1.9), 0., math.sin(turn), 0., math.cos(turn)))
            self.grouped[chunk, dry] = found
        return self.grouped[chunk, dry]


# Structures.
class Works(Blueprint):
    """Blocks placed from a site whose ground is not at the usual height."""

    def __init__(self, site, bed=GROUND):
        super().__init__(site)
        self.lift = bed-GROUND

    def put(self, x, y, z, material):
        super().put(x, y+self.lift, z, material)

    def clear(self, x0, x1, y0, y1, z0, z1):
        super().clear(x0, x1, y0+self.lift, y1+self.lift, z0, z1)

    def shell(self, x0, x1, z0, z1, height, wall, roof, floor=PAD):
        """Hollow building."""
        for x in range(x0, x1+1):
            for z in range(z0, z1+1):
                self.put(x, 0, z, floor)
                if x in (x0, x1) or z in (z0, z1):
                    for y in range(1, height+1):
                        self.put(x, y, z, wall)
                self.put(x, height+1, z, roof)


def isle():
    b = Works(ISLE)
    for x, z, high in ((-9, -4, 2), (-8, -3, 1), (8, -7, 2), (10, -2, 1)):
        b.fill(x, x+1, 1, high, z, z, ROCK)
    return b.cells


# Small stone lighthouse at the western end of the great island.
OLD_LIGHT = CAMP[0]-16, CAMP[1]-3


def old_light():
    b = Works(OLD_LIGHT)
    b.fill(-1, 1, 1, 5, -1, 1, HULL)
    b.clear(0, 0, 1, 2, 0, 1)
    b.fill(-1, 1, 6, 6, -1, 1, DARK)
    b.put(0, 7, 0, LAMP)
    b.put(0, 8, 0, DARK)
    return b.cells


# Rocks to clear from the site of the workshop.
PORT_ROCKS = tuple((x, 1, z) for x, z in ((-13, 4), (-10, 9), (-6, 5), (-8, 12)))


def port():
    b = Works(PORT)
    for x, y, z in PORT_ROCKS:
        b.put(x, y, z, ROCK)
    # Old slipway, and the frame of a warehouse.
    b.fill(17, 24, 0, 0, -4, -1, PAD)
    for x in (-18, -10):
        for z in (-15, -8):
            b.fill(x, x, 1, 4, z, z, FRAME)
    b.fill(-18, -10, 5, 5, -15, -8, DECK)
    for x, z in ((-6, -15), (-5, -15), (-6, -14), (12, -13)):
        b.put(x, 1, z, DECK)
    b.put(-6, 2, -15, DECK)
    return b.cells


HATCH = tuple((x, 6, z) for x in (3, 4, 5) for z in (-1, 0, 1))
LOCK_DOOR = tuple((14, y, 17) for y in (1, 2))


def wreck():
    b = Works(WRECK, SHALLOWS)
    # Hull of a cargo ship, along x: two holds under the deck.
    for x in range(-15, 17):
        wide = 5 if x < 9 else 5-(x-9)*.7
        for z in range(-6, 7):
            if abs(z) > wide+.5:
                continue
            side = abs(z) > wide-.5 or x in (-15, 16)
            b.put(x, 0, z, RUST)
            for y in range(1, 6):
                if side or x == 0:
                    b.put(x, y, z, RUST if (x*3+y*5+z) % 7 else DARK)
            b.put(x, 6, z, DECK)
    b.clear(0, 0, 1, 2, -1, 0)
    b.fill(-13, -9, 7, 9, -3, 3, HULL)
    b.clear(-12, -10, 7, 9, -2, 2)
    b.fill(-13, -9, 10, 10, -3, 3, RUST)
    b.clear(-9, -9, 7, 8, 0, 0)
    for z in (-2, 2):
        b.put(-9, 8, z, GLASS)
    b.fill(8, 8, 7, 14, 0, 0, FRAME)
    for x, y, z in HATCH:
        b.put(x, y, z, YELLOW)
    # Rock with its cave, south of the ship.
    for x in range(-13, 23):
        for z in range(12, 23):
            for y in range(1, 9):
                if ((x-4.5)/18.)**2+((z-17)/6.)**2+(y/8.4)**2 < 1.1:
                    b.put(x, y, z, ROCK if (x*7+z*3+y*5) % 9 else CORAL)
    b.clear(-14, 20, 1, 3, 16, 18)
    b.clear(-5, 1, 1, 3, 14, 20)
    b.clear(9, 12, 1, 3, 14, 20)
    b.clear(15, 20, 1, 3, 15, 19)
    for z in range(13, 22):
        for y in range(1, 5):
            for x in (13, 14):
                b.put(x, y, z, HULL)
    b.clear(13, 13, 1, 2, 17, 17)
    for x, y, z in LOCK_DOOR:
        b.put(x, y, z, YELLOW)
    for x in range(-7, 22):
        for z in (15, 19):
            if (WRECK[0]+x, SHALLOWS+1, WRECK[1]+z) not in b.cells:
                b.put(x, 0, z, PAD)
    return b.cells


STATION_DOOR = tuple((-13, y, z) for y in (1, 2, 3) for z in (-1, 0, 1))
TOWER_DOOR = tuple((x, y, -20) for y in (1, 2, 3) for x in (-1, 0, 1))
BREACHES = ((-22, 3, -8), (-30, 3, 3), (-20, 3, 8))


def city():
    b = Works(CITY, RIVERBED)
    for x in range(-11, 12):
        for z in range(-11, 12):
            away = math.hypot(x, z)
            if away < 11.4:
                b.put(x, 0, z, RELIC if round(away) in (5, 10) else PAVE)
    b.fill(-1, 1, 1, 1, -1, 1, HULL)
    b.fill(0, 0, 2, 5, 0, 0, HULL)
    b.put(0, 6, 0, BRONZE)
    # Station: a long hall under a vault, whose windows let the sea be seen.
    b.shell(-30, -13, -8, 8, 6, HULL, RELIC)
    for x in range(-28, -14):
        b.fill(x, x, 8, 8, -6, 6, WEED if x % 3 else RELIC)
    for x in (-27, -26, -23, -20, -17, -16):
        for z in (-8, 8):
            b.fill(x, x, 3, 5, z, z, GLASS)
    for z in (-5, -4, 4, 5):
        b.fill(-13, -13, 3, 5, z, z, GLASS)
    b.fill(-29, -14, 0, 0, -1, 1, BLUE)
    for x, y, z in STATION_DOOR:
        b.put(x, y, z, BRONZE)
    for x, y, z in BREACHES:
        b.cells.pop((CITY[0]+x, RIVERBED+y, CITY[1]+z), None)
    # Clock tower.
    b.shell(-4, 4, -29, -20, 6, HULL, RELIC)
    for y in range(8, 36):
        for x in range(-4, 5):
            for z in range(-29, -19):
                if x in (-4, 4) or z in (-29, -20):
                    b.put(x, y, z, BRONZE if y in (14, 22, 30) else GLASS if (x+z) % 4 == 0 and y % 8 > 2 else HULL)
    b.fill(-5, 5, 36, 36, -30, -19, RELIC)
    b.fill(-3, 3, 37, 38, -28, -21, WEED)
    b.fill(-1, 1, 39, 41, -26, -23, HULL)
    b.put(0, 42, -25, LAMP)
    for x, y, z in TOWER_DOOR:
        b.put(x, y, z, BRONZE)
    for x, z in ((6, 6), (-6, 6), (6, -6), (-6, -6), (5, 26), (5, -16), (40, 5), (-5, -16)):
        b.fill(x, x, 1, 4, z, z, FRAME)
        b.put(x, 5, z, LAMP)
    return b.cells


BIG_LIGHT = LIGHT[0]-1, LIGHT[1]-13


def lighthouse():
    b = Works(BIG_LIGHT)
    for y in range(-3, 23):
        reach = 3.6 if y < 8 else 2.8
        for x in range(-4, 5):
            for z in range(-4, 5):
                if math.hypot(x, z) <= reach:
                    b.put(x, y, z, HULL if y//4 % 2 else RUST)
    b.fill(-3, 3, 23, 23, -3, 3, FRAME)
    for x in (-2, 2):
        for z in (-2, 2):
            b.fill(x, x, 24, 27, z, z, FRAME)
    b.fill(-3, 3, 28, 28, -3, 3, RUST)
    b.fill(-1, 1, 29, 29, -1, 1, RUST)
    return b.cells


def yard():
    b = Works(YARD)
    for x in range(7, 24):
        for z in (0, 14):
            b.put(x, 0, z, PAD)
    b.fill(4, 6, 0, 0, 0, 14, PAD)
    # Crane over the dock.
    for z in (0, 14):
        b.fill(9, 9, 1, 9, z, z, YELLOW)
    b.fill(9, 9, 10, 10, 0, 14, YELLOW)
    b.fill(9, 9, 8, 9, 7, 7, FRAME)
    for x in (-18, -9):
        for z in (-3, 6):
            b.fill(x, x, 1, 4, z, z, FRAME)
    b.fill(-19, -8, 5, 5, -4, 7, RUST)
    return b.cells


SEAMS = ((-20, -10), (-15, -15), (-9, -18), (-3, -20), (3, -20), (9, -18), (15, -14), (19, -9))
LAB_DOOR = tuple((x, y, -6) for y in (1, 2, 3) for x in (-1, 0, 1))
VENTS = ((-16, 10), (15, 12), (3, 19))


def abyss():
    b = Works(RIFT, RIFT_BED)
    b.shell(-8, 8, -18, -6, 6, HULL, RELIC)
    for x in (-6, -5, -4, 4, 5, 6):
        b.fill(x, x, 2, 4, -6, -6, GLASS)
        b.fill(x, x, 2, 4, -18, -18, GLASS)
    b.fill(-5, 5, 8, 9, -15, -9, HULL)
    b.fill(-3, 3, 10, 10, -13, -11, BRONZE)
    for x, y, z in LAB_DOOR:
        b.put(x, y, z, YELLOW)
    for x, z in VENTS:
        for a in range(-2, 3):
            for c in range(-2, 3):
                high = 5-2*max(abs(a), abs(c))+(a*7+c*3) % 2
                if high > 0:
                    b.fill(x+a, x+a, 1, high, z+c, z+c, DARK)
        b.put(x, 6, z, ORE)
    return b.cells


# Floating platforms of the survivors: hub, then three quays, as (x0, z0, x1, z1) from the site.
PLATFORMS = ((-10, -10, 10, 10), (-32, -7, -18, 7), (18, -7, 32, 7), (-7, 18, 7, 32))
MOORINGS = tuple((x, z) for x0, z0, x1, z1 in PLATFORMS[1:] for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)))


def colony():
    b = Works(COLONY)
    for x0, z0, x1, z1 in PLATFORMS:
        b.fill(x0, x1, 0, 0, z0, z1, DECK)
        for x in range(x0, x1+1):
            for z in range(z0, z1+1):
                if x in (x0, x1) or z in (z0, z1):
                    b.put(x, -1, z, FRAME if (x+z) % 4 else YELLOW)
    # Homes on the quays, whose roofs are old sails.
    for x, z in ((-31, -6), (28, 3), (-6, 28), (3, 28)):
        b.fill(x, x+3, 1, 3, z, z+3, DECK)
        b.clear(x+1, x+2, 1, 3, z+1, z+2)
        b.clear(x+1, x+1, 1, 2, z, z)
        b.fill(x, x+3, 4, 4, z, z+3, CANVAS)
    return b.cells


POST_DOOR = tuple((x, y, -6) for y in (1, 2) for x in (-1, 0, 1))


def regulator(index):
    b = Works(REGULATORS[index], DEPTH)
    for x in range(-9, 10):
        for z in range(-5, 10):
            if math.hypot(x, z-2) < 8.6:
                b.put(x, 0, z, PAD if (x+z) % 5 else RELIC)
    for x in (-5, 5):
        b.fill(x, x, 1, 9, 1, 3, HULL)
    b.fill(-5, 5, 10, 11, 1, 3, HULL)
    b.fill(-1, 1, 12, 14, 1, 3, BRONZE)
    b.put(0, 15, 2, LAMP)
    if index == 2:
        b.shell(-7, 7, -17, -6, 6, HULL, RELIC)
        for x in (-5, -4, 4, 5):
            b.fill(x, x, 2, 4, -6, -6, GLASS)
        for x, y, z in POST_DOOR:
            b.cells.pop((REGULATORS[2][0]+x, DEPTH+y, REGULATORS[2][1]+z), None)
    else:
        b.fill(-10, -8, 1, 3, -3, -1, PIPE)
        b.fill(8, 10, 1, 3, -3, -1, PIPE)
    return b.cells


# Sliding quays of the landing: a pair of masts each, from the site.
QUAYS = ((-22, 6), (4, -20), (21, 6))
# Holes of the two roads, as blocks from the site.
HOLES = tuple(tuple((x+a, 0, z+c) for a in range(-1, 2) for c in range(-2, 3)) for x, z in ((-11, 0), (-17, 0), (12, 0), (18, 0)))


def landing():
    b = Works(LANDING, RIVERBED)
    for x, z in QUAYS:
        for a in (-3, 3):
            b.fill(x+a, x+a, 1, 21, z, z, RUST)
            b.put(x+a, 22, z, LAMP)
    for hole in HOLES:
        for x, y, z in hole:
            b.put(x, y, z, DARK)
    for x, z in ((-5, 4), (5, 4), (-26, 5), (26, -5), (-5, 22), (5, -12)):
        b.fill(x, x, 1, 4, z, z, FRAME)
        b.put(x, 5, z, LAMP)
    b.fill(-3, 3, 0, 0, -3, 3, RELIC)
    return b.cells


def structures():
    return (isle(), old_light(), port(), wreck(), city(), lighthouse(), yard(), abyss(), colony(), *map(regulator, range(3)), landing())


SITES_OF_BLOCKS = (CITY, CITY_BLOCKS), (LANDING, LANDING_BLOCKS)
