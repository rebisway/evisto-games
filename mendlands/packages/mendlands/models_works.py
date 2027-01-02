"""Models of the rust works: halls with their saw-tooth roofs, the foundry, the chimney, the gasometer, a gantry crane, the parts of the halls
which are used again, the conveyors, the battery, the wheel and the stones of the canal."""
import math
from random import Random

from .models_yard import FEET, stakes
from .shapes import Shape, wavy

LONG, DEEP, HIGH = 24., 14., 6.2        # metres of a hall: along x, along z, and up to its gutters
TEETH = 4                               # of its roof
PIECE = 4.                              # metres of a piece of conveyor, as in belts.py
TABLE = .92                             # height of its belt


def sheeting(shape, a, b, low, high, paint, tone=1., holes=(), step=2.):
    """A wall of corrugated sheets from a point to another one, without the numbers of `holes`."""
    (x0, z0), (x1, z1) = a, b
    long = math.hypot(x1 - x0, z1 - z0)
    along = (x1 - x0) / long, (z1 - z0) / long
    count = round(long / step)
    for n in range(count):
        if n in holes:
            continue
        x, z = x0 + along[0] * step * n, z0 + along[1] * step * n
        shape.sheet(wavy((x, low, z), (0, high - low, 0), (along[0] * step, 0, along[1] * step), (along[1], 0, -along[0]), 7, .025), 28, 2, paint if (n * 7) % 5 else "rust", tone * (.9 + .05 * (n * 3 % 5)), .01)


def hall(mended, name, paint):
    """A steel frame, walls of brick then of sheets, and a saw-tooth roof with glass on its steep sides. `mended`: glass and doors are back."""
    shape, rng = Shape(), Random(len(name) * 7 + 1)
    x, z = LONG / 2, DEEP / 2
    for n in range(7):
        for side in (-1, 1):
            shape.box((-x + n * LONG / 6, HIGH / 2, side * z), (.28, HIGH + .6, .28), "green_paint" if mended else "rust", tone=1.)
    gate = 3.2              # half width of the gate, in front
    for a, b in (((-x, -z), (x, -z)), ((-x, -z), (-x, z)), ((x, -z), (x, z)), ((-x, z), (-gate, z)), ((gate, z), (x, z))):
        long = math.dist(a, b)
        middle = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        turn = math.atan2(b[0] - a[0], b[1] - a[1])
        shape.box((middle[0], .75, middle[1]), (.32, 2.1, long), "brick", (turn, 0, 0), .82)
        for n in range(int(long / 2)):          # bricks which stand out
            t = (n + .5) / int(long / 2) - .5
            shape.box((middle[0] + long * t * math.sin(turn), 1.2 + .3 * (n % 2), middle[1] + long * t * math.cos(turn)), (.35, .12, .9), "brick", (turn, 0, 0), .95)
    holes = () if mended else (1, 4, 9)
    sheeting(shape, (x, -z), (-x, -z), 1.8, HIGH, paint, 1., holes)
    sheeting(shape, (-x, -z), (-x, z), 1.8, HIGH, paint, .95, holes[:1])
    sheeting(shape, (x, z), (x, -z), 1.8, HIGH, paint, .95, holes[1:2])
    sheeting(shape, (-x, z), (-gate - .8, z), 1.8, HIGH, paint, 1.05, holes[:1])
    sheeting(shape, (gate + .8, z), (x, z), 1.8, HIGH, paint, 1.05, holes[1:2])
    shape.box((0, HIGH - .55, z), (2 * gate + 1.8, 1.1, .2), paint, tone=.9)
    for side in (-1, 1):        # the gate: on its rail, or fallen aside
        if mended:
            shape.box((side * (gate + 1.5), 2.5, z + .28), (3., 4.6, .10), "green_paint", tone=1.1)
        elif side > 0:
            shape.box((gate + 1.2, 2.2, z + .45), (3., 4.5, .09), "rust", (0, -.10, .06), .95)
    wide = LONG / TEETH
    for n in range(TEETH):
        left = -x + n * wide
        slope = math.atan2(2.1, wide - .3)
        for k in range(7):      # a slope of sheets, some of them gone
            if not mended and rng.random() < .2:
                continue
            at = -z + DEEP * (k + .5) / 7
            shape.box((left + wide / 2 + .15, HIGH + 1.15, at), (math.hypot(wide, 2.1), .05, DEEP / 7 - .03), ("tin" if mended else "rust") if (n + k) % 3 else paint, (0, 0, -slope), .9 + .05 * ((n + 2 * k) % 4))
        for k in range(9):      # the glass of the steep side
            at = -z + DEEP * (k + .5) / 9
            shape.box((left + .1, HIGH + 1.15, -z + DEEP * k / 9), (.10, 2.2, .08), "steel", (0, 0, -.1), .8)
            if mended or rng.random() < .45:
                shape.box((left + .1, HIGH + 1.15, at), (.04, 2., DEEP / 9 - .1), "glass", (0, 0, -.1), 1.3 if mended else .9)
    shape.box((0, .02, 0), (LONG - .4, .10, DEEP - .4), "concrete", tone=.8)
    for n in range(5):          # what is seen through the gate
        shape.box((-6 + 3 * n, .8, -3.), (1.6, 1.5, 1.1), ("green_paint", "rust", "steel")[n % 3], (.1 * (n % 3 - 1), 0, 0), .8)
    return shape


def machine_hall():
    return hall(False, "machine", "green_paint")


def machine_hall_mended():
    return hall(True, "machine", "green_paint")


def sorting_hall():
    return hall(False, "sort", "blue_paint")


def sorting_hall_mended():
    return hall(True, "sort", "blue_paint")


def lodging_hall():
    return hall(False, "lodge", "tin")


def lodging_hall_mended():
    return hall(True, "lodge", "tin")


def foundry():
    """A blast furnace in its frame, its hot stoves and the large pipe which comes down from its top."""
    shape = Shape()
    shape.turned((0, 0, 0), ((4.2, 0), (4.1, 1.6), (3.5, 3.), (3.8, 6.), (3.0, 11.), (1.9, 14.), (1.8, 15.2)), "rust", sides=28, tone=.95)
    for y, r in ((2.1, 4.05), (6.2, 3.95), (9., 3.5), (12., 2.75)):
        shape.turned((0, y, 0), ((r, 0), (r + .16, .05), (r + .16, .35), (r, .4)), "steel", sides=28, tone=.75)
    for x in (-4.6, 4.6):
        for z in (-4.6, 4.6):
            shape.beam((x, -.3, z), (.55 * x, 15.5, .55 * z), .42, "rust", .85)
    for y in (4., 8., 12.):
        k = 4.6 * (1 - .45 * y / 15.5)
        for a, b in (((-k, -k), (k, -k)), ((k, -k), (k, k)), ((k, k), (-k, k)), ((-k, k), (-k, -k))):
            shape.beam((a[0], y, a[1]), (b[0], y, b[1]), .24, "rust", .95)
            shape.beam((a[0], y + 1., a[1]), (b[0], y + 1., b[1]), .06, "yellow_paint")
    shape.box((0, 15.9, 0), (5.6, .25, 5.6), "rust", tone=.9)
    for n in range(3):                  # the stoves
        at = -9.2, 0, -5. + 5. * n
        shape.turned(at, ((1.75, -.3), (1.75, 9.5 + .2 * n), (1.3, 10.6), (.3, 11.2)), ("rust", "steel", "rust")[n], sides=22, tone=.9)
        for y in (2.4, 5., 7.6):
            shape.turned((at[0], y, at[2]), ((1.75, 0), (1.83, .05), (1.83, .2), (1.75, .25)), "rust", sides=22, tone=.7)
    path = (0, 15.2, 0), (0, 18.6, 0), (-4.5, 17.6, 0), (-7.4, 12.4, 0), (-7.4, 4., 0)
    for a, b in zip(path, path[1:]):
        shape.bar(a, b, .62, "rust", 16, 1.05)
        shape.turned((b[0], b[1] - .6, b[2]), ((.3, 0), (.68, .25), (.68, .95), (.3, 1.2)), "rust", sides=16, tone=.95)
    shape.box((5.6, 1.6, 0), (4.4, 3.4, 5.5), "brick", tone=.8)
    shape.box((5.6, 3.5, 0), (5., .2, 6.1), "rust", (0, 0, -.08), 1.)
    return shape


def chimney():
    """A tall chimney of bricks with its iron rings, its top broken."""
    shape = Shape()
    shape.box((0, 1., 0), (5., 2.6, 5.), "brick", tone=.8)
    shape.turned((0, 2.2, 0), ((2.05, 0), (1.9, 5.), (1.62, 16.), (1.34, 27.), (1.45, 27.3), (1.45, 28.), (1.15, 28.1)), "brick", sides=26, tone=.95, rough=.01)
    for n in range(8):
        y = 4.5 + 3.1 * n
        r = 2.05 - .71 * y / 28
        shape.turned((0, 2.2 + y, 0), ((r, 0), (r + .07, .02), (r + .07, .16), (r, .18)), "rust", sides=26, tone=.7)
    for n in range(36):
        y = 3. + .74 * n
        r = 2.10 - .71 * (y - 2.2) / 28
        shape.bar((-.25, y, r + .18), (.25, y, r + .18), .025, "rust", 5)
    for side in (-1, 1):
        shape.bar((side * .25, 2.6, 2.3), (side * .25, 29.6, 1.62), .03, "rust", 5)
    for n in range(7):                  # bricks fallen at its foot
        shape.box((2.9 + .4 * math.sin(3 * n), .1, 1.6 - .5 * n), (.5, .25, .3), "brick", (n, .2, 0), .9)
    return shape


def gasometer():
    """A tank of steel between its guides, half sunk."""
    shape = Shape()
    shape.turned((0, 0, 0), ((6.4, -.4), (6.4, 5.4), (6.1, 5.9), (3.2, 7.1), (.2, 7.5)), "rust", sides=40, tone=1., rough=.006)
    for y in (1.5, 3.2, 4.9):
        shape.turned((0, y, 0), ((6.4, 0), (6.5, .04), (6.5, .22), (6.4, .26)), "steel", sides=40, tone=.7)
    top = []
    for n in range(10):
        a = n * math.tau / 10
        x, z = 7.2 * math.sin(a), 7.2 * math.cos(a)
        shape.box((x, 5.4, z), (.34, 11.4, .34), "rust", (a, 0, 0), .8)
        top.append((x, 11., z))
    for a, b in zip(top, top[1:] + top[:1]):
        shape.beam(a, b, .22, "rust", .9)
        shape.beam((a[0], 6.6, a[2]), (b[0], 6.6, b[2]), .16, "rust", .85)
        shape.beam((a[0], 6.6, a[2]), b, .07, "rust", .8)
    return shape


def portal():
    """A gantry crane which straddles the yard, its hook still hanging."""
    shape = Shape()
    for x in (-9.5, 9.5):
        for z in (-2.4, 2.4):
            shape.beam((x, -.2, z), (x, 8.6, .35 * z), .36, "yellow_paint", .85)
        shape.beam((x, .5, -2.4), (x, .5, 2.4), .34, "yellow_paint", .8)
        shape.beam((x, 4.4, -1.6), (x, 4.4, 1.6), .22, "rust")
        for z in (-2.1, 2.1):
            shape.turned((x - .14, .18, z), ((.34, 0), (.34, .28)), "rust", (math.pi / 2, math.pi / 2, 0), 16, tone=.8)
    for z in (-.8, .8):
        shape.beam((-11.2, 8.7, z), (11.2, 8.7, z), .30, "yellow_paint", .95)
        shape.beam((-11.2, 9.9, z), (11.2, 9.9, z), .20, "rust", .95)
        for n in range(12):
            a = -11. + 1.83 * n
            shape.beam((a, 8.7 if n % 2 else 9.9, z), (a + 1.83, 9.9 if n % 2 else 8.7, z), .12, "rust", .9)
    shape.box((3.1, 9.2, 0), (1.9, 1.1, 1.9), "steel", tone=.8)
    for x in (2.8, 3.4):
        shape.bar((x, 8.7, 0), (3.1, 3.6, 0), .03, "soot", 6)
    shape.box((3.1, 3.4, 0), (.5, .7, .3), "yellow_paint", tone=.9)
    shape.turned((3.1, 2.8, -.04), ((.20, 0), (.28, .02), (.28, .09), (.20, .1)), "steel", (0, math.pi / 2, 0), 16, tone=.7)
    shape.box((-8.1, 7.2, 1.3), (1.8, 2., 1.7), "green_paint", tone=.9)
    shape.box((-8.1, 7.5, 2.17), (1.4, .9, .05), "glass")
    return shape


def panels(tone):
    shape = Shape()
    for row in range(2):
        z = -2.1 + 4.2 * row
        for n in range(4):
            x = -5.1 + 3.4 * n
            for side in (-1.3, 1.3):
                shape.bar((x + side, -.2, z + .9), (x + side, .7, z + .9), .05, "steel", 7)
                shape.bar((x + side, -.2, z - .9), (x + side, 1.75, z - .9), .05, "steel", 7)
            broken = tone < 1 and (n + 2 * row) % 3 == 1
            shape.box((x, 1.25, z), (3.1, .07, 2.3), "steel", (0, -.5 if not broken else -.25, .0 if not broken else .12), .8)
            for i in range(4):
                for j in range(2):
                    if broken and (i + j) % 2:
                        continue
                    a, b = -1.15 + .77 * i, -.55 + 1.1 * j
                    shape.box((x + a, 1.25 + .05 + b * -.48, z + b * .88), (.72, .03, 1.02), "glass" if tone < 1 else "blue", (0, -.5 if not broken else -.25, 0), tone)
    shape.box((6.9, .6, 1.4), (.9, 1.4, .6), "green_paint", tone=.9)
    return shape


def old_panels():
    return panels(.8)


def old_panels_mended():
    return panels(.75 + .3)


# --- what is used again

def porch(shape, paint, tone=1.):
    """The roof on posts which goes out of a hall, and its floor."""
    shape.box((0, .05, 0), (10., .30, 4.), "concrete", tone=1.)
    for x in (-4.8, 0, 4.8):
        shape.box((x, 1.5, 1.8), (.14, 3., .14), "green_paint")
        shape.beam((x, 3., 1.9), (x, 3.7, -2.), .12, "green_paint")
    for n in range(8):
        shape.box((-4.55 + 1.3 * n, 3.42, -.05), (1.26, .04, 4.2), paint if n % 2 else "tin", (0, .177, 0), tone * (.95 + .05 * (n % 3)))


def recycler():
    """The recycling centre: a hopper, a sieve, a belt and its bins."""
    shape = Shape()
    porch(shape, "blue_paint")
    shape.loft((-3.4, .9, -.4), ((0, .45, .45), (.5, .6, .6), (1.3, 1.15, 1.05)), "yellow_paint", sides=4, square=.4, ends=False)
    for x in (-4., -2.8):
        for z in (-.9, .1):
            shape.bar((x, .1, z), (x, 1.3, z), .05, "steel", 7)
    shape.turned((-2.5, 1.15, -.4), ((.62, 0), (.62, 2.9)), "steel", (math.pi / 2, math.pi / 2 + .12, 0), 22, tone=.9)
    for n in range(5):
        shape.turned((-2.3 + .62 * n, 1.14 - .075 * n, -.4), ((.63, 0), (.67, .01), (.67, .07), (.63, .08)), "rust", (math.pi / 2, math.pi / 2 + .12, 0), 22)
    shape.box((2., .95, -.4), (4.4, .10, .7), "soot", tone=1.1)
    for z in (-.79, -.01):
        shape.box((2., .95, z), (4.5, .22, .06), "yellow_paint")
    for x in (.3, 2., 3.8):
        shape.box((x, .5, -.4), (.1, .9, .6), "steel")
    for n, paint in enumerate(("rust", "wood", "bottle", "blue")):
        x = .5 + 1.15 * n
        shape.box((x, .55, .95), (1., .8, .8), "green_paint", tone=.8)
        shape.box((x, .93, .95), (.88, .08, .68), paint, tone=1.1)
    shape.box((-4.5, 1.1, 1.1), (.5, 1.6, .4), "green_paint", tone=1.1)
    shape.box((-4.5, 1.45, 1.32), (.3, .3, .04), "yellow_paint", tone=1.2)
    return shape


def mechanic():
    """The mechanical workshop: a lathe, a drill, a bench with its vice, and an engine on its stand."""
    shape = Shape()
    porch(shape, "green_paint")
    shape.box((-3.1, .55, -.5), (2.6, .75, .7), "green_paint", tone=.95)
    shape.box((-4.1, 1.15, -.5), (.7, .6, .65), "green_paint", tone=1.05)
    shape.turned((-3.75, 1.2, -.5), ((.24, 0), (.24, .2), (.09, .22), (.09, 1.2)), "steel", (math.pi / 2, math.pi / 2, 0), 18)
    shape.box((-2.1, 1.1, -.5), (.4, .45, .5), "steel", tone=.9)
    shape.box((-.3, .45, -.9), (.7, .6, .6), "green_paint", tone=.9)
    shape.bar((-.3, .7, -1.1), (-.3, 2.1, -1.1), .07, "steel", 10)
    shape.box((-.3, 1.9, -.85), (.4, .5, .7), "green_paint", tone=1.1)
    shape.bar((-.3, 1.65, -.62), (-.3, 1.15, -.62), .025, "steel", 7)
    shape.box((2.3, .98, -1.2), (3.2, .10, .8), "wood", tone=1.05)
    for x in (.9, 3.7):
        shape.box((x, .5, -1.2), (.12, .9, .7), "dark_wood")
    shape.box((1.3, 1.14, -.95), (.28, .24, .42), "steel", tone=.8)
    for n in range(7):                  # tools on their board
        shape.box((1.1 + .38 * n, 1.9, -1.72), (.06, .42 - .04 * (n % 3), .04), "steel" if n % 2 else "wood")
    shape.box((2.3, 1.9, -1.78), (3., .9, .05), "old_wood")
    shape.box((3.3, .62, .8), (1., .5, .6), "rust", tone=1.)
    shape.turned((2.75, .68, .8), ((.30, 0), (.30, .08)), "steel", (math.pi / 2, math.pi / 2, 0), 18)
    for n in range(3):
        shape.turned((3. + .28 * n, .85, .8), ((.10, 0), (.10, .26)), "steel", sides=12, tone=.8)
    return shape


def quarters():
    """The entrance of the lodgings: a long table, the stove of the kitchen, washing on a line, pots of flowers."""
    shape = Shape()
    porch(shape, "tin")
    shape.box((-2.2, .95, .3), (3.4, .07, .9), "wood", tone=1.1)
    for z in (-.55, 1.15):
        shape.box((-2.2, .60, z), (3.4, .06, .30), "wood", tone=.95)
    for x in (-3.5, -.9):
        shape.box((x, .52, .3), (.10, .84, .8), "dark_wood")
        for z in (-.55, 1.15):
            shape.box((x, .38, z), (.08, .42, .26), "dark_wood")
    for n in range(5):
        shape.turned((-3.4 + .6 * n, .985, .3 + .25 * (n % 2 * 2 - 1)), ((.05, 0), (.13, .03), (.14, .06)), "shirt", sides=14, tone=1.3)
    shape.box((2.6, .62, -1.2), (1.5, .9, .8), "soot", tone=1.3)
    for x in (2.3, 2.95):
        shape.turned((x, 1.07, -1.2), ((.20, 0), (.22, .26), (.20, .28)), "steel", sides=16)
    shape.bar((2.05, 1., -1.45), (2.05, 3.9, -1.45), .09, "soot", 12, 1.1)
    shape.bar((1.2, 2.1, 1.75), (4.7, 2.1, 1.75), .012, "rope", 5)
    for n, paint in enumerate(("blanket", "sky", "shirt", "ochre")):
        shape.sheet(lambda u, v, n=n: (1.5 + .8 * n + .55 * u, 2.09 - .75 * v, 1.75 + .05 * math.sin(5 * u + n) * v), 8, 5, paint, 1.1)
    for x in (-4.6, 4.6):
        shape.turned((x, .2, 1.3), ((.16, 0), (.24, .35), (.22, .36)), "ochre", sides=14)
        for n in range(6):
            a = n * 1.05
            shape.bar((x, .5, 1.3), (x + .22 * math.sin(a), .85, 1.3 + .22 * math.cos(a)), .012, "leaf", 5)
            shape.turned((x + .22 * math.sin(a), .84, 1.3 + .22 * math.cos(a)), ((.01, 0), (.06, .03), (.01, .06)), "can", sides=8, tone=1.3)
    return shape


# --- energy

def stakes_battery():
    return stakes(1.7, 1.2)


def battery():
    """A cabinet of cells on a slab, its cables and its gauge."""
    shape = Shape().box((0, FEET / 2 + .1, 0), (3.4, .2 - FEET, 2.4), "concrete")
    for x in (-.85, .85):
        shape.box((x, .95, 0), (1.5, 1.5, 1.3), "green_paint", tone=1.05)
        for n in range(4):
            shape.box((x - .5 + .33 * n, 1.0, .66), (.24, 1.1, .04), "steel", tone=.8 + .05 * (n % 2))
        shape.box((x, 1.74, 0), (1.6, .08, 1.45), "tin")
    for n in range(5):
        shape.box((.05 * 0 - .28 + .14 * n, 1.5, .70), (.10, .16, .03), "leaf" if n < 4 else "soot", tone=1.3)
    for z in (-.3, .3):
        shape.bar((1.6, .9, z), (1.68, .12, z), .04, "soot", 7)
    return shape


def stakes_wheel():
    return stakes(1.9, 1.5)


def wheel():
    """A water wheel in its frame, with the box of its dynamo."""
    shape = Shape()
    for z in (-.95, .35):
        for side in (-1, 1):
            shape.beam((side * 1.5, FEET, z), (side * .12, 1.75, z), .14, "dark_wood")
        shape.beam((-1.2, .5, z), (1.2, .5, z), .10, "dark_wood")
    shape.bar((0, 1.7, -1.15), (0, 1.7, .75), .07, "steel", 12)
    for z in (-.7, .1):
        last = None
        for n in range(17):
            a = n * math.tau / 16
            point = 1.45 * math.sin(a), 1.7 + 1.45 * math.cos(a), z
            if last:
                shape.beam(last, point, .09, "wood", 1.05)
            last = point
        for n in range(8):
            a = n * math.tau / 8
            shape.beam((0, 1.7, z), (1.42 * math.sin(a), 1.7 + 1.42 * math.cos(a), z), .07, "wood", .95)
    for n in range(16):
        a = n * math.tau / 16
        shape.box((1.52 * math.sin(a), 1.7 + 1.52 * math.cos(a), -.3), (.06, .42, .82), "old_wood", (0, 0, -a), 1.05)
    shape.box((.1, 1.45, 1.05), (.9, .8, .6), "green_paint", tone=1.1)
    shape.box((.1, .55, 1.05), (.7, 1., .5), "concrete")
    return shape


# --- conveyors and canal

def belt_piece():
    """Four metres of conveyor, along z."""
    shape = Shape()
    shape.box((0, TABLE, 0), (.62, .05, PIECE), "soot", tone=1.2)
    for x in (-.36, .36):
        shape.box((x, TABLE, 0), (.06, .20, PIECE + .02), "yellow_paint", tone=1.05)
        for z in (-1.4, 1.4):
            shape.box((x, TABLE / 2 - .15, z), (.07, TABLE + .3, .07), "steel")
    for n in range(8):
        shape.bar((-.33, TABLE - .07, -1.75 + .5 * n), (.33, TABLE - .07, -1.75 + .5 * n), .045, "steel", 8, .9)
    for z in (-1.4, 1.4):
        shape.beam((-.36, .32, z), (.36, .32, z), .05, "steel")
    return shape


def coping():
    """Five dressed stones on the bank of the canal, along x."""
    shape = Shape()
    for n in range(5):
        x = -1.72 + .86 * n
        shape.box((x, .02, .01 * (n % 3 - 1)), (.83, .46, .58), "concrete", (.01 * (n % 3 - 1), 0, 0), .95 + .06 * (n * 3 % 4))
    return shape


def silt():
    """What fills the canal: mud, a tyre, a bent sheet."""
    shape = Shape().loft((0, -.15, 0), ((0, 1.7, 1.3), (.22, 1.3, .9), (.36, .5, .4)), "mud", sides=16, rough=.12, seed=4)
    shape.loft((.6, .12, .3), ((0, .30, .30), (.05, .36, .36), (.14, .36, .36), (.19, .30, .30)), "soot", (.3, .35, 0), 18)
    return shape.sheet(lambda u, v: (-1.1 + 1. * u, .16 + .22 * math.sin(2.2 * u), -.5 + .6 * v), 10, 3, "rust")
