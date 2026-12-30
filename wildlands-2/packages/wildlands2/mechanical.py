"""The mechanical world: relief, roads, works and structures of the fifth campaign."""

from array import array
from functools import lru_cache
import math

from . import railway
from .orma import Blueprint, noise, smooth
from .railway import rail_distance
from .realms import column, paved, scatter, shell
from .voxels import CROWN, FLUID, GLASS, GROUND, HULL, ORE, PAD, ROAD, TUFTS, VoxelWorld

(PLATE, RUST, STEEL, GRATE, BRICK, TIMBER, BRASS, TEAL, WINDOW, COAL, SEAM, KEEL, BALLAST, SHUTTER, MOSS, VEIN) = range(140, 156)
SIZE = 704
FLOOR = GROUND+1
SITES = WORKSHOP, CANAL, STEAM, POWER, SCHOOL, FACTORY, JUNCTION, ROBOTS, JOINT, HEART = (
    (130,140), (196,238), (322,168), (460,160), (556,278), (520,394), (424,510), (246,536), (150,416), (352,352))
FLAT = 26
ROADS = tuple(zip(SITES[:9], SITES[1:9]))+((JOINT, CANAL), (CANAL, HEART), (STEAM, HEART), (SCHOOL, HEART), (JUNCTION, HEART),
                                          (JOINT, HEART))
ROAD_HALF = 4.
MIDDLE, HALF = (352, 346), 305
# Smooth hills of the cable car, climbed from any side.
RIDGES = RIDGE, FAR_RIDGE = (470,556), (330,598)
HILL, SLOPE = 14, 28
MOUNTAIN, PEAK = (92,402), 44
ABYSS = 8
RAVINE = (-14, 10, 8, 13)    # at the junction: x and z
DEPTH = 6
# Chamber of the heart: level of its ground, radius, and its shaft.
CELLAR, HOLLOW = 30, 23
SHAFT = (HEART[0], HEART[1]-19)
TOWER = (JUNCTION[0]-18, JUNCTION[1]-3)      # freight lift: middle of the tower
LANDING = 9                  # height of its upper landing


@lru_cache(maxsize=200000)
def inside(x, z):
    """Distance to the edge of the land, negative in the chasm."""
    dx, dz = abs(x-MIDDLE[0])/HALF, abs(z-MIDDLE[1])/HALF
    return HALF*(1-(dx**3.2+dz**3.2)**.3125)+12*(noise(x/14., z/14.)-.5)


@lru_cache(maxsize=200000)
def road_distance(x, z):
    best = 1e9
    for (ax, az), (bx, bz) in ROADS:
        dx, dz = bx-ax, bz-az
        t = max(0., min(1., ((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz)))
        best = min(best, (x-ax-t*dx)**2+(z-az-t*dz)**2)
    return math.sqrt(best)


@lru_cache(maxsize=200000)
def openness(x, z):
    """Distance to the closest even ground: sites, roads and rails."""
    d = min(road_distance(x, z)-ROAD_HALF, rail_distance(x, z)-3.2)
    for a, b in SITES:
        d = min(d, math.hypot(x-a, z-b)-FLAT)
    return max(0., d)


def spine(x, z):
    """Height of the vertebrae which cross the land from north to south."""
    away = abs(x-MIDDLE[0]-26*math.sin(z*.012))
    if away > 24 or not 58 < z < 640:
        return 0.
    bone = (z % 40)/40
    return 25*(1-(away/24)**2)*(.25+.75*smooth(0, .16, bone)*(1-smooth(.72, .9, bone)))


@lru_cache(maxsize=200000)
def elevation(x, z):
    edge = inside(x, z)
    if edge < 0:
        return max(ABYSS, round(GROUND-9+edge*7-5*noise(x/4., z/4.)))
    for a, b in RIDGES:
        away = math.hypot(x-a, z-b)
        if away < 8+SLOPE and openness(x, z) > 0:
            return GROUND+round(HILL*max(0., min(1., (8+SLOPE-away)/SLOPE)))
    d = openness(x, z)
    if d <= 0:
        a, b = x-JUNCTION[0], z-JUNCTION[1]
        return GROUND-DEPTH if RAVINE[0] <= a <= RAVINE[1] and RAVINE[2] <= b <= RAVINE[3] else GROUND
    shape = .68*noise(x/44., z/44.)+.32*noise(x/15.+40, z/15.)
    steps = 26*smooth(.38, .82, shape)//4*4                 # terraces of old plates
    peak = max(0., 1-math.hypot(x-MOUNTAIN[0], z-MOUNTAIN[1])/40)
    rise = max(steps, spine(x, z)+3*shape, PEAK*peak+6*shape*bool(peak))
    return GROUND+round(rise*smooth(0, 13, d)*smooth(-2, 12, edge)+min(1., d/9)*1.6*noise(x/6., z/6.))


def ceiling(away):
    """Height of the vault of the chamber over its ground."""
    return 5+round(12*math.sqrt(max(0., 1-(away/HOLLOW)**2)))


def hollow(x, y, z):
    """Whether a cell is dug under the ground."""
    if y <= CELLAR or y >= GROUND:
        return False
    if abs(x-SHAFT[0]) <= 1 and abs(z-SHAFT[1]) <= 1:
        return True
    away = math.hypot(x-HEART[0], z-HEART[1])
    return away < HOLLOW and y <= CELLAR+ceiling(away)


KINDS = ("pine", "pine", "shrub", "pine", "cog", "shrub", "valve", "stack")
WOODEN = {"pine"}


@lru_cache(maxsize=60000)
def plant(gx, gz):
    """What stands in a 7 x 7 cell: (x, z, kind), or None."""
    seed = int(scatter(gx, gz)*0x7fffffff)
    if seed % 5 < 2:
        return None
    x, z = gx*7+1+seed % 5, gz*7+1+(seed//11) % 5
    if not (4 < x < SIZE-4 and 4 < z < SIZE-4) or openness(x, z) < 1.8 or inside(x, z) < 7:
        return None
    if any(math.hypot(x-a, z-b) < 12 for a, b in RIDGES):
        return None
    top = elevation(x, z)
    if top > 96 or any(abs(elevation(x+a, z+b)-top) > 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return None
    return x, z, KINDS[(seed//7) % len(KINDS)]


# Great wheels half sunk in the land: place, height of the axle, radius, angle, turns per second, mission which starts them.
WHEELS = ((92,166,3,11,.10,.012,0), (166,106,5,9,.33,-.016,0), (236,286,2,10,.08,.014,1), (160,268,4,8,.30,-.02,1),
          (286,132,6,12,.02,.011,2), (372,140,3,9,.20,-.018,2), (508,126,5,12,.12,.012,3), (424,118,3,9,.92,-.017,3),
          (600,254,6,12,.25,.011,4), (592,320,3,9,.18,-.018,4), (566,424,5,12,.12,.012,5), (556,352,2,8,.40,-.02,5),
          (386,556,4,10,.03,.013,6), (296,562,3,9,.10,.015,7), (204,574,6,12,.90,-.012,7), (116,452,7,13,.20,.009,8),
          (306,322,4,11,.12,.013,9), (398,384,4,11,.10,-.013,9))


class Mechanical(VoxelWorld):
    size = SIZE

    def __init__(self):
        super().__init__()
        self.climate = self.grown = 0.
        self.running = 0         # missions completed: the great wheels which turn
        self.grouped = {}
        for cells in structures():
            self.structure(cells)

    def height(self, x, z):
        return elevation(x, z)

    def floor(self, x, z):
        return max(GROUND-3, elevation(x, z))

    def ground(self, x, y, z, top):
        if CELLAR < y < GROUND and hollow(x, y, z):
            return None
        if inside(x, z) < -1:
            return KEEL
        if y == top and top == GROUND:
            if rail_distance(x, z) < 2.4:
                return BALLAST
            if road_distance(x, z) < 2.4:
                return ROAD
        if y < top:
            return RUST if (x*3+z*5+y) % 17 else STEEL
        patch = noise(x/10.+3, z/10.)
        if top > GROUND+20 or patch > .66:
            return PLATE
        return MOSS if patch < .56 else RUST

    def trunk(self, x, y, z):
        found = plant(x//7, z//7)
        if found is None or found[0] != x or found[1] != z or found[2] == "shrub":
            return False
        return 0 < y-elevation(x, z) <= 2

    def decorate(self, vertices, chunk):
        if self.grass:
            self.tufts(vertices, chunk)

    def tufts(self, vertices, chunk):
        """Grass between the plates."""
        size = self.CHUNK
        x0, z0 = chunk[0]*size, chunk[1]*size
        for x in range(x0, x0+size):
            for z in range(z0, z0+size):
                if scatter(x, z) > .34 or noise(x/10.+3, z/10.) > .56 or inside(x, z) < 2:
                    continue
                y = elevation(x, z)
                if y > GROUND+20 or (x, y+1, z) in self.base or (x, y, z) in self.base or (x, y, z) in self.changes:
                    continue
                if y == GROUND and min(road_distance(x, z), rail_distance(x, z)+.4) < 3:
                    continue
                tall, turn = .32+.4*scatter(z, x), .6*scatter(x+7, z)
                for angle in (.45+turn, -1.05+turn):
                    c, d = .5+.52*math.cos(angle), .5+.52*math.sin(angle)
                    a, b = 1-c, 1-d
                    corners = tuple((*corner, 0, 1, 0, TUFTS, 0) for corner in
                                    ((x+a, y+1, z+b), (x+c, y+1, z+d), (x+c, y+1+tall, z+d), (x+a, y+1+tall, z+b)))
                    for corner in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0):
                        vertices.extend(corners[corner])

    def copies(self, chunk):
        """Plants and old parts of a chunk: kind -> 8 numbers each, from the corner of the chunk."""
        if chunk not in self.grouped:
            size, found = self.CHUNK, {}
            x0, z0 = chunk[0]*size, chunk[1]*size
            for gx in range(x0//7, (x0+size)//7+1):
                for gz in range(z0//7, (z0+size)//7+1):
                    tree = plant(gx, gz)
                    if tree and x0 <= tree[0] < x0+size and z0 <= tree[1] < z0+size:
                        x, z, kind = tree
                        turn = math.pi*scatter(z, x)
                        found.setdefault(kind, array("f")).extend((
                            x+.5-x0, elevation(x, z)+1-GROUND, z+.5-z0, .8+.6*scatter(x+3, z), 0., math.sin(turn), 0., math.cos(turn)))
            self.grouped[chunk] = found
        return self.grouped[chunk]


TILE = 88


class Works:
    """Plants, rails and great wheels around the player."""

    def __init__(self):
        self.tiles = {}

    def release(self, ui):
        for handle in self.tiles.values():
            if handle is not None:
                ui.mesh_release(handle)
        self.tiles.clear()

    @staticmethod
    def crowns(ui, tile):
        """Simple trees of a part of the land, hidden close to the player by the shader."""
        vertices = array("f")
        for gx in range(tile[0]*TILE//7, (tile[0]+1)*TILE//7+1):
            for gz in range(tile[1]*TILE//7, (tile[1]+1)*TILE//7+1):
                tree = plant(gx, gz)
                if not tree or (tree[0]//TILE, tree[1]//TILE) != tile or tree[2] not in WOODEN:
                    continue
                x, z = tree[0]+.5, tree[1]+.5
                y = elevation(*tree[:2])+2.2
                tip, ring = (x, y+4.6, z), ((x-1.6, y, z-1.6), (x+1.6, y, z-1.6), (x+1.6, y, z+1.6), (x-1.6, y, z+1.6))
                for side, normal in enumerate(((0, .5, -.86), (.86, .5, 0), (0, .5, .86), (-.86, .5, 0))):
                    for corner in (ring[side], tip, ring[(side+1) % 4]):
                        vertices.extend((*corner, *normal, CROWN, 0))
        return ui.mesh_upload(vertices) if vertices else None

    def draws(self, ui, world, models, position, params):
        result, (x, y, z) = [], position
        if y < GROUND-4:                     # nothing of the surface is seen from the chamber
            return result
        missing = 1
        for a in range(max(0, int(x-240)//TILE), min(SIZE//TILE, int(x+240)//TILE+1)):
            for b in range(max(0, int(z-240)//TILE), min(SIZE//TILE, int(z+240)//TILE+1)):
                if (a, b) not in self.tiles:
                    if not missing:
                        continue
                    missing -= 1
                    self.tiles[a, b] = self.crowns(ui, (a, b))
                if self.tiles[a, b] is not None:
                    result.append({"mesh": self.tiles[a, b], "params": params})
        cx, cz = world.chunk(math.floor(x), math.floor(z))
        for a in range(cx-world.NEAR, cx+world.NEAR+1):
            for b in range(cz-world.NEAR, cz+world.NEAR+1):
                for kind, copies in world.copies((a, b)).items():
                    result.append({"mesh": models.mesh(ui, kind), "at": (a*world.CHUNK, GROUND, b*world.CHUNK),
                                   "transforms": copies, "still": True, "params": params})
        for (a, b), copies in railway.groups():
            if math.hypot(a-x, b-z) < 190:
                result.append({"mesh": models.mesh(ui, "rails"), "at": (a, FLOOR, b), "transforms": copies, "still": True, "params": params})
        for a, b, lift, radius, yaw, speed, mission in WHEELS:
            if math.hypot(a-x, b-z) < 330:
                turn = ui.time()*speed % 1. if world.running > mission else .07
                result.append({"mesh": models.mesh(ui, "great wheel"), "at": (a+.5, elevation(a, b)+lift, b+.5), "scale": radius,
                               "turn": (yaw, 0, turn), "params": params})
        return result


def hall(b, x0, x1, z0, z1, height, wall=BRICK, roof=TIMBER, windows=True):
    """Brick building with a timber frame, lit windows and a paved floor."""
    shell(b, x0, x1, z0, z1, height, wall, roof)
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            if x in (x0, x1) or z in (z0, z1):
                along = x-x0 if z in (z0, z1) else z-z0
                corner = x in (x0, x1) and z in (z0, z1)
                if corner or along % 5 == 0:
                    b.fill(x, x, 1, height, z, z, TIMBER)
                elif windows and height > 3 and along % 5 in (2, 3):
                    b.fill(x, x, 3, height-1, z, z, WINDOW)


def chimney(b, x, z, height):
    b.fill(x, x+1, 1, height, z, z+1, BRICK)
    b.fill(x, x+1, height, height, z, z+1, BRASS)


def panel(b, x0, x1, z, height=5):
    """Upright board which carries the axles of a gear train, seen from the south."""
    b.fill(x0, x1, 1, height, z, z, TIMBER)
    b.fill(x0, x1, height+1, height+1, z, z, BRASS)
    for x in (x0, x1):
        b.fill(x, x, 1, height, z, z, STEEL)


def lamp_post(b, x, z):
    b.fill(x, x, 1, 3, z, z, STEEL)
    b.put(x, 4, z, WINDOW)


def heap(b, x0, x1, z0, z1, material, other, high=3):
    """Mound of rock with a lode."""
    mx, mz = (x0+x1)/2, (z0+z1)/2
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            away = max(abs(x-mx)/((x1-x0)/2+.6), abs(z-mz)/((z1-z0)/2+.6))
            for y in range(1, 1+max(1, round(high*(1.25-away)))):
                b.put(x, y, z, material if (x*7+z*3+y*5) % 5 < 3 else other)


# Blocks which open at the end of a mission, from their site.
WORKSHOP_DOOR = tuple((x, y, -11) for x in range(1, 6) for y in range(1, 5))
SHUTTER_DOOR = tuple((x, y, -10) for x in range(-1, 4) for y in range(1, 5))
SCHOOL_DOOR = tuple((x, y, -11) for x in range(6, 9) for y in range(1, 4))


def workshop():
    b = Blueprint(WORKSHOP)
    hall(b, -18, -12, -4, 2, 3)
    b.clear(-12, -12, 1, 2, -1, -1)
    hall(b, -3, 15, -22, -11, 6)
    b.clear(1, 5, 1, 4, -11, -11)
    for x, y, z in WORKSHOP_DOOR:
        b.put(x, y, z, SHUTTER)
    chimney(b, 12, -20, 11)
    panel(b, -21, -9, -15)
    for x, z, high in ((-21, 10, 2), (-7, 20, 1), (20, -8, 2)):
        b.fill(x, x+1, 1, high, z, z+1, STEEL)
    lamp_post(b, -8, -7)
    return b.cells


SPRING, SLUICE = (-7, -19), (-7, 6)      # ends of the canal: x and z, two blocks wide


def canal():
    b = Blueprint(CANAL)
    # Basin of the source, then the pool under the mill.
    for x in range(-10, -2):
        for z in range(-23, -18):
            b.put(x, 0, z, FLUID)
            b.put(x, -1, z, PAD)
            if x in (-10, -3) or z == -23:
                b.put(x, 0, z, BRICK)
                b.put(x, 1, z, BRICK)
    for z in range(6, 20):
        for x in (-7, -6):
            b.put(x, 0, z, FLUID)
            b.put(x, -1, z, PAD)
    hall(b, -17, -10, 3, 12, 5)
    b.clear(-14, -13, 1, 2, 3, 3)
    b.fill(-9, -9, 1, 3, 9, 9, TIMBER)          # bearings of the wheel
    b.fill(-4, -4, 1, 3, 9, 9, TIMBER)
    chimney(b, -16, 10, 9)
    panel(b, 0, 13, -14)
    # Sawmill, open to the west.
    b.fill(14, 14, 1, 4, -8, -1, TIMBER)
    for z in (-8, -1):
        b.fill(8, 14, 5, 5, z, z, TIMBER)
        b.fill(8, 8, 1, 4, z, z, TIMBER)
    b.fill(8, 14, 5, 5, -8, -1, TIMBER)
    lamp_post(b, -12, -3)
    return b.cells


def steam():
    b = Blueprint(STEAM)
    hall(b, -21, -8, -19, -9, 6)
    b.clear(-17, -12, 1, 4, -9, -9)
    chimney(b, -20, -18, 13)
    heap(b, 12, 20, -15, -7, COAL, RUST)
    b.fill(-3, 3, 0, 0, -9, -3, GRATE)
    # Platform beside the rails.
    b.fill(-8, 8, 0, 0, 13, 15, PAD)
    for x in (-8, 8):
        lamp_post(b, x, 12)
    return b.cells


HOMES = ((-21, -14), (-21, -4), (-19, 6), (-10, -21), (15, 8))


def power():
    b = Blueprint(POWER)
    hall(b, -5, 9, -21, -10, 6)
    for x, y, z in SHUTTER_DOOR:
        b.put(x, y, z, SHUTTER)
    chimney(b, 6, -20, 14)
    chimney(b, -4, -20, 11)
    heap(b, 15, 21, -9, -3, ORE, RUST)
    for x, z in HOMES:
        hall(b, x, x+5, z, z+5, 3, HULL if (x+z) % 2 else BRICK, TIMBER)
        b.fill(x+1, x+4, 5, 5, z+1, z+4, TIMBER)
        if z < -15:
            b.clear(x+2, x+2, 1, 2, z+5, z+5)
        else:
            b.clear(*((x+5, x+5) if x < 0 else (x, x)), 1, 2, z+2, z+2)
    panel(b, -12, 4, 14)
    return b.cells


def school():
    b = Blueprint(SCHOOL)
    hall(b, -2, 16, -21, -11, 5, HULL)
    b.clear(6, 8, 1, 3, -11, -11)
    for x, y, z in SCHOOL_DOOR:
        b.put(x, y, z, SHUTTER)
    b.fill(2, 12, 7, 7, -19, -13, TIMBER)
    b.fill(5, 9, 8, 10, -18, -14, HULL)
    b.fill(5, 9, 11, 11, -18, -14, TEAL)
    b.put(7, 9, -13, WINDOW)
    for x, z in ((-8, -9), (19, -8), (19, 8), (-6, 19)):
        lamp_post(b, x, z)
    return b.cells


def factory():
    b = Blueprint(FACTORY)
    # Great hall: a roof on pillars, open on every side.
    for x in range(-9, 16, 8):
        for z in (-22, -11):
            b.fill(x, x, 1, 7, z, z, STEEL)
    b.fill(-10, 16, 8, 8, -23, -10, TIMBER)
    b.fill(-6, 12, 9, 9, -20, -13, GLASS)
    hall(b, 12, 20, 10, 18, 5)
    b.clear(12, 12, 1, 3, 13, 15)
    for x, z, high in ((17, -8, 13), (17, -4, 10)):
        chimney(b, x, z, high)
    heap(b, 3, 9, 16, 21, ORE, RUST)
    return b.cells


def junction():
    b = Blueprint(JUNCTION)
    x0, x1, z0, z1 = RAVINE
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            b.put(x, -DEPTH+1, z, FLUID)
    for x in (-2, 2):
        for z in (z0, z1):
            b.fill(x, x, -DEPTH+1, 0, z, z, BRICK)
    # Tower of the freight lift, with its landing.
    x, z = TOWER[0]-JUNCTION[0], TOWER[1]-JUNCTION[1]
    for a in (-2, 2):
        for c in (-2, 2):
            b.fill(x+a, x+a, 1, LANDING+4, z+c, z+c, STEEL)
    b.fill(x-2, x+2, LANDING+5, LANDING+5, z-2, z+2, TIMBER)
    b.fill(x-4, x+4, LANDING, LANDING, z+3, z+6, GRATE)
    b.fill(x-1, x+1, LANDING, LANDING, z+2, z+2, GRATE)
    for a in (-4, 4):
        b.fill(x+a, x+a, 1, LANDING-1, z+6, z+6, STEEL)
    # Station houses.
    hall(b, 13, 20, -12, -6, 4)
    b.clear(13, 13, 1, 2, -9, -9)
    b.fill(-4, 8, 0, 0, -15, -13, PAD)
    lamp_post(b, 10, -13)
    return b.cells


def ridges():
    """Stations of the cable car."""
    result = {}
    for x, z in RIDGES:
        b = Blueprint((x, z))
        way = 1 if (x, z) == RIDGE else -1
        b.fill(-3, 3, HILL, HILL, -3, 3, GRATE)
        for a in (-2, 2):
            b.fill(a, a, HILL+1, HILL+6, 3, 3, STEEL)
        b.fill(-3, 3, HILL+7, HILL+7, 1, 3, TIMBER)
        b.put(-way*3, HILL+1, 0, STEEL)
        result.update(b.cells)
    return result


def robots():
    b = Blueprint(ROBOTS)
    hall(b, -20, -8, 8, 20, 5, HULL, TEAL)
    b.clear(-8, -8, 1, 3, 12, 15)
    chimney(b, -19, 18, 10)
    for x, z in ((-21, 0), (18, 10), (2, 21)):
        lamp_post(b, x, z)
    b.fill(15, 19, 1, 1, 0, 3, STEEL)
    b.fill(16, 18, 2, 2, 0, 2, RUST)
    return b.cells


def joint():
    b = Blueprint(JOINT)
    # Centre of plans.
    hall(b, -4, 8, 11, 21, 5)
    b.clear(1, 3, 1, 3, 11, 11)
    b.fill(-1, 5, 7, 7, 13, 19, GLASS)
    # Two jaws of the joint, against the mountain.
    for z in (-13, 5):
        b.fill(-24, -17, 1, 9, z, z+2, KEEL)
        b.fill(-23, -18, 10, 10, z, z+2, BRASS)
    panel(b, -8, 12, -20, 7)
    for x, z in ((-12, 14), (12, 6)):
        lamp_post(b, x, z)
    return b.cells


def heart():
    b = Blueprint(HEART)
    # Lift of the chamber, on the surface.
    x, z = SHAFT[0]-HEART[0], SHAFT[1]-HEART[1]
    for a in (-2, 2):
        for c in (-2, 2):
            b.fill(x+a, x+a, 1, 5, z+c, z+c, STEEL)
    b.fill(x-2, x+2, 6, 6, z-2, z+2, BRASS)
    b.fill(x-1, x+1, 0, 0, z-1, z+1, GRATE)
    paved(b, 0, 0, 9)
    for index in range(12):
        angle = math.tau*index/12
        b.put(round(8*math.sin(angle)), 0, round(8*math.cos(angle)), BRASS)
    for index in range(6):
        angle = math.tau*index/6+.5
        column(b, round(14*math.sin(angle)), round(14*math.cos(angle)), 3+index % 3, STEEL, BRASS)
    # Lining of the chamber and of the shaft.
    limit = HOLLOW+2
    for a in range(-limit, limit+1):
        for c in range(-limit, limit+1):
            away = math.hypot(a, c)
            if away >= HOLLOW+1.5:
                continue
            high = ceiling(away)
            low = 0 if away < HOLLOW else ceiling(HOLLOW)-6
            for level in range(low, ceiling(max(0., away-2))+3 if away > 1 else high+2):
                cell = b.x+a, CELLAR+level, b.z+c
                if not hollow(*cell) and any(hollow(cell[0]+i, cell[1]+j, cell[2]+k) for i, j, k in
                                            ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    ring = round(away) in (9, 21) or level == 0 and round(math.degrees(math.atan2(a, c))) % 45 < 4 and away > 9
                    b.cells[cell] = (BRASS if ring else GRATE if level == 0 else KEEL if (level+round(away)) % 5 else STEEL)
    for y in range(CELLAR+1, GROUND):
        for a in range(-2, 3):
            for c in range(-2, 3):
                cell = SHAFT[0]+a, y, SHAFT[1]+c
                if max(abs(a), abs(c)) == 2 and not hollow(*cell):
                    b.cells[cell] = STEEL if y % 5 else WINDOW
    return b.cells


def structures():
    return [build() for build in (workshop, canal, steam, power, school, factory, junction, ridges, robots, joint, heart)]
