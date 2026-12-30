"""Models of the largest ruins: bucket-wheel excavator, sieve drums, toothed rolls and walls of a building."""
import math

from .models_plant import along, truss
from .shapes import Shape, turned

ACROSS = (0, 0, math.pi / 2)        # axis of a wheel


def lattice(shape, a, b, half, panels, paint="rust"):
    """Square mast between two points, `half` being half its width at both ends."""
    def corner(t, k):
        x, y, z = along(a, b, t)
        r = half[0] + (half[1] - half[0]) * t
        return x + r * (1 if k % 4 in (0, 1) else -1), y, z + r * (1 if k % 4 in (1, 2) else -1)
    for n in range(panels):
        t, following = n / panels, (n + 1) / panels
        for k in range(4):
            shape.beam(corner(t, k), corner(following, k), .22, paint, .85 + .05 * (n % 3))
            shape.beam(corner(t, k), corner(following, k + 1), .10, paint, 1.1)
            shape.beam(corner(following, k), corner(following, k + 1), .12, paint)


def digging_wheel(shape, at, radius):
    """Wheel with its buckets, turning around an axis along x."""
    x, y, z = at
    shape.turned(at, ((radius * .80, -.45), (radius, -.45), (radius, .45), (radius * .80, .45), (radius * .80, -.45)), "rust", ACROSS, 40, tone=.9, ends=False)
    shape.turned(at, ((.2, -.8), (.9, -.8), (.9, .8), (.2, .8)), "steel", ACROSS, 24, tone=.8)
    for n in range(10):
        a = n * math.tau / 10
        s, c = math.sin(a), math.cos(a)
        for side in (-.3, .3):
            shape.beam((x + side, y + .8 * s, z + .8 * c), (x + side, y + radius * .85 * s, z + radius * .85 * c), .2, "rust")
        if n != 3:              # one bucket is lost
            place = turned((x, y + (radius + .35) * s, z + (radius + .35) * c), (0, a, 0))
            turn = (0, a, 0)
            shape.box(place((0, 0, .1)), (1.5, .10, 1.1), "rust", turn, 1.1)
            shape.box(place((0, .45, -.1)), (1.5, .9, .10), "rust", turn, .9)
            for side in (-.75, .75):
                shape.box(place((side, .4, .1)), (.09, .8, 1.), "rust", turn)
            for k in range(4):
                shape.box(place((-.55 + .37 * k, -.02, .8)), (.13, .10, .4), "steel", turn, .85)


def bucket_wheel():
    """Giant excavator, 45 m long: crawlers, turning deck, boom with its wheel, mast and counterweight."""
    shape = Shape()
    for side in (-1, 1):
        x = side * 3.6
        shape.loft((x, .95, 0), ((-.8, .8, 4.4), (-.72, .95, 4.6), (.72, .95, 4.6), (.8, .8, 4.4)), "sole", ACROSS, 44, 1.15, square=.6)
        for n in range(36):         # shoes
            z = -3.9 + 7.8 * (n % 18) / 17
            shape.box((x, 1.92 if n < 18 else -.02, z), (1.75, .10, .34), "rust", tone=.8)
        for n in range(7):
            for end in (-.86, .86):
                shape.turned((x + end, .8, -3.3 + 1.1 * n), ((.1, -.05), (.5, -.05), (.5, .05), (.1, .05)), "rust", ACROSS, 16)
        shape.beam((x, 1.7, -2.4), (0, 2.6, -1.6), .5, "rust")
        shape.beam((x, 1.7, 2.4), (0, 2.6, 1.6), .5, "rust")
    shape.turned((0, 2.2, 0), ((2.4, 0), (2.7, .1), (2.7, .8), (2.4, .9), (2.4, 1.3), (1.5, 1.35)), "steel", sides=36, tone=.8)
    shape.box((0, 3.75, -.8), (6.2, .4, 10.), "rust", tone=.9)
    # machine room, its door and windows open
    shape.box((0, 5.6, -3.2), (4.4, 3.2, 4.4), "green_paint")
    shape.box((0, 7.28, -3.2), (4.8, .16, 4.8), "rust", tone=.9)
    for side in (-1, 1):
        for z in (-4.6, -3.2, -1.8):
            shape.box((side * 2.21, 6., z), (.04, 1., .8), "soot")
            shape.box((side * 2.24, 6., z), (.04, 1.05, .07), "rust")
        for n in range(9):
            shape.box((side * 2.23, 5.6, -5.2 + .5 * n), (.05, 3.2, .06), "green_paint", tone=.8)
    # deck: posts and rail, partly torn off
    for side in (-1, 1):
        for n in range(8):
            z = -5.6 + 1.36 * n
            if (n + side) % 5:
                shape.beam((side * 3., 3.9, z), (side * 3., 5., z), .06, "yellow_paint")
                shape.beam((side * 3., 5., z), (side * (3. + .3 * (n == 6)), 5., z + 1.36), .05, "yellow_paint")
    # boom with its belt, and the wheel resting on the ground
    truss(shape, (0, 4.8, 3.), (0, 4.6, 22.), 11, .7, 1.05, 1.7)
    wheel = (1.7, 4.9, 24.)
    digging_wheel(shape, wheel, 4.3)
    for x in (-1.05, 1.05, 2.9):
        shape.beam((min(x, 1.05), 5.4, 20.), (x, 4.9, 24.), .34, "rust", .9)
    shape.bar((-1.2, 4.9, 24.), (3., 4.9, 24.), .28, "steel", 14, .8)
    shape.box((-1.6, 4.9, 23.6), (1.3, 1.4, 2.), "green_paint")
    # cabin of the driver, under the boom
    shape.box((-2.2, 3.9, 17.5), (1.9, 2.2, 2.4), "yellow_paint", narrow=.95)
    shape.box((-2.2, 4.2, 18.72), (1.6, 1.1, .05), "glass")
    shape.box((-3.16, 4.2, 17.5), (.05, 1.1, 1.8), "soot")
    shape.beam((-1.05, 5., 17.5), (-2.2, 5.1, 17.5), .2, "rust")
    # masts, counterweight and cables, one of them broken
    top = (0, 19., -1.5)
    for side in (-1, 1):
        lattice(shape, (side * 2.3, 3.9, 1.6), (side * .7, 19., -1.5), (.55, .3), 9)
        shape.beam((side * 2.2, 7.3, -5.4), (side * .7, 17., -1.5), .22, "rust")
    for n in range(4):
        y = 7.5 + 3.3 * n
        half = 2.3 - 1.6 * (y - 3.9) / 15.1
        z = 1.6 - 3.1 * (y - 3.9) / 15.1
        shape.beam((-half, y, z), (half, y, z), .2, "rust")
    shape.box((0, 19.2, -1.5), (2.2, .35, 1.), "rust")
    for side in (-1, 1):
        shape.beam((side * 1.6, 4.4, -5.6), (side * 1.3, 8.2, -17.), .42, "rust", .9)
        shape.beam((side * 1.6, 7.2, -5.4), (side * 1.3, 9.4, -17.), .26, "rust")
        for n in range(6):
            a, b = n / 6, (n + 1) / 6
            low, high = ((side * 1.6, 4.4, -5.6), (side * 1.3, 8.2, -17.)), ((side * 1.6, 7.2, -5.4), (side * 1.3, 9.4, -17.))
            shape.beam(along(*(low if n % 2 else high), a), along(*(high if n % 2 else low), b), .13, "rust", 1.1)
        shape.bar((side * .5, 19.2, -1.5), (side * 1.2, 9.6, -16.6), .05, "soot", 6)
        shape.bar((side * .5, 19.2, -1.5), (side * .9, 6.6, 11.5), .05, "soot", 6)
    shape.bar((.5, 19.2, -1.5), (.95, 6.5, 20.5), .05, "soot", 6)
    for a, b in (((-.5, 19.2, -1.5), (-1.3, 12., .2)), ((-1.3, 12., .2), (-1.9, 5.6, .9)), ((-1.9, 5.6, .9), (-3.7, .1, 4.8)), ((-3.7, .1, 4.8), (-3.1, .1, 8.6))):
        shape.bar(a, b, .05, "soot", 6)
    shape.box((0, 8.9, -17.6), (3.4, 2.8, 2.6), "concrete", tone=.85)
    shape.box((0, 7.4, -17.6), (3.8, .3, 3.), "rust")
    # ladder from the ground
    for x in (3.35, 3.85):
        shape.beam((x, .1, -5.4), (x, 5., -4.9), .07, "steel")
    for n in range(12):
        shape.beam((3.35, .4 + .38 * n, -5.37 + .038 * n), (3.85, .4 + .38 * n, -5.37 + .038 * n), .04, "steel")
    return shape


def drums():
    """Two sieve drums off their bearings, their plates full of holes."""
    shape = Shape()
    for at, turn, count in (((0, 2.05, 0), (.15, 0, 0), 5), ((5.6, 1.95, 1.8), (1.0, .05, 0), 4)):
        place = turned(at, turn)
        long = 1.15 * (count - 1)
        for n in range(count):
            z = -long / 2 + 1.15 * n
            ring = [place((r * math.sin(a), r * math.cos(a), z + dz)) for a in (math.tau * k / 28 for k in range(28)) for r, dz in ((2.1, -.16), (2.1, .16), (1.82, .16), (1.82, -.16))]
            shape.parts.append(len(shape.vertices))
            for k in range(28):
                m = (k + 1) % 28
                for e in range(4):
                    f = (e + 1) % 4
                    shape.face((ring[4 * k + e], ring[4 * m + e], ring[4 * m + f], ring[4 * k + f]), "rust", .85 + .1 * (e % 2))
        for k in range(14):         # plates, some of them gone
            a = math.tau * k / 14
            for n in range(count - 1):
                if (3 * k + 5 * n) % 7 < 4:
                    z = -long / 2 + 1.15 * (n + .5)
                    shape.sheet(lambda u, v, a=a, z=z: place((1.95 * math.sin(a + .4 * (u - .5)), 1.95 * math.cos(a + .4 * (u - .5)), z + 1.1 * (v - .5))), 3, 1, "rust", .95 + .05 * (k % 4), .05)
            if k % 2:
                shape.beam(place((1.9 * math.sin(a), 1.9 * math.cos(a), -long / 2)), place((1.9 * math.sin(a), 1.9 * math.cos(a), long / 2)), .14, "rust")
    for z in (-2., 2.):
        shape.box((0, -.1, z), (3., .7, .7), "concrete")
    return shape


def rolls():
    """Toothed rolls of a crusher, out of its frame."""
    shape = Shape()
    shape.box((0, .2, 0), (3.6, .3, 2.6), "rust", tone=.85)
    for side in (-1, 1):
        for z in (-1.05, 1.05):
            shape.beam((side * 1.65, .3, z), (side * 1.65, 2.6, z), .2, "green_paint")
        shape.beam((side * 1.65, 2.6, -1.05), (side * 1.65, 2.6, 1.05), .2, "green_paint")
    for z, y, turn in ((-.55, 1.05, 0), (.6, 1.1, .16)):
        shape.bar((-1.9, y, z), (1.9, y, z), .16, "steel", 14, .85)
        for n in range(5):
            x = -1.15 + .57 * n
            shape.turned((x, y, z), ((.2, -.24), (.42, -.24), (.42, .24), (.2, .24)), "rust", ACROSS, 20, tone=.9)
            for k in range(11):
                a = math.tau * k / 11 + turn + .28 * (n % 2)
                shape.box((x, y + .47 * math.cos(a), z + .47 * math.sin(a)), (.42, .16, .15), "rust", (0, a, 0), 1.1, .7)
    return shape


def office():
    """Walls of a concrete building without a roof, its front open by a gate and windows."""
    shape = Shape()
    wide, deep = 5., 3.6
    shape.box((0, -.6, 0), (2 * wide + .5, 1.3, 2 * deep + .5), "concrete", tone=.85)

    def wall(a, b, tops, holes):
        """Wall in pieces of equal width, with the height of each and what is open in it."""
        count = len(tops)
        turn = math.atan2(b[0] - a[0], b[1] - a[1]) - math.pi / 2
        width = math.dist(a, b) / count
        for n, top in enumerate(tops):
            t = (n + .5) / count
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            low, high = holes.get(n, (0, 0))
            for y0, y1 in ((0, low), (high, top)):
                if y1 - y0 > .05:
                    shape.box((x, (y0 + y1) / 2, z), (width, y1 - y0, .38), "concrete", (turn, 0, 0), .92 + .03 * (n % 3))
            if top < 5.5 and n % 2:
                for k in (-.2, .1):     # iron left bare
                    shape.beam((x + k, top - .1, z), (x + k * 1.8, top + .5, z + .1), .03, "rust")
    wall((-wide, deep), (wide, deep), (6.4, 6.4, 6.4, 6.4, 6.4, 6.4, 6.1, 5.2, 4.3, 3.9), {1: (1.2, 3.), 2: (1.2, 3.), 4: (0, 3.4), 5: (0, 3.4), 7: (1.2, 3.), 8: (1.2, 3.)})
    wall((-wide, -deep), (wide, -deep), (5.6, 5.9, 5.2, 3.4, 2.1, 1.4, 1.9, 3.2), {1: (1.4, 3.)})
    wall((-wide, -deep), (-wide, deep), (5.6, 6., 6.4, 6.4, 6.4, 6.4), {1: (1.4, 3.), 4: (1.4, 3.)})
    wall((wide, -deep), (wide, deep), (3.2, 2.6, 1.8, 2.2, 3., 3.9), {})
    shape.box((-1.7, 6.55, deep), (6.9, .32, .75), "concrete", tone=1.05)      # cornice
    for x in (-1.05, 1.05):
        shape.box((x, 1.75, deep + .22), (.28, 3.5, .2), "concrete", tone=1.08)
    shape.box((0, 3.62, deep + .22), (2.6, .34, .24), "concrete", tone=1.08)
    for n in range(16):         # what has fallen
        a = n * 2.4
        x, z = 1.8 + 2.4 * math.sin(a) * (.4 + .04 * n), -.6 + 2.3 * math.cos(a) * (.4 + .04 * n)
        size = .35 + .17 * (n * 7 % 4)
        shape.box((x, .1 + .3 * size, z), (size * 1.5, size * .7, size), "concrete", (a, .3 * math.sin(n), .4 * math.cos(n)), .85 + .05 * (n % 4))
    shape.beam((-3.8, .2, -1.8), (2.2, 3.6, -3.3), .24, "rust")
    return shape
