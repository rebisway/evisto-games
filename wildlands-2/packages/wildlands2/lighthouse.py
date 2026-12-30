"""The world without a day: relief, lake, roads, lights and structures of the sixth campaign."""

from array import array
from functools import lru_cache
import math

from . import meadow
from .meadow import scatter
from .orma import Blueprint, noise, smooth
from .realms import paved, shell
from .voxels import CONSOLE, CROWN, FLUID, GLASS, GROUND, PAD, ROAD, VoxelWorld

(TURF, STONE, CRAG, SNOW, LAKE, BEAM, PLASTER, TILE, PANE, LANTERN, CRYSTAL, WHITE, SCARLET, GILT, THORN, SLATE) = range(156, 172)
SIZE = 704
FLOOR = GROUND+1
SITES = REFUGE, VILLAGE, MINE, TOWERS, FOREST, OBSERVATORY, WORKS, CLIFF, VAULT, LAST = (
    (112,118), (214,196), (150,330), (330,118), (486,236), (590,372), (474,486), (430,600), (250,540), (352,350))
FLAT = 26
PLATEAU = 14                 # height of the observatory over the plain
# Lighthouses on the land, around their site.
BEACONS = (286,104), (336,74), (388,126)
ROADS = ((REFUGE, VILLAGE), (VILLAGE, MINE), (VILLAGE, TOWERS), (TOWERS, FOREST), (FOREST, OBSERVATORY), (OBSERVATORY, WORKS),
         (WORKS, CLIFF), (CLIFF, VAULT), (VAULT, LAST), (VAULT, MINE), (VILLAGE, LAST), *((TOWERS, place) for place in BEACONS))
ROAD_HALF = 4.
SHORE, ISLAND = 80, 25       # radius of the lake and of the island of the last lighthouse
# Hill of the mine: its middle, its height, and the galleries at the level of the plain.
HILL, HILLTOP = (74,330), 18
ROOMS = ((106,317,8), (106,343,8), (88,330,8))
PIT = (88,330)
GATE = 116                   # x of the entrance of the mine
# Stream of the village: x and z from its site, and its depth.
STREAM, DEPTH = (-4,11,17,20), 3
# Fortress over the plain: islands as x and z from its keep, and radius.
KEEP, SKY = (430,556), GROUND+46
ISLES = ((0,0,16), (0,30,8), (30,0,8), (-30,0,8))
DISC, HIGH = 23, GROUND+72   # hall of the mechanism of the sky, over the site of the vault
TOWER = (352,344)            # the last lighthouse
BROKEN, SUMMIT, BALCONY = 14, GROUND+34, 12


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
    """Distance to the closest even ground: sites, lighthouses and roads."""
    d = road_distance(x, z)-ROAD_HALF
    for a, b in SITES:
        d = min(d, math.hypot(x-a, z-b)-FLAT)
    for a, b in BEACONS:
        d = min(d, math.hypot(x-a, z-b)-9)
    return max(0., d)


@lru_cache(maxsize=200000)
def shore(x, z):
    """Distance to the shore, negative on the lake."""
    away = math.hypot(x-LAST[0], z-LAST[1])
    return max(away-SHORE-10*(noise(x/17., z/17.)-.5), ISLAND+3*noise(x/7., z/7.)-away)


def drowned(x, z):
    return shore(x, z) < 0 and road_distance(x, z) > 3.2


@lru_cache(maxsize=200000)
def elevation(x, z):
    if drowned(x, z):
        return GROUND-1
    a, b, c, e = STREAM
    if a <= x-VILLAGE[0] <= b and c <= z-VILLAGE[1] <= e:
        return GROUND-DEPTH
    if GATE < x < GATE+8 and abs(z-MINE[1]) <= 6:       # cutting before the mine
        return GROUND
    rise = PLATEAU*(1-smooth(FLAT+2, FLAT+42, math.hypot(x-OBSERVATORY[0], z-OBSERVATORY[1])))
    hill = HILLTOP*max(0., min(1., (48-math.hypot(x-HILL[0], z-HILL[1]))/22))
    for a, b, radius in ROOMS:                          # rock over the halls of the mine
        hill = max(hill, 9-2*max(0., math.hypot(x-a, z-b)-radius-1.5))
    edge = (abs((x-352)/352)**4+abs((z-352)/352)**4)**.25*352
    peaks = max(0., edge-296)*(.7+.9*noise(x/19., z/19.))
    d = openness(x, z)
    shape = .68*noise(x/46., z/46.)+.32*noise(x/14.+40, z/14.)
    relief = 20*smooth(.34, .85, shape)*smooth(0, 18, d)*smooth(0, 24, shore(x, z) if shore(x, z) > 0 else 0)
    return GROUND+round(max(hill, rise+relief+min(1., d/9)*1.4*noise(x/6., z/6.)+peaks*smooth(0, 10, d)))


def vault(x, z):
    """Height of the galleries of the mine at a place, or 0."""
    if GATE-34 <= x <= GATE and abs(z-MINE[1]) <= 2:
        high = 4
    elif abs(x-ROOMS[0][0]) <= 1 and abs(z-MINE[1]) <= 13:
        high = 4
    else:
        high = 0
    for a, b, radius in ROOMS:
        away = math.hypot(x-a, z-b)
        if away <= radius:
            high = max(high, 3+round(3*math.sqrt(1-(away/(radius+.5))**2)))
    return high


def hollow(x, y, z):
    """Whether a cell is dug in the hill."""
    if y <= GROUND or not 78 <= x <= GATE or abs(z-MINE[1]) > 23:
        return False
    return y <= GROUND+vault(x, z) or max(abs(x-PIT[0]), abs(z-PIT[1])) <= 1


def crossing(place, away, side=0):
    """Column beside a road of `ROADS`, at a distance from its start."""
    (ax, az), (bx, bz) = ROADS[place]
    length = math.hypot(bx-ax, bz-az)
    dx, dz = (bx-ax)/length, (bz-az)/length
    return round(ax+dx*away-dz*side), round(az+dz*away+dx*side)


KINDS = ("fir", "fir", "oak tree", "undergrowth", "fir", "oak tree", "toadstool", "boulders")
GLOWING = ("lantern tree", "toadstool", "lantern tree", "fir", "toadstool", "lantern tree")
TALL = {"fir", "oak tree", "lantern tree"}


def wooded(x, z):
    """Whether a place belongs to the forest of shadows."""
    return math.hypot(x-FOREST[0], z-FOREST[1]) < 74+16*noise(x/20., z/20.)


@lru_cache(maxsize=60000)
def plant(gx, gz):
    """What stands in a 6 x 6 cell: (x, z, kind), or None."""
    seed = int(scatter(gx, gz)*0x7fffffff)
    x, z = gx*6+1+seed % 4, gz*6+1+(seed//11) % 4
    if not (4 < x < SIZE-4 and 4 < z < SIZE-4) or openness(x, z) < 1.8 or abs(shore(x, z)) < 2 or drowned(x, z):
        return None
    deep = wooded(x, z)
    if seed % 7 < (1 if deep else 3) or not deep and noise(x/33.+9, z/33.) < .36:
        return None
    top = elevation(x, z)
    if top > 104 or math.hypot(x-PIT[0], z-PIT[1]) < 9 or any(abs(elevation(x+a, z+b)-top) > 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return None
    kinds = GLOWING if deep else KINDS
    return x, z, kinds[(seed//7) % len(kinds)]


class Nightland(VoxelWorld):
    size = SIZE
    GLEAM = 9.               # reach of a lamp, in blocks

    def __init__(self):
        super().__init__()
        self.climate = self.grown = 0.
        self.grouped = {}
        self.waiting = set()     # desks of the last lighthouse, until its platform is there
        self.lamps = set()       # cells which give light, besides the ones of the structures
        self.shining = {}        # chunk -> lamps of the structures
        for cells in structures():
            self.structure(cells)
            for cell, material in cells.items():
                if material in (LANTERN, CRYSTAL):
                    self.shining.setdefault(self.chunk(cell[0], cell[2]), []).append(cell)

    def height(self, x, z):
        return elevation(x, z)

    def ground(self, x, y, z, top):
        if y > GROUND and hollow(x, y, z):
            return None
        if y == top:
            if top == GROUND-1 and drowned(x, z):
                return LAKE
            if road_distance(x, z) < 2.4:
                return ROAD
            if top > 100-6*noise(x/9., z/9.):
                return SNOW
            if top > 84 or top < GROUND-1:
                return CRAG
            if shore(x, z) < 2.5 and math.hypot(x-LAST[0], z-LAST[1]) > ISLAND+4:
                return STONE
            return TURF
        return CRAG if y < top-2 or top > 84 else STONE

    def set(self, cell, material):
        x, y, z = cell
        if material == CONSOLE and y == SUMMIT+1 and math.hypot(x-TOWER[0], z-TOWER[1]) < 16 and self.block(x, SUMMIT, z) is None:
            self.waiting.add(cell)
            return
        super().set(cell, material)
        if y == SUMMIT and (x, y+1, z) in self.waiting:
            self.waiting.remove((x, y+1, z))
            super().set((x, y+1, z), CONSOLE)

    def walk(self, x, y, z):
        """The lake stops the walkers."""
        level = super().walk(x, y, z)
        if level == GROUND and any(drowned(a, b) for a, b in self.footprint(x, z)):
            return None
        return level

    def trunk(self, x, y, z):
        found = plant(x//6, z//6)
        if found is None or found[0] != x or found[1] != z or found[2] not in TALL:
            return False
        return 0 < y-elevation(x, z) <= 2

    # Light of the lamps, kept in the vertices.
    def light(self, wanted):
        """Set the lamps placed by the player."""
        for cell in self.lamps ^ wanted:
            x, _, z = cell
            reach = math.ceil(self.GLEAM)
            self.dirty.update(self.chunk(x+a, z+b) for a in (-reach, 0, reach) for b in (-reach, 0, reach))
        self.lamps = set(wanted)

    def meshing(self, vertices, chunk):
        yield from super().meshing(vertices, chunk)
        yield from self.enlighten(vertices, chunk[:2])

    def enlighten(self, vertices, chunk):
        """Add the light received to the number of the material: its fraction, below one half."""
        size, reach = self.CHUNK, self.GLEAM
        x0, z0 = chunk[0]*size, chunk[1]*size
        near = [cell for a in (-1, 0, 1) for b in (-1, 0, 1) for cell in self.shining.get((chunk[0]+a, chunk[1]+b), ())]
        near += [cell for cell in self.lamps if x0-reach < cell[0] < x0+size+reach and z0-reach < cell[2] < z0+size+reach]
        if not near:
            return
        lamps, seen = [(x+.5, y+.5, z+.5) for x, y, z in near], {}
        for step, start in enumerate(range(0, len(vertices), 8)):
            if not step % 400:
                yield
            material = vertices[start+6]
            if material in (FLUID, GLASS):
                continue
            x, y, z = place = vertices[start], vertices[start+1], vertices[start+2]
            # What turns its back to the lamp stays dark.
            nx, ny, nz = way = vertices[start+3], vertices[start+4], vertices[start+5]
            share = seen.get((place, way))
            if share is None:
                share = 0.
                for a, b, c in lamps:
                    dx, dy, dz = a-x, b-y, c-z
                    away = dx*dx+dy*dy+dz*dz
                    if away < reach*reach:
                        away = math.sqrt(away)+.01
                        facing = (dx*nx+dy*ny+dz*nz)/away
                        share += max(0., 1-away/reach)**1.4*max(.12, .4+.6*facing)
                seen[place, way] = share = .44*min(1., share)
            vertices[start+6] = material+share

    # Plants.
    def decorate(self, vertices, chunk):
        return meadow.tufts(self, vertices, chunk)

    def meadow(self, x, z, chance, lush):
        """Tall grass of the night, thicker in the forest."""
        if chance > (.46 if wooded(x, z) else .30)*lush or drowned(x, z) or road_distance(x, z) < 3 or 0 <= shore(x, z) < 2.5:
            return None
        y = elevation(x, z)
        if y > 82 or y < GROUND or (x, y+1, z) in self.base or (x, y, z) in self.base or (x, y, z) in self.changes:
            return None
        return y, .34, 0

    @staticmethod
    def wild(x, z):
        return openness(x, z) > 1.5

    def copies(self, chunk):
        """Plants of a chunk: kind -> 8 numbers each, from the corner of the chunk."""
        if (chunk, self.grass) not in self.grouped:
            size, found = self.CHUNK, {}
            x0, z0 = chunk[0]*size, chunk[1]*size

            def add(kind, x, y, z, scale, turn):
                found.setdefault(kind, array("f")).extend((x-x0, y-GROUND, z-z0, scale, 0., math.sin(turn), 0., math.cos(turn)))
            for gx in range(x0//6, (x0+size)//6+1):
                for gz in range(z0//6, (z0+size)//6+1):
                    tree = plant(gx, gz)
                    if tree and x0 <= tree[0] < x0+size and z0 <= tree[1] < z0+size:
                        x, z, kind = tree
                        add(kind, x+.5, elevation(x, z)+1, z+.5, .8+.6*scatter(x+3, z), math.pi*scatter(z, x))
            for (x, y, z), scale, turn in meadow.bushes(self, chunk):
                add(meadow.BUSH, x, y, z, scale, turn)
            self.grouped[chunk, self.grass] = found
        return self.grouped[chunk, self.grass]


PATCH = 88


class Woods:
    """Plants around the player, and the simple crowns of the far ones."""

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
        for gx in range(tile[0]*PATCH//6, (tile[0]+1)*PATCH//6+1):
            for gz in range(tile[1]*PATCH//6, (tile[1]+1)*PATCH//6+1):
                tree = plant(gx, gz)
                if not tree or (tree[0]//PATCH, tree[1]//PATCH) != tile or tree[2] not in TALL:
                    continue
                x, z, glow = tree[0]+.5, tree[1]+.5, float(tree[2] == "lantern tree")
                y = elevation(*tree[:2])+2.2
                tip, ring = (x, y+4.6, z), ((x-1.6, y, z-1.6), (x+1.6, y, z-1.6), (x+1.6, y, z+1.6), (x-1.6, y, z+1.6))
                for side, normal in enumerate(((0, .5, -.86), (.86, .5, 0), (0, .5, .86), (-.86, .5, 0))):
                    for corner in (ring[side], tip, ring[(side+1) % 4]):
                        vertices.extend((*corner, *normal, CROWN, glow))
        return ui.mesh_upload(vertices) if vertices else None

    def draws(self, ui, world, models, position, params):
        result, (x, _, z) = [], position
        missing = 1
        for a in range(max(0, int(x-240)//PATCH), min(SIZE//PATCH, int(x+240)//PATCH+1)):
            for b in range(max(0, int(z-240)//PATCH), min(SIZE//PATCH, int(z+240)//PATCH+1)):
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
        return result


def house(b, x0, x1, z0, z1, height=4, door=None):
    """Plastered house with a timber frame, lit windows and a steep roof along x. `door` is a cell of a wall."""
    shell(b, x0, x1, z0, z1, height, PLASTER)
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            if x in (x0, x1) or z in (z0, z1):
                along = x-x0 if z in (z0, z1) else z-z0
                if x in (x0, x1) and z in (z0, z1):
                    b.fill(x, x, 1, height, z, z, BEAM)
                else:
                    b.put(x, 1, z, STONE)
                    b.put(x, height, z, BEAM)
                    if along % 3 == 2:
                        b.fill(x, x, 2, 3, z, z, PANE)
    deep = (z1-z0+2)//2
    for step in range(deep+1):
        for z in {z0-1+step, z1+1-step}:
            b.fill(x0-1, x1+1, height+1+step, height+1+step, z, z, TILE)
        for x in (x0, x1):           # gables
            for z in range(z0+step, z1-step+1):
                b.put(x, height+1+step, z, PLASTER)
    if door:
        b.clear(door[0], door[0], 1, 2, door[1], door[1])


def lamp(b, x, z, high=3):
    b.fill(x, x, 1, high, z, z, BEAM)
    b.put(x, high+1, z, LANTERN)


def rampart(b, x, z, level=5):
    """Small tower with a lantern at its top."""
    b.fill(x-1, x+1, 1, level, z-1, z+1, STONE)
    b.put(x, level+1, z, LANTERN)


# Blocks which open during a mission, from their site.
ARCHIVE_DOOR = ((-4, 1, -13), (-4, 2, -13))
MINE_DOOR = tuple((GATE-MINE[0], y, z) for y in range(1, 5) for z in range(-2, 3))
HEDGE_DOOR = tuple((x, y, -11) for x in (13, 14, 15) for y in (1, 2, 3))
KEEP_DOOR = tuple((x, y, -7) for x in (-1, 0, 1) for y in (1, 2, 3))


def refuge():
    b = Blueprint(REFUGE)
    house(b, -5, 3, -14, -7, 4, (-1, -7))
    for x, z in ((6, -6), (-9, 12)):
        lamp(b, x, z)
    b.fill(9, 11, 1, 1, -10, -10, BEAM)
    b.fill(9, 11, 1, 2, -11, -11, BEAM)
    return b.cells


HOMES = ((-21, -15, -4, 1), (-21, -15, 6, 11), (14, 20, 5, 10))


def village():
    b = Blueprint(VILLAGE)
    paved(b, 0, 0, 8)
    for x0, x1, z0, z1 in HOMES:
        house(b, x0, x1, z0, z1, 4, ((x1 if x0 < 0 else x0), z0+2))
    house(b, -9, 1, -21, -13, 4, (-4, -13))       # archives
    for cell in ARCHIVE_DOOR:
        b.put(*cell, SLATE)
    house(b, 9, 17, -17, -10, 4, (12, -10))       # workshop
    # The well.
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            b.put(x, 1, z, STONE)
    b.put(0, 1, 0, FLUID)
    for x in (-1, 1):
        b.fill(x, x, 2, 4, 0, 0, BEAM)
    b.fill(-1, 1, 5, 5, -1, 1, TILE)
    # Gate towards the refuge.
    for x, z in ((-20, -20), (-24, -12)):
        rampart(b, x, z, 4)
    for x in range(STREAM[0], STREAM[1]+1):
        for z in range(STREAM[2], STREAM[3]+1):
            b.put(x, -1, z, FLUID)
    for x in (-3, 2):
        for z in (STREAM[2]-1, STREAM[3]+1):
            b.fill(x, x, 0, 2, z, z, STONE)
    return b.cells


def mine():
    b = Blueprint(MINE)
    x = GATE-MINE[0]
    for side in (-3, 3):
        b.fill(x, x+1, 1, 5, side, side, BEAM)
    b.fill(x, x+1, 5, 6, -3, 3, BEAM)
    for cell in MINE_DOOR:
        b.put(*cell, BEAM)
    b.put(x+1, 7, 0, LANTERN)
    house(b, 2, 9, -18, -11, 4, (5, -11))
    lamp(b, 12, -4)
    lamp(b, -14, 8)
    # Lining of the galleries: what surrounds a dug cell must be drawn.
    ways = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    for a in range(76, GATE+1):
        for c in range(MINE[1]-24, MINE[1]+25):
            shaft = max(abs(a-PIT[0]), abs(c-PIT[1])) <= 2
            for y in range(GROUND, GROUND+(HILLTOP if shaft else 7)+1):
                cell = a, y, c
                if cell not in b.cells and y <= elevation(a, c) and not hollow(*cell) and any(
                        hollow(a+i, y+j, c+k) for i, j, k in ways):
                    vein = scatter(a*3+y, c*5-y) > .94 and y > GROUND
                    b.cells[cell] = CRYSTAL if vein else CRAG if y > GROUND else STONE
    # Head of the shaft, on the hill.
    top = HILLTOP
    x, z = PIT[0]-MINE[0], PIT[1]-MINE[1]
    for a in (-2, 2):
        for c in (-2, 2):
            b.fill(x+a, x+a, top+1, top+5, z+c, z+c, BEAM)
    b.fill(x-2, x+2, top+6, top+6, z-2, z+2, TILE)
    b.put(x+3, top+1, z+3, LANTERN)
    return b.cells


STAIR = tuple((step-4, step, 5) for step in range(1, 5))      # to the balcony of a lighthouse on the land


def beacon(site):
    """Lighthouse on the land: a drum, a balcony at the fifth level and a lantern room."""
    b = Blueprint(site)
    for x in range(-4, 5):
        for z in range(-4, 5):
            away = math.hypot(x, z)
            if away < 4.6:
                b.put(x, 0, z, PAD)
                b.put(x, 5, z, SLATE)
            if away < 2.5:
                b.fill(x, x, 1, 12, z, z, WHITE)
                for y in range(1, 13):
                    if (y+round(math.atan2(x, z)/math.tau*6)) % 6 < 3:
                        b.put(x, y, z, SCARLET)
                b.put(x, 13, z, SLATE)
            if away < 1.6:
                b.fill(x, x, 14, 15, z, z, GLASS)
                b.put(x, 16, z, SCARLET)
    b.fill(0, 0, 14, 15, 0, 0, SLATE)
    b.put(0, 17, 0, GILT)
    return b.cells


def towers():
    b = Blueprint(TOWERS)
    paved(b, 0, 0, 5)
    house(b, -17, -9, -4, 3, 4, (-9, 0))
    for x, z in ((8, -8), (-7, 9)):
        lamp(b, x, z)
    result = b.cells
    for site in BEACONS:
        result.update(beacon(site))
    return result


WALL = -14                   # z of the wall of the shadows


def forest():
    b = Blueprint(FOREST)
    b.fill(-14, 6, 1, 6, WALL, WALL, WHITE)
    b.fill(-14, 6, 7, 7, WALL, WALL, SLATE)
    # Hedge around the cache.
    for x in range(8, 21):
        for z in range(-20, -10):
            if x in (8, 20) or z in (-20, -11):
                b.fill(x, x, 1, 3, z, z, THORN)
    house(b, -20, -13, 8, 14, 4, (-13, 11))
    lamp(b, -10, 8)
    return b.cells


def cupola():
    """Cells of the turning roof, open towards the south, each with the patch to mend it belongs to, or None."""
    for x in range(-8, 9):
        for z in range(-20, -3):
            for y in range(6, 15):
                if 7.6 <= math.sqrt(x*x+(z+12)**2+(y-5)**2) < 8.6 and not (abs(x) <= 2 and z > -13):
                    hole = 7 <= y <= 11 and abs(abs(x)-abs(z+12)) <= 2
                    yield (x, y, z), (x > 0)+2*(z > -12) if hole else None


def observatory():
    b = Blueprint(OBSERVATORY)
    level = PLATEAU
    for (x, y, z), hole in cupola():
        if hole is None:
            b.put(x, level+y, z, SLATE)
    for x in range(-8, 9):
        for z in range(-20, -3):
            away = math.hypot(x, z+12)
            if away < 8.6:
                b.put(x, level, z, PAD)
                if away > 7.4 and not (abs(x) <= 1 and z > -8):
                    b.fill(x, x, level+1, level+5, z, z, PLASTER if abs(x)+abs(z) & 3 else BEAM)
    for x, z in ((-12, 2), (12, 2), (0, 19)):
        b.fill(x, x, level+1, level+3, z, z, BEAM)
        b.put(x, level+4, z, LANTERN)
    house_at(b, 12, 19, -9, -2, level, (12, -5))
    return b.cells


def house_at(b, x0, x1, z0, z1, level, door):
    """A house on raised ground."""
    other = Blueprint((b.x, b.z))
    house(other, x0, x1, z0, z1, 4, door)
    for (x, y, z), material in other.cells.items():
        b.cells[x, y+level, z] = material


def works():
    b = Blueprint(WORKS)
    # Glass house, open to the south.
    b.fill(-16, 8, 0, 0, -21, -11, PAD)
    for x in range(-16, 9, 6):
        for z in (-21, -11):
            b.fill(x, x, 1, 6, z, z, BEAM)
    b.fill(-16, 8, 1, 5, -22, -22, PLASTER)
    b.fill(-17, 9, 7, 7, -22, -10, TILE)
    b.fill(-13, 5, 7, 7, -19, -13, GLASS)
    b.fill(5, 7, 1, 10, -20, -18, STONE)
    b.put(6, 11, -19, LANTERN)
    for x, z in ((-19, -8), (16, 2), (-16, 10)):
        lamp(b, x, z)
    # Quay of the deliveries.
    b.fill(-24, -18, 0, 0, 12, 18, BEAM)
    return b.cells


def cliff():
    b = Blueprint(CLIFF)
    paved(b, 0, 0, 7)
    # Guides of the great lift.
    x, z = ASCENT[0]-CLIFF[0], ASCENT[1]-CLIFF[1]
    for a in (-2, 2):
        b.fill(x+a, x+a, 1, SKY-GROUND, z+2, z+2, SLATE)
        for y in range(6, SKY-GROUND, 9):
            b.put(x+a, y, z+2, GILT)
    b.fill(x-2, x+2, SKY-GROUND+5, SKY-GROUND+5, z+2, z+2, SLATE)
    b.fill(x-2, x-2, SKY-GROUND, SKY-GROUND+5, z+2, z+2, SLATE)
    b.fill(x+2, x+2, SKY-GROUND, SKY-GROUND+5, z+2, z+2, SLATE)
    for a, c in ((-8, 6), (8, 6), (-8, -10), (8, -10)):
        lamp(b, a, c)
    return b.cells


ASCENT = (430,594)           # column of the great lift
FERRY = (KEEP[0]-37, KEEP[1])                # landing of the cabin of light, on the western island
QUAY = (VAULT[0]+22, VAULT[1])               # its landing beside the mechanism
SPIRE = (VAULT[0], VAULT[1]+22)              # column of the way back to the ground
DAIS = (TOWER[0], TOWER[1]+13)               # column of the lift of the last lighthouse, clear of the balcony


def isle(b, x, z, radius, level):
    """Island of rock hanging in the sky."""
    for a in range(-radius, radius+1):
        for c in range(-radius, radius+1):
            away = math.hypot(a, c)
            if away <= radius+.2:
                deep = round((radius-away)*.75+2.4*noise((x+a)/3., (z+c)/3.))
                for y in range(level-1-deep, level):
                    b.cells[b.x+x+a, y, b.z+z+c] = CRAG
                b.cells[b.x+x+a, level, b.z+z+c] = PAD if away < radius-2 else TURF


def fortress():
    b = Blueprint(KEEP)
    for x, z, radius in ISLES:
        isle(b, x, z, radius, SKY)
    up = SKY-GROUND
    # The way of the lift through the first island.
    for y in range(SKY-9, SKY+1):
        for a in range(-1, 2):
            for c in range(-1, 2):
                b.cells.pop((ASCENT[0]+a, y, ASCENT[1]+c), None)
    keep = Blueprint(KEEP)
    shell(keep, -7, 7, -14, -7, 6, STONE, SLATE)
    for x in range(-7, 8, 2):
        for z in (-14, -7):
            keep.put(x, 8, z, STONE)
    for x in (-7, 7):
        for z in (-14, -7):
            keep.fill(x-1, x+1, 1, 10, z-1, z+1, STONE)
            keep.put(x, 11, z, LANTERN)
    for x in (-4, 4):
        keep.fill(x, x, 3, 4, -7, -7, PANE)
    for cell in KEEP_DOOR:
        keep.put(*cell, SLATE)
    for x, z in ((-9, 11), (9, 11), (3, 33), (-5, 28), (33, 3), (-27, -4)):
        lamp(keep, x, z)
    for (x, y, z), material in keep.cells.items():
        b.cells[x, y+up, z] = material
    return b.cells


def mechanism():
    """Round floor of the hall of the sky, with its landings."""
    b = Blueprint(VAULT)
    isle(b, 0, 0, DISC, HIGH)
    up = HIGH-GROUND
    for x in range(-DISC, DISC+1):
        for z in range(-DISC, DISC+1):
            away = math.hypot(x, z)
            if away < DISC+.2:
                ring = round(away) in (6, 13, 20) or round(math.degrees(math.atan2(x, z))) % 30 < 3 and 6 < away < 20
                b.put(x, up, z, GILT if ring else SLATE)
    for index in range(12):
        angle = math.tau*(index+.5)/12
        x, z = round(21*math.sin(angle)), round(21*math.cos(angle))
        b.fill(x, x, up+1, up+3+3*(index % 2), z, z, WHITE)
        b.put(x, up+4+3*(index % 2), z, LANTERN)
    for x, z in (QUAY, SPIRE):
        for a in range(-1, 2):
            for c in range(-1, 2):
                b.cells[x+a, HIGH, z+c] = PAD
    return b.cells


def ring(low, high):
    """Blocks of the last lighthouse between two levels: a white tower with a red ribbon."""
    for y in range(low, high+1):
        radius = 5.4-1.2*y/34
        for x in range(-6, 7):
            for z in range(-6, 7):
                away = math.hypot(x, z)
                if away <= radius and (away > radius-1.5 or y == high):
                    band = (y+round(math.atan2(x, z)/math.tau*12)) % 12 < 6
                    window = y % 8 == 5 and (x == 0 or z == 0) and away > radius-1.2
                    yield (TOWER[0]+x, GROUND+y, TOWER[1]+z), PANE if window else SCARLET if band else WHITE


def balcony():
    """Platform at the top, its supports, and the lantern room open on every side."""
    top = SUMMIT-GROUND
    for x in range(-BALCONY, BALCONY+1):
        for z in range(-BALCONY, BALCONY+1):
            away = math.hypot(x, z)
            for level, radius in ((top, BALCONY), (top-1, 9.6), (top-2, 7.4)):
                if away <= radius+.2:
                    yield (TOWER[0]+x, GROUND+level, TOWER[1]+z), GILT if level == top and away > BALCONY-1 else SLATE if level == top else WHITE
            if away <= 5.2:
                yield (TOWER[0]+x, GROUND+top+7, TOWER[1]+z), SCARLET
            if away <= 3.6:
                yield (TOWER[0]+x, GROUND+top+8, TOWER[1]+z), SCARLET
            if away <= 1.5:
                yield (TOWER[0]+x, GROUND+top+9, TOWER[1]+z), GILT
    for x, z in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
        for y in range(1, 7):
            yield (TOWER[0]+x, SUMMIT+y, TOWER[1]+z), WHITE
    for a in range(-1, 2):               # landing of the lift
        yield (DAIS[0]+a, SUMMIT, DAIS[1]), GILT


def last():
    b = Blueprint(LAST)
    paved(b, 0, 8, 7)
    b.cells.update(ring(0, BROKEN))
    # Ruined crest.
    for cell in [cell for cell in b.cells if cell[1] > GROUND+BROKEN-3 and scatter(cell[0]*3, cell[2]*7+cell[1]) > .45]:
        del b.cells[cell]
    for x, z in ((-8, 14), (8, 14), (-12, 2), (12, 2)):
        lamp(b, x, z)
    house(b, 11, 18, -11, -5, 4, (11, -8))
    return b.cells


def structures():
    return [build() for build in (refuge, village, mine, towers, forest, observatory, works, cliff, fortress, mechanism, last)]
