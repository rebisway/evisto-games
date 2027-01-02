"""Relief of a map: heights in metres at the corners of the cells, joined by a smooth surface."""
from array import array
import math
from random import Random

CHUNK = 16      # cells along the side of a chunk
SUN = (-.739, .553, .385)       # towards the sun, length 1
# How far a corner changes the light around, in cells: (x before, x after, z before, z after).
# The sky reaches 6 cells on every side, the shadow of the sun SHADOW cells away from it.
SHADOW = 14
SUN_FLAT = math.hypot(SUN[0], SUN[2])
SUN_WAY = SUN[0] / SUN_FLAT, SUN[2] / SUN_FLAT
REACH = tuple(max(6, math.ceil(way * SHADOW)) for way in (SUN_WAY[0], -SUN_WAY[0], SUN_WAY[1], -SUN_WAY[1]))


def smooth(low, high, value):
    t = min(1., max(0., (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def weights(t):
    """Catmull-Rom weights of four corners in a row, `t` being between the second and the third."""
    return (((2 - t) * t - 1) * t / 2, ((3 * t - 5) * t * t + 2) / 2,
            ((4 - 3 * t) * t + 1) * t / 2, (t - 1) * t * t / 2)


def slopes(t):
    """Derivatives of these weights."""
    return ((4 - 3 * t) * t - 1) / 2, (9 * t - 10) * t / 2, ((8 - 9 * t) * t + 1) / 2, (3 * t - 2) * t / 2


class Terrain:
    def __init__(self, cells, cell_m, heights, bare=None, wild=None):
        if cells % CHUNK or len(heights) != (cells + 1) ** 2:
            raise ValueError("The relief needs whole chunks and one height per corner")
        self.cells, self.cell_m = cells, cell_m
        self.size_m = cells * cell_m
        self.side = cells + 1
        self.heights = array("f", heights)
        self.bare = bare or array("f", bytes(4 * len(self.heights)))     # by corner: -1 living ground, 0 desert, 1 dug ground
        self.wild = wild or (lambda x, z: self.height(x, z))             # height of the ground around the map
        self.lowest, self.highest = min(self.heights), max(self.heights)
        self.light = {}         # by corner, filled by light.py and emptied here
        self.dirty = set(self.chunks())
        self.moved = set()      # corners which are not where they were at first
        self.canopy = None      # what shades the ground, see plants.py
        self.cast = False       # the picture has true shadows: that of the canopy is not worked out in the meshes
        self.water = -math.inf  # altitude of the pond, see pond.py
        self.flowing = False    # the stream runs out of the pond, see lake.py
        self.basins = []        # hollows dug by the inhabitants, see basins.py
        self.version = 0        # grows with every change of the heights

    def chunks(self):
        count = self.cells // CHUNK
        return [(x, z) for z in range(count) for x in range(count)]

    def corner(self, i, j):
        """Height of a corner; outside the map, that of the nearest one."""
        return self.heights[min(self.cells, max(0, j)) * self.side + min(self.cells, max(0, i))]

    def raise_corner(self, i, j, delta):
        """Move a corner. Away from the borders, this moves delta * cell area of ground."""
        if not (0 <= i <= self.cells and 0 <= j <= self.cells):
            raise ValueError("Corner outside the map")
        self.heights[j * self.side + i] += delta
        self.moved.add((i, j))
        self.version += 1
        level = self.heights[j * self.side + i]
        self.lowest, self.highest = min(self.lowest, level), max(self.highest, level)
        x0, x1 = max(0, i - REACH[0]), min(self.cells, i + REACH[1])
        z0, z1 = max(0, j - REACH[2]), min(self.cells, j + REACH[3])
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.light.pop((x, z), None)
        last = self.cells // CHUNK - 1
        for z in range(max(0, (z0 - 1) // CHUNK), min(last, z1 // CHUNK) + 1):
            for x in range(max(0, (x0 - 1) // CHUNK), min(last, x1 // CHUNK) + 1):
                self.dirty.add((x, z))

    def cell(self, x, z):
        """Cell of a point in metres, the border belonging to the last cell; None outside."""
        if not (0 <= x <= self.size_m and 0 <= z <= self.size_m):
            return None
        return min(self.cells - 1, int(x / self.cell_m)), min(self.cells - 1, int(z / self.cell_m))

    def height(self, x, z):
        """Height of the surface at a point in metres."""
        u = min(self.cells, max(0., x / self.cell_m))
        v = min(self.cells, max(0., z / self.cell_m))
        i, j = min(self.cells - 1, int(u)), min(self.cells - 1, int(v))
        across = weights(u - i)
        if 0 < i < self.cells - 1 and 0 < j < self.cells - 1:      # called very often: the same as below, written out
            a, b, c, d = across
            k, l, m, n = weights(v - j)
            heights, side, at = self.heights, self.side, (j - 1) * self.side + i - 1
            p, q, r = at + side, at + 2 * side, at + 3 * side
            return (k * (a * heights[at] + b * heights[at + 1] + c * heights[at + 2] + d * heights[at + 3])
                    + l * (a * heights[p] + b * heights[p + 1] + c * heights[p + 2] + d * heights[p + 3])
                    + m * (a * heights[q] + b * heights[q + 1] + c * heights[q + 2] + d * heights[q + 3])
                    + n * (a * heights[r] + b * heights[r + 1] + c * heights[r + 2] + d * heights[r + 3]))
        return sum(w * sum(a * self.corner(i + n - 1, j + m - 1) for n, a in enumerate(across))
                   for m, w in enumerate(weights(v - j)))

    def ground(self, x, z):
        """Height at a point of the map or of the country around."""
        return self.height(x, z) if self.cell(x, z) else self.wild(x, z)

    def soil(self, i, j):
        """Ground of a corner: from -1, alive, to 0, desert, and 1, dug."""
        return self.bare[min(self.cells, max(0, j)) * self.side + min(self.cells, max(0, i))]

    def alive(self, x, z):
        """How much the ground lives at a point in metres, from 0 to 1."""
        u, v = x / self.cell_m, z / self.cell_m
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return max(0., -((self.soil(i, j) * (1 - u) + self.soil(i + 1, j) * u) * (1 - v)
                         + (self.soil(i, j + 1) * (1 - u) + self.soil(i + 1, j + 1) * u) * v))

    def slope(self, cell):
        """Mean slope of a cell, in metres per metre."""
        i, j = cell
        a, b = self.corner(i, j), self.corner(i + 1, j)
        c, d = self.corner(i, j + 1), self.corner(i + 1, j + 1)
        return math.hypot(b + d - a - c, c + d - a - b) / (2 * self.cell_m)


# The forgotten quarry, in metres. Two pits, a deep one in the west and a wide one in the east, with spurs left between them
PIT = (190., 290.)
HIGH, LOW = 36., 22.        # mean altitude of the ground around, in the west and in the east
FLOORS = 2., 10.            # of the two pits
RIM = ((118., 165.), (190., 118.), (262., 108.), (292., 180.), (345., 112.), (430., 92.), (482., 150.), (470., 250.),
       (430., 300.), (442., 372.), (392., 440.), (318., 452.), (288., 350.), (262., 430.), (180., 458.), (108., 400.), (92., 330.), (120., 270.))
WALLS = ((0., 7.), (17., 8.), (34., 8.), (52., 8.))     # distance from the rim, share of the depth
# x, z, radius, level, bare ground: camp, workshop, old loader, future homes
PLATFORMS = ((62., 92., 22., 35.5, 1.), (440., 118., 17., 19., 1.), (395., 335., 12., 14.2, 1.), (40., 300., 24., 36., 0.))
# x, level, z of the points of each road: from the camp down to the deep pit, to the workshop, to the loader, and between the pits
ROADS = (((62., 35.5, 92.), (112., 35., 160.), (131., 28., 230.), (137., 19.5, 300.), (146., 11., 375.), (188., 6.5, 405.), (205., 2.5, 345.)),
         ((62., 35.5, 92.), (180., 36., 96.), (300., 31.5, 98.), (345., 28., 92.), (395., 24.5, 88.), (440., 19., 118.)),
         ((440., 19., 118.), (456., 17., 180.), (440., 14.5, 250.), (405., 14.2, 290.), (395., 14.2, 335.)),
         ((405., 14.2, 290.), (370., 12., 250.), (345., 10., 218.), (300., 7.5, 250.), (240., 2.5, 290.)))
ROAD_HALF_WIDTH = 3.5
VERGE = 6.                  # metres between the edge of a road and the ground left as it was


def noise(seed):
    """Smooth random values between -1 and 1 over the plane, one knot per unit."""
    side = 64
    rng = Random(seed)
    knots = [rng.uniform(-1, 1) for _ in range(side * side)]

    def value(x, z):
        i, j = math.floor(x), math.floor(z)
        u, v = smooth(0, 1, x - i), smooth(0, 1, z - j)

        def knot(a, b):
            return knots[(j + b) % side * side + (i + a) % side]
        return ((knot(0, 0) * (1 - u) + knot(1, 0) * u) * (1 - v)
                + (knot(0, 1) * (1 - u) + knot(1, 1) * u) * v)
    return value


def inside(cells, cell_m):
    """Distance from the rim at every corner, below 0 outside, worked out every STEP cells and joined."""
    STEP = 4
    sides = [(ax, az, bx - ax, bz - az, (bx - ax) ** 2 + (bz - az) ** 2) for (ax, az), (bx, bz) in zip(RIM, RIM[1:] + RIM[:1])]

    def distance(x, z):
        best, within = math.inf, False
        for ax, az, dx, dz, length in sides:
            u, v = x - ax, z - az
            t = min(1., max(0., (u * dx + v * dz) / length))
            best = min(best, (u - t * dx) ** 2 + (v - t * dz) ** 2)
            if (v < 0) != (v < dz) and u < v * dx / dz:
                within = not within
        return math.sqrt(best) * (1 if within else -1)

    count = cells // STEP + 2
    knots = [[distance(i * STEP * cell_m, j * STEP * cell_m) for i in range(count)] for j in range(count)]

    def value(i, j):
        a, b = i // STEP, j // STEP
        u, v = i % STEP / STEP, j % STEP / STEP
        return ((knots[b][a] * (1 - u) + knots[b][a + 1] * u) * (1 - v)
                + (knots[b + 1][a] * (1 - u) + knots[b + 1][a + 1] * u) * v)
    return value


def roads(cells, cell_m):
    """{corner: (distance to the nearest road, height of its nearest point)}, near the roads only."""
    near = {}
    reach = ROAD_HALF_WIDTH + VERGE
    for points in ROADS:
        for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
            dx, dz = bx - ax, bz - az
            length = dx * dx + dz * dz
            for j in range(max(0, int((min(az, bz) - reach) / cell_m)), min(cells, int((max(az, bz) + reach) / cell_m) + 1) + 1):
                for i in range(max(0, int((min(ax, bx) - reach) / cell_m)), min(cells, int((max(ax, bx) + reach) / cell_m) + 1) + 1):
                    x, z = i * cell_m - ax, j * cell_m - az
                    t = min(1., max(0., (x * dx + z * dz) / length))
                    away = math.hypot(x - t * dx, z - t * dz)
                    if away < reach and away < near.get((i, j), (reach,))[0]:
                        near[i, j] = away, ay + t * (by - ay)
    return near


def plateau(x, z):
    """Mean altitude of the ground around: the country goes down to the east, and a hill rises across the quarry from the camp."""
    return HIGH - (HIGH - LOW) * smooth(200, 470, x) + hill(x, z)


def hill(x, z):
    """Height of the hill the quarry cuts into, whose foot leaves the workshop and the roads alone."""
    x, z = x - PLATFORMS[0][0], z - PLATFORMS[0][1]
    away, aside = .6 * x + .8 * z, .8 * x - .6 * z          # from the camp
    foot = 15 * math.sin(aside / 47) + 8 * math.sin(aside / 19 + 2)
    crest = 84 + 12 * math.sin(aside / 75 + 1) + 5 * math.sin(aside / 27 + away / 40)
    return crest * smooth(335, 630, away + foot) * (1 - smooth(780, 1300, away)) * (1 - smooth(190, 560, abs(aside - 60)))


def country(size_m, seed):
    """Height of the ground nobody dug: gentle inside the map, then hills towards the horizon."""
    rough = noise(seed)

    def height(x, z):
        away = math.hypot(max(0., -x, x - size_m), max(0., -z, z - size_m))
        y = plateau(x, z) + 3 * rough(x / 80, z / 80 + 7) + 1.4 * rough(x / 28, z / 28 + 7)
        if away > 60:
            hills = 42 * (rough(x / 610 + 5, z / 610) + .45) + 17 * rough(x / 240, z / 240 + 21)
            y += smooth(60, 1100, away) * hills + 150 * smooth(1200, 3800, away) * (.55 + rough(x / 900, z / 900 + 3))
        return y
    return height


def quarry(cells, cell_m, seed):
    """Abandoned quarry: benches, steep in the west, wide and fallen down in the east, a hill behind, platforms and roads, and a dry hollow."""
    from .pond import shape
    rough = noise(seed + 1)
    wild = country(cells * cell_m, seed)
    near, depth = roads(cells, cell_m), inside(cells, cell_m)
    heights, bare = array("f"), array("f")
    for j in range(cells + 1):
        z = j * cell_m
        for i in range(cells + 1):
            x = i * cell_m
            y, dug, deep = wild(x, z), 0., depth(i, j)
            if deep > -32:
                deep += 11 * rough(x / 70, z / 70) + 4.5 * rough(x / 21, z / 21) + 2 * rough(x / 6, z / 6 + 30)
                level = plateau(x, z)
                y += (level - y) * smooth(-30, 0, deep)
                dug = smooth(-3, 1.5, deep)
                east = smooth(270, 330, x)
                fallen = 5 + (14 + 22 * east) * max(0., rough(x / 34 + 11, z / 34) - .25)
                spread = 1 + .35 * east + .3 * rough(x / 60 + 20, z / 60)
                # the eastern pit has one bench less
                shares = [share * (1 - east) if n == 3 else share for n, (_, share) in enumerate(WALLS)]
                high = (level - FLOORS[0] - (FLOORS[1] - FLOORS[0]) * east) / sum(shares)
                for share, (start, _) in zip(shares, WALLS):
                    y -= high * share * smooth(start * spread, start * spread + fallen, deep)
                y += dug * (.35 * rough(x / 5 + 9, z / 5) + .8 * rough(x / 17, z / 17 + 40))
            for px, pz, radius, level, ground in PLATFORMS:
                if abs(x - px) < radius + 12 and abs(z - pz) < radius + 12:
                    part = 1 - smooth(radius, radius + 12, math.hypot(x - px, z - pz))
                    y += (level - y) * part
                    dug = max(dug, ground * smooth(.2, .9, part))
            if (i, j) in near:
                distance, level = near[i, j]
                y += (level - y) * (1 - smooth(ROAD_HALF_WIDTH, ROAD_HALF_WIDTH + VERGE, distance))
                dug = max(dug, 1 - smooth(ROAD_HALF_WIDTH, ROAD_HALF_WIDTH + 2.5, distance))
            y, dug = shape(x, z, y, dug, rough)
            heights.append(y)
            bare.append(dug)
    return Terrain(cells, cell_m, heights, bare, wild)
