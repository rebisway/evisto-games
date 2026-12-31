"""Models of the ruined crushing plant: conveyors, crusher, silos, workshop and heaps of gravel."""
import math

from .shapes import Shape, turned, wavy

DEEP = -1.4         # foundations go under the ground, which is not flat


def along(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def truss(shape, a, b, panels, belt, wide=.6, high=.9):
    """Frame of a conveyor between two points at the same x. `belt` is the part of it still covered."""
    rise = math.atan2(b[1] - a[1], b[2] - a[2])
    up = (0, high * math.cos(rise), -high * math.sin(rise))

    def point(t, side, top):
        x, y, z = along(a, b, t)
        return x + side * wide, y + up[1] * top, z + up[2] * top

    for n in range(panels):
        t, following = n / panels, (n + 1) / panels
        for side in (-1, 1):
            for top in (0, 1):
                shape.beam(point(t, side, top), point(following, side, top), .10, "rust" if (n + top) % 3 else "steel", .8 + .05 * (n % 4))
            shape.beam(point(t, side, 0), point(t, side, 1), .07, "rust")
            ends = (0, 1) if n % 2 else (1, 0)
            shape.beam(point(t, side, ends[0]), point(following, side, ends[1]), .06, "rust", 1.1)
        shape.beam(point(t, -1, 0), point(t, 1, 0), .06, "rust")
        if n % 5 != 3:          # some rollers are gone
            shape.bar(point(t, -1, 1.12), point(t, 1, 1.12), .07, "steel", 8, .8)

    def cover(u, v):
        x, y, z = point(v * belt, 2 * u - 1, 1.2)
        ragged = .25 * math.sin(17 * u) * (v > .99)
        return x * .92 + a[0] * .08, y - .10 * math.sin(math.pi * u) - .03 * math.cos(2 * math.pi * panels * belt * v), z + ragged
    shape.sheet(cover, 5, max(4, int(4 * panels * belt)), "sole", 1.2, .015)

    def hanging(u, v):          # the torn end falls through the frame
        x, y, z = point(belt, 2 * u - 1, 1.2)
        return x * .92 + a[0] * .08, y - 2.1 * v - .08 * math.sin(9 * u), z + .5 * math.sin(2.4 * v) + .12 * math.sin(5 * u + 3 * v)
    return shape.sheet(hanging, 5, 8, "sole", 1.05, .015)


def conveyor():
    """Belt which rises towards +z from the ground to 9 m, on three trestles."""
    shape, low, high = Shape(), (0, .9, -13), (0, 9., 13)
    truss(shape, low, high, 16, .62)
    for t in (.33, .62, .93):
        x, y, z = along(low, high, t)
        for side in (-1, 1):
            shape.beam((side * .6, y, z), (side * 1.5, DEEP, z), .18, "rust", .9)
            shape.box((side * 1.45, 0, z), (.8, .5, .8), "concrete", (.1, 0, 0))
        for k in range(int(y // 2.2)):
            h, up = 1 + 2.2 * k, min(y, 3 + 2.2 * k)
            half, other = 1.5 - .9 * h / y, 1.5 - .9 * up / y
            shape.beam((-half, h, z), (half, h, z), .09, "rust")
            shape.beam((-half, h, z), (other, up, z), .07, "rust", 1.1)
    for z, y in ((-13.1, 1.75), (13.1, 9.8)):       # drums
        shape.bar((-.62, y, z), (.62, y, z), .27, "steel", 16, .85)
    shape.box((1.05, 9.75, 12.7), (.7, .55, .9), "green_paint")
    shape.box((0, 1.6, -13.3), (1.5, .08, 1.9), "rust", (0, -.3, 0))
    # footbridge on one side, some boards and part of the handrail missing
    slope = math.atan2(8.1, 26)
    for n in range(34):
        if n % 9 not in (4, 5):
            x, y, z = along(low, high, .1 + .026 * n)
            shape.box((-1.1, y + .15, z), (.75, .04, .6), "rust" if n % 3 else "old_wood", (0, -slope, 0), .85 + .08 * (n % 4))
    for n in range(12):
        x, y, z = along(low, high, .1 + .078 * n)
        shape.beam((-1.48, y + .15, z), (-1.48 - .12 * (n % 4 == 2), y + 1.15, z), .04, "yellow_paint")
        if n not in (4, 5, 11):
            x, up, end = along(low, high, .178 + .078 * n)
            shape.beam((-1.48, y + 1.15, z), (-1.48, up + 1.15, end), .04, "yellow_paint")
    return shape


def wreck():
    """Conveyor fallen on the ground, broken in two."""
    shape = Shape()
    truss(shape, (0, -.15, -10), (0, .5, .5), 7, .8)
    truss(shape, (.7, 2.6, 1.2), (1.3, -.3, 9.5), 6, .35)
    shape.beam((-.5, DEEP, 1), (.5, 3.1, 1.6), .18, "rust")
    shape.beam((1.7, DEEP, 1.4), (1.2, 2.7, 1.5), .18, "rust")
    shape.beam((-3.2, .12, -4), (-1.2, .25, .8), .16, "rust")
    shape.beam((-2.9, .1, -1), (-2.2, .3, -5.4), .10, "rust")
    for x, z, turn in ((2.2, -3, .4), (2.5, -6.2, 1.3), (-2.1, 4.5, 2.)):
        shape.bar((x, .09, z), (x + math.sin(turn), .09, z + math.cos(turn)), .075, "steel", 10)
    return shape


def crusher():
    """Jaw crusher on its concrete walls, under a feed hopper."""
    shape = Shape()
    for side in (-1, 1):
        shape.box((side * 1.9, 1., 0), (.8, 5., 5.2), "concrete", tone=.95, narrow=.94)
        shape.box((side * 1.9, 2.2, 2.62), (.5, .06, .03), "rust")
        for n in range(3):      # bars where the concrete has come off
            shape.beam((side * 1.9 - .2 + .2 * n, 3.3, 2.5), (side * 1.9 - .25 + .25 * n, 4.0 - .2 * n, 2.75), .025, "rust")
    shape.box((0, 3.56, 0), (5.6, .16, 6.), "rust", tone=.85)
    shape.box((0, 4.55, -.2), (2., 1.9, 3.), "green_paint", narrow=.9)
    for n in range(5):
        shape.box((0, 4.55, -1.45 + .62 * n), (2.12, 1.75, .09), "green_paint", tone=.82, narrow=.92)
    for side in (-1, 1):        # flywheels
        shape.turned((side * 1.45, 4.6, .5), ((.2, -.16), (.95, -.16), (1.05, -.18), (1.05, .18), (.95, .16), (.2, .16)), "rust", (0, 0, math.pi / 2), 28)
        shape.bar((side * .9, 4.6, .5), (side * 1.75, 4.6, .5), .13, "steel", 12)
        for n in range(3):
            a = n * math.pi / 3
            shape.box((side * 1.64, 4.6, .5), (.06, 1.8, .16), "rust", (0, a, 0), 1.2)
    # hopper: four plates, one of them bent
    low, high, y0, y1 = .9, 2.3, 5.4, 7.6
    for n in range(4):
        a = n * math.pi / 2
        s, c = math.sin(a), math.cos(a)

        def plate(u, v, s=s, c=c, bent=n == 2):
            out, side = low + (high - low) * v, (2 * u - 1) * (low + (high - low) * v)
            out += .55 * v * v * math.sin(math.pi * u) * bent + .05 * math.sin(math.pi * u)
            return s * out + c * side, y0 + (y1 - y0) * v - .5 * bent * v * v * math.sin(math.pi * u), c * out - s * side
        shape.sheet(plate, 10, 6, "rust", 1.05 + .05 * n, .03, .7)
        shape.beam((s * high + c * high, y1, c * high - s * high), (s * high - c * high, y1, c * high + s * high), .14, "rust", .85)
        shape.beam((s * 1.6 + c * 1.6, 3.6, c * 1.6 - s * 1.6), (s * high * .8 + c * high * .8, 6.9, c * high * .8 - s * high * .8), .14, "rust")
    # deck with its rail and a ladder
    for x, z in ((-2.7, -2.9), (-2.7, 0), (-2.7, 2.9), (0, 2.9), (2.7, 2.9), (2.7, -2.9)):
        shape.beam((x, 3.6, z), (x, 4.7, z), .05, "yellow_paint")
    for a, b in (((-2.7, 4.7, -2.9), (-2.7, 4.7, 2.9)), ((-2.7, 4.7, 2.9), (0, 4.7, 2.9)), ((-2.7, 4.2, -2.9), (-2.7, 4.2, 0)), ((0, 4.7, 2.9), (1.9, 3.7, 3.3))):
        shape.beam(a, b, .045, "yellow_paint")
    for x in (2.95, 3.35):
        shape.beam((x, -.5, -2.2), (x, 4.6, -2.2), .05, "steel")
    for n in range(12):
        shape.beam((2.95, .2 + .32 * n, -2.2), (3.35, .2 + .32 * n, -2.2), .03, "steel")
    shape.sheet(lambda u, v: (-.8 + 1.6 * u, 3.4 - 2.4 * v, .6 + 2.2 * v + .1 * math.sin(3 * u)), 4, 4, "rust", .9, .02)       # chute
    return shape.box((-3.6, .5, 1.3), (1.1, 1.3, .8), "green_paint", (.3, 0, .06))      # switch box


def silo(shape, place, turn, legs=True):
    """Tank with its cone, around an axis given by the function which places it."""
    profile = ((.28, 2.3), (.32, 2.35), (1.75, 4.1), (1.8, 4.15), (1.8, 5.6), (1.86, 5.62), (1.86, 5.72), (1.8, 5.74), (1.8, 7.2),
               (1.86, 7.22), (1.86, 7.32), (1.8, 7.34), (1.8, 8.8), (1.88, 8.85), (.35, 9.6), (.3, 9.9))
    shape.turned(place((0, 0, 0)), profile, "tin", turn, 28, tone=.92)
    if legs:
        for x, z in ((-1.35, -1.35), (1.35, -1.35), (1.35, 1.35), (-1.35, 1.35)):
            shape.beam(place((x, DEEP, z)), place((x, 5.4, z)), .2, "rust")
            shape.beam(place((x, .4, z)), place((-z, 3.6, x)), .08, "rust", 1.1)
            shape.beam(place((x, 3.7, z)), place((-z, 3.7, x)), .12, "rust")
    for x in (-.2, .2):
        shape.beam(place((x, .2 if legs else 4.4, 1.98)), place((x, 9., 1.98)), .04, "steel")
    for n in range(0 if legs else 12, 24):
        shape.beam(place((-.2, .6 + .35 * n, 1.98)), place((.2, .6 + .35 * n, 1.98)), .025, "steel")


def silos():
    """Two standing, a third one fallen in front."""
    shape = Shape()
    silo(shape, turned((-2.4, 0, -1.5), (0, 0, 0)), (0, 0, 0))
    lean = (.4, .05, -.06)
    silo(shape, turned((2.4, -.1, -1.5), lean), lean)
    down = (1.35, 1.52, 0)
    silo(shape, turned((-6.4, 1.6, 3.2), down), down, False)
    shape.beam((-2.4, 9.2, -1.5), (2.6, 9.1, -1.5), .16, "rust")
    return shape


def workshop():
    """Steel hall open towards +z, which lost half of its sheets."""
    shape = Shape()
    wide, deep, tall, top = 5.5, 7.5, 4.4, 6.2
    shape.box((0, -.55, 0), (2 * wide + .8, 1.3, 2 * deep + .8), "concrete", tone=.9)
    frames = [-deep + 3.75 * n for n in range(5)]
    for z in frames:
        for side in (-1, 1):
            shape.beam((side * wide, DEEP, z), (side * wide, tall, z), .24, "rust", .9)
            shape.beam((side * wide, tall, z), (0, top, z), .22, "rust", .9)
            shape.beam((side * wide, tall - .9, z), (side * (wide - 1.1), tall + .36, z), .12, "rust")
    for side in (-1, 1):
        for part in (.05, .5, .95):
            y, x = tall + (top - tall) * part, side * wide * (1 - part)
            shape.beam((x, y + .15, -deep), (x, y + .15, deep), .11, "rust", 1.1)
        for y in (1.4, 3.2):
            shape.beam((side * wide, y, -deep), (side * wide, y, deep), .10, "rust")
        for n in range(8):
            z = -deep + 1.875 * n
            paint = "rust" if (n * 5 + side) % 3 == 0 else "tin"
            if (n + side) % 4 != 2 and n < 7:           # walls
                foot = .9 * (n % 3 == 1)
                shape.sheet(wavy((side * (wide + .17), tall, z), (0, foot - tall + .1, 0), (0, 0, 1.9), (side, 0, 0), 10, .025), 40, 2, paint, .9 + .05 * (n % 3))
            if n in ((0, 1, 3, 4, 7) if side < 0 else (0, 2, 3, 6)):        # roof
                sag = .5 * (n % 3 == 0)
                shape.sheet(wavy((side * (wide + .35), tall + .15, z), (-side * (wide + .3), top - tall + .1, 0), (0, 0, 1.9), (side * .31, .95, 0), 10, .025,
                                 lambda u, v, sag=sag: -sag * u * math.sin(math.pi * v)), 40, 6, paint, 1., inner=.6)
    for n in range(5):          # back wall
        if n != 3:
            shape.sheet(wavy((-wide + 2.2 * n, 4.3, -deep - .17), (0, -4.2, 0), (2.25, 0, 0), (0, 0, -1), 11, .025), 44, 2, "tin" if n % 2 else "rust", .95)
    shape.sheet(wavy((-1.5, .16, 3.), (.9, .5, 2.4), (1.9, 0, -.6), (0, 1, 0), 10, .025), 40, 3, "rust")      # fallen inside
    shape.beam((2., .2, 5.4), (4.6, 1.6, 1.2), .2, "rust")
    # bench, cupboard and drums
    shape.box((-4.4, .95, -4.6), (1., .09, 3.6), "old_wood")
    for z in (-6.2, -4.6, -3.):
        shape.box((-4.4, .5, z), (.9, .85, .1), "dark_wood", tone=1.1)
    shape.box((-4.4, 1.12, -5.4), (.3, .25, .5), "steel")
    shape.box((3.6, 1.1, -6.7), (1.5, 2., .6), "green_paint", (.1, 0, .05))
    for x, z, paint in ((4.4, -4.4, "blue"), (3.7, -4.1, "rust"), (4.5, -3.5, "rust")):
        shape.turned((x, .1, z), ((.27, 0), (.29, .02), (.29, .3), (.305, .32), (.29, .34), (.29, .88), (.27, .9)), paint, sides=18)
    return shape


STUMP = .34             # radius of its top


def stump():
    """What is left of a felled tree: its roots, its bark and its rings."""
    shape = Shape()
    shape.loft((0, 0, 0), ((-.25, 1.75 * STUMP, 1.6 * STUMP), (0, 1.5 * STUMP, 1.4 * STUMP), (.10, 1.14 * STUMP, 1.12 * STUMP), (.34, STUMP, STUMP)), "bark", sides=22, tone=1.05, rough=.05, pleats=.05, seed=6)
    shape.turned((0, .335, 0), ((.97 * STUMP, 0), (.95 * STUMP, .012), (.01, .014)), "wood", (0, .05, .03), 22, tone=1.2)
    for n in range(4):
        r = STUMP * (.2 + .2 * n)
        points = [(r * math.sin(k * math.tau / 18), .354, r * math.cos(k * math.tau / 18)) for k in range(19)]
        for a, b in zip(points, points[1:]):
            shape.bar(a, b, .004, "dark_wood", 4, 1.1)
    for n in range(5):
        a = n * math.tau / 5 + .4 * (n % 2)
        shape.bar((.9 * STUMP * math.sin(a), .10, .9 * STUMP * math.cos(a)), (2.5 * STUMP * math.sin(a), -.09, 2.5 * STUMP * math.cos(a)), .11, "bark", 8, 1., end=.04)
    return shape


def heap():
    """Cone of gravel."""
    shape = Shape()
    shape.loft((0, 0, 0), ((-1., 5.6, 5.3), (0, 4.3, 4.1), (.9, 3.1, 2.9, .1), (1.8, 1.8, 1.7, .15), (2.5, .8, .75, .2), (2.8, .15, .15, .2)), "gravel", sides=30, rough=.05, seed=3)
    for n in range(26):
        a, r = n * 2.4, 3.6 + .09 * n
        size = .10 + .05 * (n * 7 % 4)
        shape.loft((r * math.sin(a), .05, r * math.cos(a)), ((-size, size * .7, size * .6), (0, size, size * .9), (size * .8, size * .5, size * .5)), "stone", (a, 0, 0), 6, .9 + .06 * (n % 4), rough=.2, seed=n)
    return shape
