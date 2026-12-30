"""The broken world: ten realms on their plateaus, joined by roots above an abyss of mist."""

from array import array
from functools import lru_cache
import math

from .orma import Blueprint, noise, smooth
from .voxels import (BLUE, BRONZE, CROWN, DARK, FLUID, FRAME, GLASS, GROUND, HULL, ORE, PAD, RED,
                     RELIC, ROAD, SILICA, SOIL, SOLAR, TRUNK, TUFTS, VIOLET, VoxelWorld)

SIZE = 576
FLOOR, ABYSS = GROUND+1, 14
# Materials of this campaign: the ground of each realm takes ten numbers from LAND.
LAND = 90
LAVA, QUARTZ, EMBER, DUSKLEAF, PALELEAF, CHAR, BARK = range(100, 107)
ESSENCE = 110                # glowing colour of each essence, then white
NAMES = ("Earth", "Water", "Fire", "Air", "Light", "Shadow", "Metal", "Life", "Time", "Unity")
SITES = EARTH, WATER, FIRE, AIR, LIGHT, SHADOW, METAL, LIFE, TIME, UNITY = (
    (138,168), (250,112), (376,122), (462,214), (470,340), (396,446), (270,474), (142,420), (128,296), (288,288))
FLAT, EDGE = 27, 47          # radius of the even ground, and of the plateau
ROOTS = tuple(zip(SITES[:9], SITES[1:9]))+((TIME, EARTH), (EARTH, UNITY), (FIRE, UNITY), (LIGHT, UNITY), (METAL, UNITY),
                                          (TIME, UNITY))
ROOT_HALF = 5.
VOLCANO, CONE = (376,78), 24
RELIEF = (13, 3, 9, 27, 6, 10, 19, 7, 13, 3)
GATE = (-19, 16)             # offset of the gate of each realm


@lru_cache(maxsize=200000)
def realm(x, z):
    """Closest realm and distance to its centre."""
    return min((math.hypot(x-a, z-b), index) for index, (a, b) in enumerate(SITES))[::-1]


@lru_cache(maxsize=200000)
def root_distance(x, z):
    """Distance to the middle of the closest root. They wind a little."""
    x, z = x+5*math.sin(z*.06), z+5*math.sin(x*.06)
    best = 1e9
    for (ax, az), (bx, bz) in ROOTS:
        dx, dz = bx-ax, bz-az
        t = max(0., min(1., ((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz)))
        best = min(best, (x-ax-t*dx)**2+(z-az-t*dz)**2)
    return math.sqrt(best)


@lru_cache(maxsize=200000)
def border(x, z):
    """Distance outside the plateaus, negative on them."""
    index, away = realm(x, z)
    result = away-EDGE-14*(noise(x/13., z/13.)-.5)
    if index == 2:
        result = min(result, math.hypot(x-VOLCANO[0], z-VOLCANO[1])-CONE-3)
    return result


@lru_cache(maxsize=200000)
def elevation(x, z):
    index, away = realm(x, z)
    if away <= FLAT:
        return GROUND
    root = root_distance(x, z)-ROOT_HALF
    if root <= 0:
        return GROUND
    outside = border(x, z)
    if outside > 0:
        drop = min(outside, root-1.5)
        return GROUND if drop <= 0 else max(ABYSS, round(GROUND-7-drop*8-6*noise(x/4., z/4.)))
    if index == 2:
        reach = math.hypot(x-VOLCANO[0], z-VOLCANO[1])
        if reach < CONE:
            return GROUND+(24 if reach < 6 else round(36*(1-reach/CONE)+2*noise(x/3., z/3.)))
    shape = .65*noise(x/15., z/15.)+.35*noise(x/6.+40, z/6.)
    rise = RELIEF[index]*smooth(.22, .8, shape)*min(1., (away-FLAT)/9, root/7)*(1-.5*smooth(-8, 0, outside))
    if index in (0, 6):
        rise = rise//3*3                     # terraces of the quarry and of the mines
    return GROUND+round(rise)


KINDS = (("pine", "pine", "boulder"), ("willow", "willow", "pine"), ("charred",), ("poplar",), ("quartz", "poplar"),
         ("shade",), ("spike",), ("oak", "oak", "willow", "pine"), ("poplar", "quartz"), ("boulder",))
WOODEN = {"pine", "willow", "charred", "poplar", "shade", "oak"}


@lru_cache(maxsize=60000)
def plant(gx, gz):
    """Wild plant of a 6 x 6 cell: (x, z, kind, realm), or None."""
    seed = (gx*73856093 ^ gz*19349663) & 0x7fffffff
    x, z = gx*6+1+seed % 4, gz*6+1+(seed//11) % 4
    index, away = realm(x, z)
    if seed % 7 < (1, 2, 3, 3, 3, 1, 4, 1, 3, 6)[index] or away < FLAT+1.5 or root_distance(x, z) < ROOT_HALF+1.5:
        return None
    if border(x, z) > -3 or index == 2 and math.hypot(x-VOLCANO[0], z-VOLCANO[1]) < CONE:
        return None
    top = elevation(x, z)
    if any(abs(elevation(x+a, z+b)-top) > 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return None
    kinds = KINDS[index]
    return x, z, kinds[(seed//7) % len(kinds)], index


# Share of the ground of each realm under grass, in clumps. Fire only has dry stems, metal has none.
GRASS = (.20, .26, .035, .17, .12, .20, 0., .34, .12, .17)


def scatter(x, z):
    """Even random number of a cell, from 0 to 1: a plain product would draw rows."""
    seed = (x*0x1f1f1f1f ^ z*0x5f356495) & 0xffffffff
    seed = (seed ^ seed >> 15)*0x2c1b3c6d & 0xffffffff
    seed = (seed ^ seed >> 12)*0x297a2d39 & 0xffffffff
    return (seed ^ seed >> 15)/0x100000000


class Realms(VoxelWorld):
    size = SIZE

    def __init__(self):
        super().__init__()
        self.climate = self.grown = 0.
        self.grouped = {}
        self.tree = None         # growth of the world tree in the finale; None follows the story
        for cells in structures():
            self.structure(cells)

    def height(self, x, z):
        return elevation(x, z)

    def floor(self, x, z):
        return max(GROUND-3, elevation(x, z))

    def ground(self, x, y, z, top):
        index, away = realm(x, z)
        if away > FLAT-3 and top == GROUND:
            root = root_distance(x, z)
            if y == top and root < 2.4:
                return ROAD
            if border(x, z) > 0:
                return LAND+index if y == top and noise(x/3., z/3.) > .45 else BARK
        if index == 2 and top == GROUND+24 and math.hypot(x-VOLCANO[0], z-VOLCANO[1]) < 6:
            return LAVA
        return LAND+index

    def trunk(self, x, y, z):
        if self.grown > .95:                 # the tree of the finale, and the door between its roots
            a, b = x-UNITY[0], z-UNITY[1]
            if math.hypot(a, b) < 4.9 or abs(a) < 3 and 4 <= b < 7:
                return y < GROUND+(40 if b < 4 else 6)
        found = plant(x//6, z//6)
        if found is None or found[0] != x or found[1] != z:
            return False
        return found[2] != "boulder" and 0 < y-elevation(x, z) <= 2

    def walk(self, x, y, z):
        height = super().walk(x, y, z)
        if height is not None and any(self.block(a, math.floor(height)-1, b) == LAVA for a, b in self.footprint(x, z)):
            return None
        return height

    def decorate(self, vertices, chunk):
        if self.grass:
            self.tufts(vertices, chunk)

    def tufts(self, vertices, chunk):
        """Grass, coloured by the shader for each realm."""
        size = self.CHUNK
        x0, z0 = chunk[0]*size, chunk[1]*size
        for x in range(x0, x0+size):
            for z in range(z0, z0+size):
                index, _ = realm(x, z)
                chance = scatter(x, z)
                if chance >= 2*GRASS[index] or chance >= 2*GRASS[index]*smooth(.25, .75, noise(x/5.+9, z/5.)):
                    continue
                if (x, FLOOR, z) in self.base or (x, GROUND, z) in self.base:
                    continue
                if (x, GROUND, z) in self.changes or border(x, z) > -1 or root_distance(x, z) < 3:
                    continue
                y, tall, turn = elevation(x, z)+1, .42+.36*scatter(z, x), .6*scatter(x+7, z)
                for angle in (.45+turn, -1.05+turn):         # never close to the z axis: the blades are cut along x
                    c, d = .5+.52*math.cos(angle), .5+.52*math.sin(angle)
                    a, b = 1-c, 1-d
                    corners = tuple((*corner, 0, 1, 0, TUFTS, index) for corner in
                                    ((x+a, y, z+b), (x+c, y, z+d), (x+c, y+tall, z+d), (x+a, y+tall, z+b)))
                    for corner in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0):
                        vertices.extend(corners[corner])

    def copies(self, chunk):
        """Plants of a chunk: kind -> 8 numbers each, from the corner of the chunk."""
        if chunk not in self.grouped:
            size, found = self.CHUNK, {}
            x0, z0 = chunk[0]*size, chunk[1]*size
            for gx in range(x0//6, (x0+size)//6+1):
                for gz in range(z0//6, (z0+size)//6+1):
                    tree = plant(gx, gz)
                    if tree and x0 <= tree[0] < x0+size and z0 <= tree[1] < z0+size:
                        x, z, kind, _ = tree
                        turn = math.pi*noise(z*1.7, x*1.3)
                        found.setdefault(kind, array("f")).extend((
                            x+.5-x0, elevation(x, z)+1-GROUND, z+.5-z0, .85+.7*noise(x*1.1, z*1.9),
                            0., math.sin(turn), 0., math.cos(turn)))
            self.grouped[chunk] = found
        return self.grouped[chunk]


# Small islands which float around: offset from a realm, height and size. Two of them are raised above the relief.
ISLES = tuple((index, 53+9*(index*7 % 3), (index*2.39+turn*2.6) % math.tau, {0: 11, 7: 27}.get(index*2+turn, 6+(index*5+turn*11) % 23), .8+.35*((index+turn) % 3))
              for index in range(9) for turn in (0, 1))


class Isles:
    """Distant plants and floating islands."""

    def __init__(self):
        self.crowns = {}

    def release(self, ui):
        for handle in self.crowns.values():
            if handle is not None:
                ui.mesh_release(handle)
        self.crowns.clear()

    @staticmethod
    def woods(ui, index):
        """Simple crowns for the plants of a realm, hidden close to the player by the shader."""
        vertices = array("f")
        a, b = SITES[index]
        for gx in range((a-62)//6, (a+62)//6+1):
            for gz in range((b-62)//6, (b+62)//6+1):
                tree = plant(gx, gz)
                if not tree or tree[3] != index or tree[2] not in WOODEN:
                    continue
                x, z = tree[0]+.5, tree[1]+.5
                y = elevation(*tree[:2])+2.4
                tip, wide = (x, y+(5. if tree[2] in ("pine", "poplar") else 3.2), z), 1.2 if tree[2] == "poplar" else 1.9
                ring = ((x-wide, y, z-wide), (x+wide, y, z-wide), (x+wide, y, z+wide), (x-wide, y, z+wide))
                for side, normal in enumerate(((0, .5, -.86), (.86, .5, 0), (0, .5, .86), (-.86, .5, 0))):
                    for corner in (ring[side], tip, ring[(side+1) % 4]):
                        vertices.extend((*corner, *normal, CROWN, index))
        return ui.mesh_upload(vertices) if vertices else None

    def draws(self, ui, world, models, position, params):
        result, (x, _, z) = [], position
        missing = 1
        for index in sorted(range(9), key=lambda index: math.dist((x, z), SITES[index])):
            if math.dist((x, z), SITES[index]) > 330:
                continue
            if index not in self.crowns:
                if not missing:
                    continue
                missing -= 1
                self.crowns[index] = self.woods(ui, index)
            if self.crowns[index] is not None:
                result.append({"mesh": self.crowns[index], "params": params})
        grown = world.tree if world.tree is not None else float(world.grown > .95)
        if grown > .02:
            result.append({"mesh": models.mesh(ui, "world tree"), "at": (UNITY[0]+.5, GROUND+1, UNITY[1]+.5), "scale": grown,
                           "params": params})
        cx, cz = world.chunk(math.floor(x), math.floor(z))
        for a in range(cx-world.NEAR, cx+world.NEAR+1):
            for b in range(cz-world.NEAR, cz+world.NEAR+1):
                for kind, copies in world.copies((a, b)).items():
                    result.append({"mesh": models.mesh(ui, kind), "at": (a*world.CHUNK, GROUND, b*world.CHUNK),
                                   "transforms": copies, "still": True, "params": params})
        for step, (index, away, angle, height, size) in enumerate(ISLES):
            a, b = SITES[index]
            at = a+away*math.sin(angle), GROUND+height+.7*math.sin(ui.time()*.3+step), b+away*math.cos(angle)
            if math.hypot(at[0]-x, at[2]-z) < 330:
                result.append({"mesh": models.mesh(ui, f"isle{index}"), "at": at, "scale": size,
                               "turn": (step*.17 % 1., 0, 0), "params": params})
        return result


def gate(b):
    """Stone frame of the passage to the other realms."""
    x, z = GATE
    for side in (-2, 2):
        b.fill(x+side, x+side, 1, 4, z, z, RELIC)
    b.fill(x-2, x+2, 5, 5, z, z, RELIC)
    b.fill(x-1, x+1, 0, 0, z-1, z+1, PAD)


def paved(b, x, z, radius, material=PAD):
    for a in range(-radius, radius+1):
        for c in range(-radius, radius+1):
            if math.hypot(a, c) <= radius+.3:
                b.put(x+a, 0, z+c, material)


def shell(b, x0, x1, z0, z1, height, wall, roof=None):
    """Hollow building."""
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            b.put(x, 0, z, PAD)
            if x in (x0, x1) or z in (z0, z1):
                for y in range(1, height+1):
                    b.put(x, y, z, wall)
            if roof is not None:
                b.put(x, height+1, z, roof)


def column(b, x, z, height, material=HULL, cap=None):
    b.fill(x, x, 1, height, z, z, material)
    if cap:
        b.put(x, height+1, z, cap)


CAVE_DOOR = tuple((0, y, -15) for y in (1, 2))


def earth():
    b = Blueprint(EARTH)
    gate(b)
    paved(b, 0, 6, 5)
    for index, (x, z) in enumerate(((7, 9), (3, 13), (-3, 13), (-7, 9), (-7, 3), (-3, -1), (3, -1), (7, 3))):
        column(b, x, z, 3+index % 2, RELIC if index % 3 == 0 else HULL)
    # Mound of the cave, closed by a slab.
    for x in range(-7, 8):
        for z in range(-24, -14):
            for y in range(1, 7):
                if (x/7.6)**2+((z+20)/5.6)**2+(y/7)**2 < 1.25:
                    b.put(x, y, z, LAND if y > 4 or (x*7+z*3+y*5) % 4 else HULL)
    b.clear(-2, 2, 1, 3, -22, -17)
    b.clear(0, 0, 1, 2, -16, -15)
    for x in (-1, 0, 1):
        b.put(x, 3, -15, RELIC)
        for y in (1, 2):
            b.put(x, y, -15, RELIC)
            if x:
                b.put(x, y, -16, HULL)
    for z in range(-22, -16):
        b.put(0, 0, z, RELIC)
    # Cut blocks of the quarry.
    for x, z, high in ((15, -12, 2), (22, -8, 3), (-20, -11, 2), (-23, 0, 2)):
        b.fill(x, x+1, 1, high, z, z+1, HULL)
    return b.cells


BED = (-21, -5, -14, -10)    # dry river: x and z
FLOODED = tuple((x, y, z) for x in (6, 7, 8) for z in (-17, -16, -15, -14) for y in (1, 2))


def water():
    b = Blueprint(WATER)
    gate(b)
    x0, x1, z0, z1 = BED
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            b.put(x, 0, z, SOIL)
        b.put(x, 1, z0-1, LAND+1)
        b.put(x, 1, z1+1, LAND+1)
    # Temple of the springs: a flooded passage, then its hall.
    shell(b, 2, 12, -23, -13, 4, HULL, BLUE)
    b.fill(3, 11, 1, 4, -17, -14, HULL)
    b.clear(6, 8, 1, 3, -17, -14)
    b.clear(7, 7, 1, 2, -13, -13)
    for x, y, z in FLOODED:
        b.put(x, y, z, FLUID)
    for y in (1, 2):
        b.put(7, y, -13, BLUE)
    for x in (2, 12):
        column(b, x, -12, 4, HULL, VIOLET)
    paved(b, 3, -3, 3)
    b.fill(-2, 2, 1, 1, -9, -9, HULL)
    return b.cells


HEARTH = ((16, 10), (17, 10))


def fire():
    b = Blueprint(FIRE)
    gate(b)
    for x, z0, z1 in ((-7, -26, 3), (-6, -26, 4), (8, -26, -7), (9, -25, -6)):
        for z in range(z0, z1+1):
            b.put(x, 0, z, LAVA)
    for x, z in ((-8, -10), (-5, -18), (-8, 4), (-5, 0), (10, -20), (7, -14), (10, -8)):
        b.put(x, 1, z, DARK)
    for x, z in HEARTH:
        b.put(x, 0, z, EMBER)
    # Heat chamber behind its lock.
    shell(b, 12, 20, -18, -9, 4, DARK, DARK)
    b.clear(16, 16, 1, 2, -9, -9)
    for y in (1, 2):
        b.put(16, y, -9, RED)
    for x in (13, 19):
        b.put(x, 0, -14, EMBER)
    for x, z, high in ((-20, 2, 3), (21, 6, 2), (4, 21, 3), (-16, -19, 4)):
        column(b, x, z, high, DARK, EMBER)
    return b.cells


STAIR = tuple((x, 11-x if x > 2 else 9, z) for x in range(10, -1, -1) for z in (-13, -12))


def air():
    b = Blueprint(AIR)
    gate(b)
    # High tower, whose top is reached by floating steps.
    b.fill(-2, 2, 1, 9, -18, -14, HULL)
    for x in (-2, 2):
        for z in (-18, -14):
            if (x, z) != (2, -14):
                column(b, x, z, 10, HULL, BRONZE)
    # Windmill.
    b.fill(16, 18, 1, 6, -15, -13, HULL)
    b.fill(15, 19, 7, 7, -16, -12, FRAME)
    b.fill(16, 18, 8, 8, -15, -13, FRAME)
    # Suspended citadel.
    for x, y, z, r in ((-30, 26, -14, 6), (26, 34, 22, 5), (4, 42, -34, 7)):
        for a in range(-r, r+1):
            for c in range(-r, r+1):
                away = math.hypot(a, c)
                if away <= r:
                    for depth in range(1+round((r-away)*.9)):
                        b.put(x+a, y-depth, z+c, LAND+3 if depth == 0 else HULL)
        column(b, x, z, 0)
        b.fill(x-1, x+1, y+1, y+7, z-1, z+1, HULL)
        b.fill(x-2, x+2, y+8, y+8, z-2, z+2, BLUE)
        b.put(x, y+9, z, BRONZE)
    paved(b, 0, 10, 2)
    return b.cells


HALL_DOOR = tuple((0, y, -14) for y in (1, 2, 3))


def light():
    b = Blueprint(LIGHT)
    gate(b)
    shell(b, -9, 9, -23, -14, 6, GLASS, None)
    for x in range(-9, 10, 3):
        for z in (-23, -14):
            column(b, x, z, 7, HULL, QUARTZ if x % 2 else None)
    for z in (-20, -17):
        for x in (-9, 9):
            column(b, x, z, 7, HULL)
    for x in range(-9, 10):
        for z in (-23, -14):
            b.put(x, 7, z, HULL)
    for y in (1, 2, 3):
        b.put(0, y, -14, RELIC)
    paved(b, 14, -13, 3)
    for x, z in ((-21, -9), (-22, 6), (22, -12), (6, 24), (-8, 23)):
        for a, c, high in ((0, 0, 4), (1, 0, 2), (0, 1, 3)):
            b.fill(x+a, x+a, 1, high, z+c, z+c, QUARTZ)
    return b.cells


MAZE_DOORS = {door: tuple((x, y, z) for y in (1, 2, 3) for z in (11, 12, 13)) for door, x in enumerate((11, 14, 17))}


def shadow():
    b = Blueprint(SHADOW)
    gate(b)
    b.fill(-18, -1, 1, 5, -17, -17, HULL)
    for x in (-18, -1):
        column(b, x, -16, 3, DARK, VIOLET)
    # Hut of the guide.
    shell(b, 4, 10, -21, -15, 3, FRAME, FRAME)
    b.clear(7, 7, 1, 2, -15, -15)
    b.fill(5, 9, 5, 5, -20, -16, FRAME)
    # Passage of the moon doors.
    for x in range(9, 22):
        for z in (10, 14):
            b.fill(x, x, 1, 3, z, z, RELIC if x % 4 == 1 else DARK)
        for z in (11, 12, 13):
            b.put(x, 0, z, PAD)
    b.fill(21, 21, 1, 3, 10, 14, DARK)
    paved(b, 0, 0, 3)
    for x, z in ((-22, 4), (22, -6), (-6, 23)):
        b.crystals(x, z)
    return b.cells


VAULT_DOOR = tuple((-2, y, -15) for y in (1, 2))


def metal():
    b = Blueprint(METAL)
    gate(b)
    shell(b, -7, 3, -23, -15, 4, FRAME, BRONZE)
    b.clear(-2, -2, 1, 2, -15, -15)
    for y in (1, 2):
        b.put(-2, y, -15, BRONZE)
    b.fill(4, 10, 0, 0, 4, 10, PAD)
    for x in (8, 20):
        for z in (17, 19):
            column(b, x, z, 6, FRAME, RED if x == 8 else BLUE)
    for x, z, material in ((-20, -9, ORE), (-16, -16, BRONZE), (-10, -22, SILICA), (15, -16, DARK), (21, -8, VIOLET)):
        for a, c, high in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (-1, 0, 1)):
            b.fill(x+a, x+a, 1, high, z+c, z+c, material)
    return b.cells


def life():
    b = Blueprint(LIFE)
    gate(b)
    # Fossil trunks, and ribs of an ancient creature.
    for x, z, high in ((-22, -10, 7), (22, -8, 9), (-23, 6, 5), (12, 21, 8), (-8, 24, 6)):
        column(b, x, z, high, DARK)
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b.put(x+a, 1, z+c, DARK)
            b.put(x+a, high, z+c, DARK)
    for step in range(4):
        z = -4+step*2
        for side in (-1, 1):
            column(b, 19+side*3, z-8, 3, SILICA)
    paved(b, 2, 10, 2, SOIL)
    return b.cells


HALL = (7, 17, -6, 3)        # room which exists in three ages: x and z
TIME_DOOR = tuple((17, y, -2) for y in (1, 2))


def ages():
    """Blocks of the room in the past, the present and the future."""
    x0, x1, z0, z1 = HALL
    result = [{}, {}, {}]
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, 6):
                cell = TIME[0]+x, GROUND+y, TIME[1]+z
                if y == 5:
                    result[0][cell] = SOLAR
                    if (x+z) % 3:
                        result[2][cell] = GLASS
                elif edge and not (z == z1 and 11 <= x <= 13 and y < 4) and (x, y, z) not in TIME_DOOR:
                    result[0][cell] = HULL
                    result[2][cell] = BRONZE if x % 4 == 1 else HULL
                    if y <= 1+(x*7+z*13) % 4 or x == x1 and -4 <= z <= 0:
                        result[1][cell] = HULL if (x+y+z) % 3 else DARK
    for x, y, z in TIME_DOOR:
        cell = TIME[0]+x, GROUND+y, TIME[1]+z
        result[0][cell] = result[1][cell] = RELIC
    return result


def time():
    b = Blueprint(TIME)
    gate(b)
    x0, x1, z0, z1 = HALL
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            b.put(x, 0, z, PAD)
    # Alcove behind the door of the future.
    shell(b, 17, 22, -5, 1, 4, HULL, SOLAR)
    b.clear(17, 17, 1, 4, -5, 1)
    b.fill(17, 17, 1, 4, 1, 1, HULL)
    b.fill(17, 17, 1, 4, -5, -5, HULL)
    paved(b, 0, 0, 4)
    # Great clock, north of the site.
    b.fill(-6, 6, 1, 12, -23, -21, HULL)
    b.fill(-7, 7, 13, 13, -24, -20, SOLAR)
    b.fill(-4, 4, 14, 16, -23, -21, HULL)
    for index in range(12):
        x, y = round(4.4*math.sin(math.tau*index/12)), round(7+4.4*math.cos(math.tau*index/12))
        b.put(x, y, -20, BRONZE)
    for x, z, high in ((-22, -8, 5), (-23, 5, 7), (21, 12, 6)):
        column(b, x, z, high, HULL, SOLAR)
    return b.cells


PEDESTALS = ((10, 0), (8, 6), (2, 10), (-5, 9), (-9, 3), (-9, -3), (-5, -9), (2, -10), (8, -6))


def unity():
    b = Blueprint(UNITY)
    gate(b)
    for index, angle in enumerate(math.tau*step/12+.26 for step in range(12)):
        x, z = round(23*math.sin(angle)), round(23*math.cos(angle))
        if math.dist((x, z), GATE) > 5:
            column(b, x, z, 2+(index*5) % 6, HULL, RELIC if index % 2 else None)
    return b.cells


def structures():
    return [build() for build in (earth, water, fire, air, light, shadow, metal, life, time, unity)]
