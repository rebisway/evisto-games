"""Models of the plants: leaves, blades and petals of a few triangles each.
uv.x holds the matter and its variation, uv.y how open to the light the place is; for the leaves of the trees, the part of
the sky, in fifteenths, then the part of the sun after the point. See shader_nature.py.
The makers are generators, for the work to be shared between frames: they yield None, then the vertices and the indices."""
from array import array
import math
from random import Random

from .terrain import SUN

(OAK, BIRCH, PINE, BUSH, GRASS, REED, PURPLE, WHITE, YELLOW, PINK, BARK, WHITE_BARK, RED_BARK, PAD, HEAD, STONE, STRAW,
 SILVER, CYPRESS, WILLOW, ACACIA, LARCH, PALE_BARK, GOLD, POPPY, ORANGE, BLUE) = range(27)
PAUSE = 64                  # leaves made between two yields
# for each fineness, from the nearest: leaves of a tree, against the 1st, and their size
LEAVES = (1., 1.), (.21, 2.05), (.115, 2.65), (.043, 4.15), (.016, 6.4)
TWIG = 8, 4, 2, 2, 1            # leaves of a twig


def unit(v):
    long = math.sqrt(sum(w * w for w in v)) or 1.
    return tuple(w / long for w in v)


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def plus(a, b, k=1.):
    return a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2]


def anywhere(rng):
    """A direction at random."""
    y, turn = rng.uniform(-1, 1), rng.uniform(0, math.tau)
    flat = math.sqrt(1 - y * y)
    return flat * math.cos(turn), y, flat * math.sin(turn)


class Foliage:
    def __init__(self):
        self.vertices, self.indices = array("f"), array("I")

    def point(self, at, normal, matter, vary, light):
        self.vertices.extend((*at, *normal, matter + min(.98, max(.01, vary)), min(15.98, max(0., light))))
        return len(self.vertices) // 8 - 1

    def leaf(self, at, along, wide, normal, matter, vary, light, fold=.0, base=.85):
        """Four corners: base, sides and tip."""
        a = self.point(plus(at, along, -1), normal, matter, vary, light * base)
        b = self.point(plus(plus(at, wide), normal, fold), normal, matter, vary, light)
        c = self.point(plus(at, along), normal, matter, vary, light)
        d = self.point(plus(plus(at, wide, -1), normal, fold), normal, matter, vary, light)
        self.indices.extend((a, b, c, a, c, d))

    def blade(self, root, way, tall, bend, wide, steps, matter, vary, low=.15):
        """Blade of grass which bends towards `way`."""
        side = -way[2] * wide, 0., way[0] * wide
        normal = unit((.35 * way[0], 1., .35 * way[2]))
        before = None
        for k in range(steps + 1):
            t = k / steps
            middle = root[0] + way[0] * bend * t * t, root[1] + tall * (t - .25 * bend * t * t), root[2] + way[2] * bend * t * t
            light = low + (1 - low) * t
            if k == steps:
                tip = self.point(middle, normal, matter, vary, light)
                self.indices.extend((*before, tip))
                return
            now = (self.point(plus(middle, side, 1 - .6 * t), normal, matter, vary, light),
                   self.point(plus(middle, side, .6 * t - 1), normal, matter, vary, light))
            if before:
                self.indices.extend((before[0], before[1], now[0], now[0], before[1], now[1]))
            before = now

    def branch(self, points, radii, matter, sides):
        """Round wood through points."""
        rows = []
        for n, (at, radius) in enumerate(zip(points, radii)):
            along = unit(plus(points[min(n + 1, len(points) - 1)], points[max(0, n - 1)], -1))
            u = unit(cross(along, (0., .1, 1.)))
            v = cross(along, u)
            row = []
            for k in range(sides + 1):
                c, s = math.cos(math.tau * k / sides), math.sin(math.tau * k / sides)
                out = tuple(c * p + s * q for p, q in zip(u, v))
                row.append(self.point(plus(at, out, radius), out, matter, k / sides, .62))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for k in range(sides):
                self.indices.extend((a[k], b[k], a[k + 1], a[k + 1], b[k], b[k + 1]))

    def done(self):
        return self.vertices, self.indices


def through(puffs, dense, at, way):
    """Part of the light coming from `way` which gets to a place inside the crown."""
    ax, ay, az = at
    wx, wy, wz = way
    crossed = 0.
    for x, y, z, radius in puffs:
        x, y, z = x - ax, y - ay, z - az
        along = x * wx + y * wy + z * wz
        left = radius * radius - (x * x + y * y + z * z - along * along)
        if left > 0:
            half = math.sqrt(left)
            if along + half > 0:
                crossed += along + half - max(0., along - half)
    return math.exp(-dense * crossed)


def leafy(made, rng, puffs, count, size, matter, fine, thin=.55, droop=0., needles=False):
    """Twigs of a few leaves around the ends of the branches, each with its own part of the sun and of the sky.
    The shade is worked out for a tree which is not turned, see plants.grow."""
    share, bigger = LEAVES[fine]
    each = TWIG[fine]
    twigs, size = max(12, int(count * share / each)), size * bigger
    whole = sum(r * r for *_, r in puffs)
    middle = tuple(sum(p[k] * p[3] ** 2 for p in puffs) / whole for k in range(3))
    far = max(math.dist(p[:3], middle) + p[3] for p in puffs)
    chances = [r * r for *_, r in puffs]
    dense, span = 2. / far, size * (.35 if needles else .60) * each
    for n in range(twigs):
        if n % (PAUSE // each) == 0:
            yield None
        for left in range(3, -1, -1):
            x, y, z, radius = rng.choices(puffs, chances)[0]
            out = anywhere(rng)
            if out[1] < -.35 and rng.random() < .6 and left:          # the last try is taken as it is
                continue
            reach = radius * rng.uniform(.55, 1.12)
            at = x + out[0] * reach, y + .82 * out[1] * reach, z + out[2] * reach
            if not any(math.dist(at, p[:3]) < .50 * p[3] for p in puffs):
                break
        from_middle = tuple((a - b) / far for a, b in zip(at, middle))
        crown = unit((.7 * out[0] + .7 * from_middle[0], .7 * out[1] + .7 * from_middle[1] + .25, .7 * out[2] + .7 * from_middle[2]))
        sky, sun = through(puffs, .8 * dense, at, (0., 1., 0.)), through(puffs, dense, at, SUN)
        light = int(15 * min(.999, .12 + .88 * sky)) + min(.98, max(.01, sun))
        loose = anywhere(rng)
        stem = unit((out[0] + .7 * loose[0], out[1] + .7 * loose[1] - droop, out[2] + .7 * loose[2]))
        u = unit(cross(stem, (.1, 1., .2)))
        v, tone = cross(stem, u), .5 + rng.uniform(-.28, .28)
        for k in range(each):
            a = 2.4 * k + n
            c, s, up = math.cos(a), math.sin(a), span * (k / each - .5)
            along = unit((.65 * stem[0] + c * u[0] + s * v[0], .65 * stem[1] + c * u[1] + s * v[1] - .5 * droop, .65 * stem[2] + c * u[2] + s * v[2]))
            grown = size * rng.uniform(.7, 1.25)
            tilt = anywhere(rng)
            face = unit((crown[0] + .8 * tilt[0], crown[1] + .8 * tilt[1], crown[2] + .8 * tilt[2]))
            wide = unit(cross(along, face))
            made.leaf((at[0] + up * stem[0] + .8 * grown * along[0], at[1] + up * stem[1] + .8 * grown * along[1], at[2] + up * stem[2] + .8 * grown * along[2]),
                      tuple(grown * w for w in along), tuple(thin * grown * w for w in wide), face, matter, tone + rng.uniform(-.18, .18), light, .15 * grown, 1.)


def oak(look, fine):
    """Short trunk, wide round crown."""
    made, rng, puffs = Foliage(), Random(31 + look), []
    sides, fork = (9, 6, 5, 4, 3)[fine], (.10 * (1 - 2 * look), 2.3, .06)
    made.branch(((0., -.3, 0.), (.03, .25, 0.), (0., 1.2, .04), fork), (.52, .36, .30, .27), BARK, sides)
    mains = []
    for n in range(6):
        a, up = n * math.tau / 6 + rng.uniform(-.25, .25), rng.uniform(1.5, 2.7)
        if n == 5:
            a, up = a, 3.2
        out = 1.75 if n < 5 else .3
        mains.append((out * math.cos(a), fork[1] + up, out * math.sin(a)))
        if fine < 4:
            half = tuple(p + .5 * (q - p) + (.12 if k == 1 else rng.uniform(-.12, .12)) for k, (p, q) in enumerate(zip(fork, mains[-1])))
            made.branch((plus(fork, (0., -.25, 0.)), half, mains[-1]), (.20, .13, .085), BARK, max(4, sides - 2))
    count = 30
    for n in range(count):
        # points shared evenly over a ball, without its bottom
        up = 1 - 1.52 * (n + .5) / count
        flat, a = math.sqrt(1 - up * up), n * 2.39996
        reach = rng.uniform(.58, .84) if n % 4 else rng.uniform(.30, .5)
        end = 3.7 * reach * flat * math.cos(a), 5.7 + 3.1 * reach * up, 3.7 * reach * flat * math.sin(a)
        puffs.append((*end, rng.uniform(.85, 1.30)))
        if fine < 2:
            root = min(mains, key=lambda main: math.dist(main, end))
            made.branch((root, tuple((p + q) / 2 + rng.uniform(-.1, .1) for p, q in zip(root, end)), end), (.07, .045, .015), BARK, max(3, sides - 4))
    yield from leafy(made, rng, puffs, 46000, .080, OAK, fine)
    yield made.done()


def birch(look, fine):
    made, rng, puffs = Foliage(), Random(47 + look), []
    lean = rng.uniform(-.05, .05)
    trunk = [(lean * h + .10 * math.sin(h * .7 + look), h, .08 * math.sin(h * .5)) for h in (-.3, 1.5, 3., 4.5, 6., 7.5, 9., 10.3)]
    made.branch(trunk, (.19, .16, .145, .125, .10, .075, .045, .02), WHITE_BARK, (9, 6, 5, 4, 3)[fine])
    for n in range(30):
        h = 2.7 + 7.4 * n / 29
        a, out = n * 2.4 + rng.uniform(-.3, .3), (.45 + 1.55 * math.sin(math.pi * min(1, (h - 1.4) / 9.6)) ** .8) * rng.uniform(.55, 1.15)
        root = lean * h, h, 0.
        end = root[0] + out * math.cos(a), h + .45 * out, out * math.sin(a)
        if fine < 2:
            made.branch((root, tuple((p + q) / 2 + (.12 if k == 1 else 0) for k, (p, q) in enumerate(zip(root, end))), end), (.035, .022, .008), WHITE_BARK, 3)
        size = rng.uniform(.42, .66)
        puffs.append((*end, size))
        puffs.append((end[0] * 1.08, end[1] - .62, end[2] * 1.08, .8 * size))      # the ends hang
    puffs.append((lean * 10.4, 10.3, 0., .5))
    yield from leafy(made, rng, puffs, 34000, .054, BIRCH, fine, thin=.62, droop=.7)
    yield made.done()


def pine(look, fine):
    """Bare red trunk, flat clouds of needles at the top."""
    made, rng, puffs = Foliage(), Random(59 + look), []
    trunk = [(.22 * math.sin(h * .32 + look), h, .16 * math.sin(h * .45 + 2 * look)) for h in (-.3, 1.6, 3.4, 5.2, 7., 8.6, 10.)]
    made.branch(trunk, (.27, .22, .20, .175, .14, .10, .05), RED_BARK, (9, 6, 5, 4, 3)[fine])
    for n in range(11):
        h = 5.6 + 4.5 * n / 10
        a, out = n * 2.4 + rng.uniform(-.4, .4), (2.35 - 1.5 * n / 10) * rng.uniform(.75, 1.15)
        root = .22 * math.sin(h * .32 + look), h, .16 * math.sin(h * .45 + 2 * look)
        end = root[0] + out * math.cos(a), h + .35 * out, root[2] + out * math.sin(a)
        if fine < 2:
            made.branch((root, tuple((p + q) / 2 for p, q in zip(root, end)), end), (.065, .045, .02), RED_BARK, 5)
        puffs.append((*end, rng.uniform(.8, 1.1)))
        puffs.append(((root[0] + end[0]) / 2, h + .3 * out, (root[2] + end[2]) / 2, rng.uniform(.6, .8)))
    yield from leafy(made, rng, puffs, 40000, .105, PINE, fine, thin=(.10, .20, .32, .46, .55)[fine], droop=-.4, needles=True)
    yield made.done()


def spruce(look, fine):
    """Whorls of hanging branches, shorter and shorter."""
    made, rng = Foliage(), Random(67 + look)
    tall = 10.
    made.branch(((0., -.3, 0.), (0., 4., 0.), (0., tall, 0.)), (.22, .15, .015), BARK, (8, 6, 5, 4, 3)[fine])
    share, bigger = LEAVES[fine]
    levels = (46, 36, 25, 15, 9)[fine]
    for n in range(levels):
        t = n / (levels - 1)
        h, reach = .9 + (tall - .95) * t, 2.35 * (1 - t) ** .85 + .12
        arms = max(4, int((19 - 9 * t) * (1, .75, .68, .6, .5)[fine]))
        for k in range(arms):
            a = math.tau * k / arms + n * 1.3 + rng.uniform(-.2, .2)
            out, long = (math.cos(a), 0., math.sin(a)), reach * rng.uniform(.82, 1.1)
            pieces = max(1, round((8, 6, 4, 2, 1)[fine] * (.4 + long / 2.4)))
            for m in range(pieces):
                s = (m + .7) / pieces
                at = out[0] * long * s, h - .34 * long * s * s + .08 * long * s, out[2] * long * s
                size = long / pieces * (1.15, 1.15, 1.1, .78, .78)[fine]
                for side in ((-1.1, -.5, .5, 1.1), (-.9, -.3, .3, .9), (-.7, .7), (0.,), (0.,))[fine]:
                    along = unit((out[0] - side * out[2], -.36, out[2] + side * out[0]))
                    wide = unit(cross(along, (0., 1., 0.)))
                    normal = unit((out[0] * .75, .62, out[2] * .75))
                    made.leaf(at, tuple(size * v for v in along), tuple(size * (.13, .12, .24, .66, .80)[fine] * v for v in wide), normal, PINE,
                              .18 + .4 * s + rng.uniform(-.15, .15), int(15 * min(.999, .10 + .65 * s + .25 * t)) + min(.98, .04 + .94 * s ** 1.6), -.10 * size, 1.)
        yield None
    yield made.done()


def bush(look, fine):
    made, rng, puffs = Foliage(), Random(71 + look), []
    for n in range(8):
        a, out = n * 2.4, rng.uniform(.2, .85)
        end = out * math.cos(a), rng.uniform(.55, 1.15) - .3 * out, out * math.sin(a)
        if fine < 2:
            made.branch(((0., -.1, 0.), end), (.025, .01), BARK, 3)
        puffs.append((*end, rng.uniform(.38, .55)))
    yield from leafy(made, rng, puffs, 9000, .044, BUSH, fine)
    yield made.done()


def rock(look, fine):
    """Boulder: a ball cut by a few planes, then worn."""
    made, rng = Foliage(), Random(113 + look)
    planes = [(anywhere(rng), rng.uniform(.62, .95)) for _ in range(13)]
    rows, sides = (26, 16, 12, 8, 6)[fine], (40, 24, 18, 11, 8)[fine]

    def at(u, v):
        flat = math.sin(math.pi * v)
        way = flat * math.cos(math.tau * u), math.cos(math.pi * v), flat * math.sin(math.tau * u)
        far = 0.
        for plane, away in planes:      # a soft minimum rounds the edges
            facing = sum(p * q for p, q in zip(plane, way))
            if facing > .05:
                far += (facing / away) ** 14
        far = (far + 1) ** (-1 / 14)
        return 1.15 * far * way[0], .70 * far * way[1] + .18, .85 * far * way[2]
    grid = [[at(i / sides, j / rows) for i in range(sides + 1)] for j in range(rows + 1)]
    points = []
    for j in range(rows + 1):
        row = []
        for i in range(sides + 1):
            u = plus(at((i + 1) / sides, j / rows), at((i - 1) / sides, j / rows), -1)
            v = plus(grid[min(rows, j + 1)][i], grid[max(0, j - 1)][i], -1)
            normal = unit(cross(u, v)) if 0 < j < rows else (0., 1. if j == 0 else -1., 0.)
            row.append(made.point(grid[j][i], normal, STONE, .5, .45 + .55 * min(1., max(0., (grid[j][i][1] + .1) / .5))))
        points.append(row)
        yield None
    for a, b in zip(points, points[1:]):
        for i in range(sides):
            made.indices.extend((a[i], b[i], a[i + 1], a[i + 1], b[i], b[i + 1]))
    yield made.done()


# --- what covers the ground, by clumps of about a metre; fineness 0 near the eye, 1 further

def spread(rng, half):
    return rng.uniform(-half, half), rng.uniform(-half, half)


def around(rng):
    a = rng.uniform(0, math.tau)
    return math.cos(a), 0., math.sin(a)


def grass(fine, matter=GRASS, tall=(.22, .55), half=.62):
    made, rng = Foliage(), Random(83)
    for _ in range((84, 22)[fine]):
        x, z = spread(rng, half)
        high = tall[0] + (tall[1] - tall[0]) * rng.random() ** 1.5
        made.blade((x, -.04, z), around(rng), high, high * rng.uniform(.25, .85), rng.uniform(.006, .011) if not fine else .034, (3, 1)[fine],
                   matter if rng.random() < .90 else STRAW, rng.random(), .06)
    for _ in range((80, 0)[fine]):          # short grass, which hides the ground
        x, z = spread(rng, half)
        made.blade((x, -.03, z), around(rng), rng.uniform(.06, .17), .09, .013, 1, matter, .7 * rng.random(), .05)
    for _ in range((6, 2)[fine]):           # dry stalks with their seeds
        x, z = spread(rng, half)
        high, way = rng.uniform(.5, .85), around(rng)
        made.blade((x, -.04, z), way, high, .12, .004 if not fine else .010, 2, STRAW, .4, .2)
        for k in range((7, 1)[fine]):
            at = x + .12 * way[0] + rng.uniform(-.012, .012), high - .05 - .022 * k, z + .12 * way[2] + rng.uniform(-.012, .012)
            made.leaf(at, (.012 * way[0], .016 if not fine else .09, .012 * way[2]), (-.005 * way[2], 0., .005 * way[0]), unit((way[0], 1., way[2])), STRAW, rng.random(), .95)
    yield made.done()


def flowers(fine, matter, count, tall, head):
    """Grass with flowers above it, `head` adding one of them."""
    made, rng = Foliage(), Random(89 + matter)
    for _ in range((22, 7)[fine]):
        x, z = spread(rng, .6)
        high = rng.uniform(.2, .42)
        made.blade((x, -.04, z), around(rng), high, high * rng.uniform(.25, .7), (.011, .034)[fine], (3, 1)[fine], GRASS, rng.random())
    for _ in range(count if not fine else count // 2):
        x, z = spread(rng, .55)
        high, way = rng.uniform(*tall), around(rng)
        if not fine:
            made.blade((x, -.04, z), way, high, .08, .008, 2, GRASS, .3)
        head(made, rng, (x + .08 * way[0], high - .02, z + .08 * way[2]), matter, fine)
    yield made.done()


def spike(made, rng, at, matter, fine):
    """Flowers along the top of a stem."""
    if fine:
        for turn in (0., 1.6):
            made.leaf(plus(at, (0., -.09, 0.)), (0., .15, 0.), (.05 * math.cos(turn), 0., .05 * math.sin(turn)), (0., 1., 0.), matter, rng.random(), .8)
        return
    for n in range(17):
        a, h = n * 2.4, .27 * n / 16
        out = math.cos(a), .35, math.sin(a)
        small = .027 * (1.2 - .7 * n / 16)
        made.leaf(plus(plus(at, (0., h - .22, 0.)), out, .6 * small), tuple(small * v for v in out),
                  (-.7 * small * out[2], 0., .7 * small * out[0]), unit((out[0], .9, out[2])), matter, rng.random(), .55 + .45 * n / 16)


def daisy(made, rng, at, matter, fine):
    """Petals around a yellow heart."""
    size = rng.uniform(.026, .038) * (1.6 if fine else 1)
    way = unit((rng.uniform(-.4, .4), 1., rng.uniform(-.4, .4)))
    u = unit(cross(way, (0., .1, 1.)))
    v = cross(way, u)
    petals = 3 if fine else 7
    for k in range(petals):
        a = math.pi * k / petals * (1 if fine else 2)
        along = tuple(math.cos(a) * p + math.sin(a) * q for p, q in zip(u, v))
        wide = cross(along, way)
        made.leaf(at if fine else plus(at, along, .62 * size), tuple(size * (1 if fine else .55) * w for w in along), tuple(size * (.5 if fine else .26) * w for w in wide),
                  way, matter, rng.random(), .9)
    if not fine:
        made.leaf(plus(at, way, .006), tuple(.32 * size * w for w in u), tuple(.32 * size * w for w in v), way, YELLOW, .4, .9)


def purple(fine):
    return flowers(fine, PURPLE, 13, (.42, .75), spike)


def pink(fine):
    return flowers(fine, PINK, 9, (.40, .70), spike)


def white(fine):
    return flowers(fine, WHITE, 16, (.28, .50), daisy)


def yellow(fine):
    return flowers(fine, YELLOW, 14, (.22, .45), daisy)


def reeds(fine):
    made, rng = Foliage(), Random(97)
    for _ in range((26, 11)[fine]):
        x, z = spread(rng, .5)
        high = rng.uniform(.9, 1.75)
        made.blade((x, -.5, z), around(rng), high + .5, rng.uniform(.10, .5), (.013, .028)[fine], (4, 2)[fine], REED, rng.random())
    for _ in range(2):
        x, z = spread(rng, .45)
        high = rng.uniform(1.3, 1.8)
        made.blade((x, -.5, z), around(rng), high + .5, .06, .008, 2, REED, .4)
        made.branch(((x, high - .27, z), (x, high - .262, z), (x, high - .24, z), (x, high - .10, z), (x, high - .08, z), (x, high - .07, z)), (.004, .010, .0135, .0125, .009, .004), HEAD, (9, 4)[fine])
    yield made.done()


def lilies(fine):
    """Round leaves on the water, some with a flower."""
    made, rng = Foliage(), Random(101)
    for n in range(9):
        x, z = spread(rng, .75)
        size, cut = rng.uniform(.10, .19), rng.uniform(0, math.tau)
        tone, sides = rng.random(), (14, 7)[fine]
        middle = made.point((x, .012, z), (0., 1., 0.), PAD, tone, .7)
        edge = [made.point((x + size * math.cos(cut + a), .012 + .006 * (n % 3), z + size * math.sin(cut + a)), (0., 1., 0.), PAD, tone, 1.)
                for a in (.2 + (math.tau - .4) * k / sides for k in range(sides + 1))]
        for a, b in zip(edge, edge[1:]):
            made.indices.extend((middle, a, b))
        if n % 4 == 1:
            for ring, count in ((.9, 8), (.5, 6)) if not fine else ((.8, 5),):
                for k in range(count):
                    a = math.tau * k / count + ring
                    out = unit((ring * math.cos(a), 1.15 - ring, ring * math.sin(a)))
                    made.leaf(plus((x, .03, z), out, .04), tuple(.045 * v for v in out), (-.022 * math.sin(a), 0., .022 * math.cos(a)), (0., 1., 0.), WHITE, .9, .95)
            made.leaf((x, .055, z), (.018, 0., 0.), (0., 0., .018), (0., 1., 0.), YELLOW, .3, 1.)
    yield made.done()
