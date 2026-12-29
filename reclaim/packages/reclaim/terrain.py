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
    def __init__(self, cells, cell_m, heights):
        if cells % CHUNK or len(heights) != (cells + 1) ** 2:
            raise ValueError("The relief needs whole chunks and one height per corner")
        self.cells, self.cell_m = cells, cell_m
        self.size_m = cells * cell_m
        self.side = cells + 1
        self.heights = array("f", heights)
        self.light = {}         # by corner, filled by light.py and emptied here
        self.dirty = set(self.chunks())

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
        return sum(w * sum(a * self.corner(i + n - 1, j + m - 1) for n, a in enumerate(across))
                   for m, w in enumerate(weights(v - j)))

    def slope(self, cell):
        """Mean slope of a cell, in metres per metre."""
        i, j = cell
        a, b = self.corner(i, j), self.corner(i + 1, j)
        c, d = self.corner(i, j + 1), self.corner(i + 1, j + 1)
        return math.hypot(b + d - a - c, c + d - a - b) / (2 * self.cell_m)


# Quarry of the prototype, in metres
PIT = (76., 74.)
BENCHES = ((15., 5.), (30., 5.), (46., 5.))         # distance from the pit, height of the wall
FLOOR = 2.
CAMP = (24., 24.)
CAMP_RADIUS = 13.
ROAD = ((24., 12., 24.), (46., 12., 26.), (62., 7., 42.), (70., 2.5, 62.))
ROAD_HALF_WIDTH = 3.5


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


def road(x, z):
    """Distance to the access road, and height of its nearest point."""
    best = math.inf, 0.
    for (ax, ay, az), (bx, by, bz) in zip(ROAD, ROAD[1:]):
        dx, dz = bx - ax, bz - az
        t = min(1., max(0., ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        best = min(best, (math.hypot(x - ax - t * dx, z - az - t * dz), ay + t * (by - ay)))
    return best


def quarry(cells, cell_m, seed):
    """Abandoned quarry: a pit with benches, a camp platform in the south-west and the road between them."""
    rough = noise(seed)
    heights = array("f")
    for j in range(cells + 1):
        for i in range(cells + 1):
            x, z = i * cell_m, j * cell_m
            away = math.hypot(x - PIT[0], (z - PIT[1]) * 1.15) + 6 * rough(x / 17, z / 17) + 2.6 * rough(x / 6, z / 6 + 30)
            y = FLOOR - 2 * (1 - smooth(0, 13, away))
            for start, wall in BENCHES:
                y += wall * smooth(start, start + 4.4, away)
            y += .35 * rough(x / 5 + 9, z / 5) + 1.8 * rough(x / 26, z / 26 + 7) * smooth(50, 66, away)
            camp = 1 - smooth(CAMP_RADIUS, CAMP_RADIUS + 6, math.hypot(x - CAMP[0], z - CAMP[1]))
            y += (ROAD[0][1] - y) * camp
            distance, level = road(x, z)
            y += (level - y) * (1 - smooth(ROAD_HALF_WIDTH, ROAD_HALF_WIDTH + 5, distance))
            heights.append(y)
    return Terrain(cells, cell_m, heights)
