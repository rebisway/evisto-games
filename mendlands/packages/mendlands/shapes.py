"""Tools to build the models: boxes, lofted solids, bars and thin sheets.
The uv of a vertex holds its paint, its tone, and its place on the face: the shader draws the matter from them."""
from array import array
import math
from random import Random

THING = "#404040"           # colour which tells the shader that a mesh is painted this way
PLAIN, WOOD, METAL, CLOTH, PLASTIC, SKIN = range(6)
# paint: red, green, blue, matter
PAINTS = {
    "wood": (.62, .48, .33, WOOD), "old_wood": (.55, .50, .43, WOOD), "dark_wood": (.38, .29, .21, WOOD), "bark": (.36, .29, .23, WOOD),
    "steel": (.55, .57, .58, METAL), "rust": (.42, .27, .19, METAL), "tin": (.64, .66, .65, METAL), "soot": (.17, .16, .15, PLAIN),
    "canvas": (.68, .63, .49, CLOTH), "awning": (.34, .45, .43, CLOTH), "blanket": (.42, .30, .27, CLOTH), "burlap": (.63, .55, .40, CLOTH),
    "rope": (.62, .54, .40, PLAIN), "stone": (.52, .50, .47, PLAIN), "glass": (.18, .24, .27, PLASTIC), "bag": (.17, .19, .20, PLASTIC),
    "carton": (.66, .52, .37, PLAIN), "tape": (.74, .63, .44, PLASTIC), "bottle": (.38, .55, .47, PLASTIC), "can": (.63, .26, .21, METAL),
    "blue": (.22, .38, .48, PLASTIC), "skin1": (.72, .52, .40, SKIN), "skin2": (.80, .61, .49, SKIN), "skin3": (.50, .34, .25, SKIN),
    "eye": (.10, .08, .07, PLASTIC), "lips": (.60, .36, .30, SKIN), "brown_hair": (.22, .15, .11, PLAIN), "fair_hair": (.50, .37, .23, PLAIN),
    "black_hair": (.09, .08, .08, PLAIN), "leather": (.29, .21, .16, PLAIN), "sole": (.13, .12, .11, PLAIN), "denim": (.27, .34, .44, CLOTH),
    "khaki": (.47, .42, .32, CLOTH), "grey": (.32, .32, .34, CLOTH), "ochre": (.68, .42, .20, CLOTH), "sky": (.27, .42, .50, CLOTH),
    "olive": (.42, .48, .29, CLOTH), "shirt": (.76, .73, .65, CLOTH), "straw": (.74, .65, .44, CLOTH), "yellow": (.80, .60, .16, PLASTIC),
    "concrete": (.60, .58, .54, PLAIN), "gravel": (.63, .59, .52, PLAIN), "yellow_paint": (.74, .55, .17, METAL), "green_paint": (.33, .43, .37, METAL),
    "fire": (1., .60, .16, PLAIN), "ember": (1., .82, .38, PLAIN), "gold": (1., .72, .25, PLAIN), "white": (1., 1., 1., PLAIN),
    "soil": (.25, .18, .12, PLAIN), "leaf": (.30, .47, .16, PLAIN), "cabbage": (.47, .60, .36, PLAIN), "carrot": (.86, .42, .11, PLAIN),
    "fur": (.52, .43, .33, PLAIN), "white_fur": (.86, .84, .78, PLAIN), "pink": (.70, .50, .44, PLAIN), "deer": (.56, .37, .22, PLAIN),
    "feather": (.34, .27, .21, PLAIN), "breast": (.74, .62, .46, PLAIN), "butter": (.90, .80, .34, PLAIN), "frog": (.36, .50, .20, PLAIN),
    "oil": (.12, .10, .08, PLAIN), "mud": (.44, .37, .28, PLAIN), "red_cloth": (.66, .25, .19, CLOTH),
    "fox": (.55, .30, .16, PLAIN), "blue_paint": (.30, .40, .47, METAL), "brick": (.50, .30, .23, PLAIN), "russet": (.44, .27, .16, PLAIN), "sand_coat": (.70, .54, .35, PLAIN), "goat_coat": (.50, .41, .31, PLAIN),
    "pale_coat": (.66, .60, .50, PLAIN), "jay_blue": (.16, .42, .66, PLAIN), "teal": (.08, .36, .50, PLAIN), "magpie": (.30, .28, .27, PLAIN)}
NUMBERS = {name: n for n, name in enumerate(PAINTS)}
TONES = 16                  # tones of a paint, from 0.6 to 1.35 times its colour
ROUND = 16                  # added to the tone of a surface without edges


def turned(at, turn):
    """Function which turns a point by yaw, pitch and roll, then moves it."""
    yaw, pitch, roll = turn
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)

    def place(p):
        x, y, z = p
        x, y = x * cr - y * sr, x * sr + y * cr
        y, z = y * cp - z * sp, y * sp + z * cp
        return at[0] + x * cy + z * sy, at[1] + y, at[2] + z * cy - x * sy
    return place


def across(u, v):
    """Unit vector square to two others."""
    n = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
    length = math.sqrt(sum(w * w for w in n)) or 1.
    return tuple(w / length for w in n)


def between(a, b):
    return tuple(q - p for p, q in zip(a, b))


class Shape:
    finest = 0.         # metres: what is thinner is left out, and the curves have no smaller steps, see simpler()

    def __init__(self):
        self.vertices = array("f")
        self.parts = []         # where each solid or sheet begins in the vertices

    def add(self, point, normal, paint, tone, s, t):
        self.vertices.extend((*point, *normal, NUMBERS[paint] + .02 + .96 * s, tone + .02 + .96 * t))

    def face(self, points, paint, tone=1.):
        """Flat polygon, its corners in order around. Its matter runs along the longer of its first two sides."""
        normal = across(between(*points[:2]), between(points[0], points[2]))
        swap = math.dist(*points[:2]) > math.dist(*points[1:3])
        places = ((0, 0), (0, 1), (1, 1), (1, 0)) if swap else ((0, 0), (1, 0), (1, 1), (0, 1))
        tone = level(tone)
        for k in range(1, len(points) - 1):
            for corner in (0, k, k + 1):
                self.add(points[corner], normal, paint, tone, *places[corner % 4])

    def box(self, at, size, paint, turn=(0., 0., 0.), tone=1., narrow=1.):
        """Box around a point, turned by yaw, pitch and roll; `narrow` is the size of its top."""
        if sorted(size)[1] < self.finest:
            return self
        place = turned(at, turn)
        self.parts.append(len(self.vertices))
        x, y, z = (v / 2 for v in size)
        low = [place(p) for p in ((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z))]
        x, z = x * narrow, z * narrow
        top = [place(p) for p in ((-x, y, -z), (x, y, -z), (x, y, z), (-x, y, z))]
        self.face(top[::-1], paint, tone)
        self.face(low, paint, tone * .85)
        for k in range(4):
            m = (k + 1) % 4
            self.face((low[k], top[k], top[m], low[m]), paint, tone)
        return self

    def loft(self, at, rings, paint, turn=(0., 0., 0.), sides=14, tone=1., square=1., rough=0., pleats=0., seed=1, ends=True):
        """Smooth solid through ovals: (height, half width, half depth, shift in x, shift in z), the last two 0 when left out.
        `square` below 1 makes them squarer, `rough` dents them, `pleats` folds them, the most at the ends;
        without `ends` it is left open."""
        if self.finest:
            widest = 2 * max(max(ring[1:3]) for ring in rings)
            if widest < self.finest:
                return self
            sides = min(sides, max(5, round(math.pi * widest / (3 * self.finest))))
        self.parts.append(len(self.vertices))
        place, rng = turned(at, turn), Random(seed)
        count, points = len(rings), []
        for n, ring in enumerate(rings):
            y, wide, deep, dx, dz = (*ring, 0, 0)[:5]
            row = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                s, c = (math.copysign(abs(v) ** square, v) for v in (math.sin(a), math.cos(a)))
                r = 1 + rng.uniform(-rough, rough) + pleats * (k % 2 - .5) * (.3 + abs(2 * n / (count - 1) - 1))
                row.append(place((dx + wide * r * s, y, dz + deep * r * c)))
            points.append(row)
        marks = [0.]
        for a, b in zip(rings, rings[1:]):
            marks.append(marks[-1] + math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-9)
        tone = level(tone) + ROUND
        normals = [[across(between(points[n][k - 1], points[n][(k + 1) % sides]),
                           between(points[max(0, n - 1)][k], points[min(count - 1, n + 1)][k])) for k in range(sides)] for n in range(count)]
        # outwards, whatever the order of the rings
        middle = place((*(rings[count // 2][3:4] or (0,)), rings[count // 2][0], *(rings[count // 2][4:5] or (0,))))
        out = sum(sum(v * w for v, w in zip(normals[count // 2][k], between(middle, points[count // 2][k]))) for k in range(sides))
        if out < 0:
            normals = [[tuple(-v for v in n) for n in row] for row in normals]
        for n in range(count - 1):
            for k in range(sides):
                m = (k + 1) % sides
                for j, i, side in ((n, k, k), (n, m, k + 1), (n + 1, m, k + 1), (n, k, k), (n + 1, m, k + 1), (n + 1, k, k)):
                    self.add(points[j][i], normals[j][i], paint, tone, abs(2 * side / sides - 1), marks[j] / marks[-1])
        if not ends:
            return self
        axis = across(between(points[0][0], points[0][sides // 4]), between(points[0][0], points[0][sides // 2]))
        for row, near in ((points[0], points[1]), (points[-1], points[-2])):
            way = axis if sum(v * w for v, w in zip(axis, between(near[0], row[0]))) > 0 else tuple(-v for v in axis)
            for k in range(1, sides - 1):
                for i in (0, k, k + 1):
                    self.add(row[i], way, paint, tone, .5, .5)
        return self

    def turned(self, at, profile, paint, turn=(0., 0., 0.), sides=16, **more):
        """Solid turned around its axis: `profile` lists (radius, height) from the bottom."""
        return self.loft(at, [(y, r, r) for r, y in profile], paint, turn, sides, **more)

    def bar(self, a, b, radius, paint, sides=8, tone=1., end=None):
        """Round bar between two points, `end` being the radius of the second one."""
        d = between(a, b)
        long = math.sqrt(sum(v * v for v in d))
        turn = math.atan2(d[0], d[2]), math.acos(d[1] / long), 0.
        end = radius if end is None else end
        return self.loft(a, ((0, radius, radius), (long, end, end)), paint, turn, sides, tone)

    def beam(self, a, b, thick, paint, tone=1.):
        """Square bar between two points."""
        d = between(a, b)
        long = math.sqrt(sum(v * v for v in d))
        middle = tuple((p + q) / 2 for p, q in zip(a, b))
        return self.box(middle, (thick, thick, long), paint, (math.atan2(d[0], d[2]), -math.asin(d[1] / long), 0.), tone)

    def sheet(self, surface, columns, rows, paint, tone=1., thick=.008, inner=.75):
        """Thin sheet with two faces: `surface(u, v)` gives the point for u and v from 0 to 1."""
        if self.finest:
            columns = self.fewer(columns, [surface(i / columns, .5) for i in range(columns + 1)])
            rows = self.fewer(rows, [surface(.5, j / rows) for j in range(rows + 1)])
        grid = [[surface(i / columns, j / rows) for i in range(columns + 1)] for j in range(rows + 1)]
        self.parts.append(len(self.vertices))
        normals = [[across(between(grid[max(0, j - 1)][i], grid[min(rows, j + 1)][i]),
                           between(grid[j][max(0, i - 1)], grid[j][min(columns, i + 1)])) for i in range(columns + 1)] for j in range(rows + 1)]
        for side in (0, 1):
            shade = level(tone * (inner if side else 1.))
            for j in range(rows):
                for i in range(columns):
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)):
                        point, normal = grid[j + b][i + a], normals[j + b][i + a]
                        if side:
                            point = tuple(p - thick * n for p, n in zip(point, normal))
                            normal = tuple(-n for n in normal)
                        self.add(point, normal, paint, shade, (i + a) / columns, (j + b) / rows)
        return self


    def fewer(self, count, line):
        """Steps enough for a line of a sheet: half as many while they stay too small to see."""
        step = sum(math.dist(a, b) for a, b in zip(line, line[1:])) / count
        while count > 3 and count % 2 == 0 and step < 3 * self.finest:
            count, step = count // 2, 2 * step
        return count


def simpler(make, finest, *values):
    """The same model for the eye far away, without what is smaller than `finest` metres."""
    Shape.finest = finest
    try:
        return make(*values)
    finally:
        Shape.finest = 0.


SMALL = .6          # metres: size of the parts which go first when a model is taken apart


def lowest(shape, share):
    """The vertices of what is left of a model when it is taken apart from its top: a share of its parts, without the small ones."""
    if share >= 1:
        return shape.vertices
    marks = sorted({0, *shape.parts, len(shape.vertices)})
    parts = [shape.vertices[a:b] for a, b in zip(marks, marks[1:])]
    parts = [part for part in parts if max(max(part[k::8]) - min(part[k::8]) for k in range(3)) > SMALL] or parts
    order = sorted(range(len(parts)), key=lambda n: sum(parts[n][1::8]) / (len(parts[n]) // 8))
    left = array("f")
    for n in sorted(order[:max(1, math.ceil(share * len(parts)))]):
        left.extend(parts[n])
    return left


def level(tone):
    return min(TONES - 1, max(0, round((tone - .6) / .05)))


def wavy(corner, along, side, up, waves, height, bend=lambda u, v: 0.):
    """Surface of a corrugated sheet from a corner, its waves following each other along `side`."""
    def surface(u, v):
        rise = height * math.sin(2 * math.pi * waves * u) + bend(u, v)
        return tuple(c + a * v + s * u + n * rise for c, a, s, n in zip(corner, along, side, up))
    return surface


def pointer():
    """Pointed mark which floats above somebody."""
    return Shape().turned((0, 0, 0), ((.01, 0), (.5, .8), (.01, 1.1)), "white", sides=6)


def ring(inner=.9):
    """Flat ring on the ground around what is chosen."""
    shape = Shape()
    for n in range(32):
        a, b = (2 * math.pi * k / 32 for k in (n, n + 1))
        shape.face(((inner * math.sin(a), 0, inner * math.cos(a)), (inner * math.sin(b), 0, inner * math.cos(b)),
                    (math.sin(b), 0, math.cos(b)), (math.sin(a), 0, math.cos(a))), "gold")
    return shape
