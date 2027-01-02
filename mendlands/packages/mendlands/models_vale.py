"""Models of the valley of seeds: its fields and what grows there, the seed bank, the mill and its wheel, the old mill, the bakery, the sluices and what they give."""
import math
from random import Random

from .models_yard import FEET, heap as mound, stakes
from .shapes import Shape

RIDGES = 9              # rows of a field
GAP = 1.04              # metres from one to the next
SOIL = .10              # metres of the soil above the floor
AXLE = 4.45, .62, .1    # middle of the wheel of a mill, from its own: x, height, z
WHEEL = 1.62            # metres of its radius
DOOR = 2.52             # metres from the middle of a mill to its front wall


def wall(shape, a, b, low, high, paint="stone", tone=1., seed=1, thick=.42):
    """A wall of field stones between two points of the ground (x, z): courses whose joints never meet."""
    rng, long = Random(seed), math.dist(a, b)
    heading = math.atan2(b[0] - a[0], b[1] - a[1]) - math.pi / 2
    along = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    shape.box(((a[0] + b[0]) / 2, (low + high) / 2, (a[1] + b[1]) / 2), (long - .3, high - low, thick * .84), "mud", (heading, 0, 0), .95 * tone)
    y = low
    while y < high - .05:
        tall, far = min(rng.uniform(.19, .28), high - y), -rng.uniform(0, .3)
        while far < long:
            wide = rng.uniform(.30, .62)
            left, right = max(0., far), min(long, far + wide)
            if right - left > .06:
                middle = (left + right) / 2
                shape.box((a[0] + along[0] * middle, y + tall / 2, a[1] + along[1] * middle), (right - left - .025, tall - .025, thick + rng.uniform(-.03, .04)), paint,
                          (heading, rng.uniform(-.015, .015), rng.uniform(-.01, .01)), tone * rng.uniform(.86, 1.16))
            far += wide
        y += tall


def tiles(shape, low, high, long, seed=3, kept=lambda x, along: True):
    """A side of a roof: low edge and ridge (y, z), and its length along x. Curved tiles row above row."""
    rng = Random(seed)
    climb = math.dist(low, high)
    lean = math.atan2(high[0] - low[0], -(high[1] - low[1]))
    rows, columns = round(climb / .30), round(long / .30)
    for row in range(rows):
        t = (row + .35) / rows
        y, z = low[0] + (high[0] - low[0]) * t + .012 * (row % 2), low[1] + (high[1] - low[1]) * t
        for column in range(columns):
            x = -long / 2 + long * (column + .5) / columns
            if kept(x, t):
                shape.box((x, y + .035 * (column % 2), z), (.29, .035, .40), "brick", (0, -lean if low[1] > high[1] else lean - math.pi, rng.uniform(-.05, .05)), rng.uniform(.95, 1.3))


# --- the fields

def stakes_field():
    return stakes(5., 5.)


def field():
    """Ploughed soil in ridges, edged with a low hurdle and a few stones."""
    shape = Shape()

    def soil(u, v):
        x, z = -4.9 + 9.8 * v, -4.9 + 9.8 * u
        edge = min(1., 2.2 * min(4.9 - abs(x), 4.9 - abs(z)))
        clod = .016 * math.sin(7.3 * x + 4.1 * z) + .013 * math.sin(15.1 * x - 9.7 * z)
        return x, SOIL - 1.15 * (1 - edge) + edge * (.07 * math.cos(math.tau * z / GAP) + clod), z
    shape.sheet(soil, 56, 14, "soil", 1.34)
    for n in range(22):
        a = n * math.tau / 22
        side = max(abs(math.sin(a)), abs(math.cos(a)))
        x, z = 4.95 * math.sin(a) / side, 4.95 * math.cos(a) / side
        if abs(x) < 1.1 and z > 0:
            continue            # where one comes in
        shape.bar((x, FEET - .4, z), (x + .02, .52 + .05 * (n % 3), z), .035, "wood", 7, .9 + .05 * (n % 4))
    for side in (-1, 1):
        for y in (.20, .40):
            shape.beam((side * 4.95, y, -4.95), (side * 4.95, y + .03, 4.95), .045, "old_wood", 1.05)
        shape.beam((-4.95, .2 + .1 * side, -4.95), (4.95, .22 + .1 * side, -4.95), .045, "old_wood", 1.)
        shape.beam((side * 1.3, .2, 4.95), (side * 4.95, .22, 4.95), .045, "old_wood", .95)
        shape.beam((side * 1.3, .4, 4.95), (side * 4.95, .43, 4.95), .045, "old_wood", 1.05)
    return shape


def ears(paint, head, tall, seed, beard, stems=6):
    """A tuft of a cereal: bent stems, leaves, and ears with their beards."""
    shape, rng = Shape(), Random(seed)
    for n in range(stems):
        a, r = n * 2.4, .05 + .045 * n
        x, z, high = r * math.sin(a), r * math.cos(a), tall * rng.uniform(.84, 1.08)
        bend = .10 * tall, rng.uniform(0, math.tau)
        dx, dz = bend[0] * math.sin(bend[1]), bend[0] * math.cos(bend[1])
        shape.bar((x, -.04, z), (x + .3 * dx, .6 * high, z + .3 * dz), .0085, paint, 4, rng.uniform(.9, 1.15))
        shape.bar((x + .3 * dx, .6 * high, z + .3 * dz), (x + dx, high, z + dz), .0065, paint, 4, rng.uniform(.95, 1.2))
        for k in (.25, .5)[n % 2:]:
            turn = a + 2.2 * k * 7
            shape.bar((x + .3 * dx * k, k * high, z + .3 * dz * k), (x + .17 * math.sin(turn), k * high + .10, z + .17 * math.cos(turn)), .013, paint, 4, rng.uniform(.8, 1.05), end=.003)
        if head:
            shape.loft((x + dx, high - .01, z + dz), ((0, .010, .010), (.05, .024, .018), (.125, .006, .005)), head, (bend[1], .35, 0), 5, rng.uniform(1., 1.25))
            for k in range(beard):
                turn = bend[1] + (k - (beard - 1) / 2) * .5
                shape.bar((x + dx, high + .07, z + dz), (x + dx + .09 * math.sin(turn), high + .21, z + dz + .09 * math.cos(turn)), .0028, head, 3, 1.3, end=.001)
    return shape


def cereal_green():
    return ears("leaf", "cabbage", .80, 5, 0)


def cereal_gold():
    return ears("straw", "straw", .86, 9, 2)


def cereal_young():
    return ears("leaf", None, .34, 7, 0, 6)


def lentil():
    """A low plant with small leaves and a few pods."""
    shape, rng = Shape(), Random(12)
    for n in range(7):
        a, lean = n * 2.4, rng.uniform(.10, .22)
        tip = lean * math.sin(a), .30 * rng.uniform(.8, 1.15), lean * math.cos(a)
        shape.bar((0, -.03, 0), tip, .006, "leaf", 4, .9)
        for k in range(1, 6):
            t, side = k / 5, a + 1.4 * (-1) ** k
            at = tuple(v * t for v in tip)
            shape.bar(at, (at[0] + .09 * math.sin(side), at[1] + .03, at[2] + .09 * math.cos(side)), .018, "leaf", 4, rng.uniform(.95, 1.3), end=.004)
        if n % 2:
            shape.bar(tip, (tip[0] + .05, tip[1] - .05, tip[2]), .012, "straw", 5, 1.1, end=.004)
    return shape


# --- the places

def stakes_seed_bank():
    return stakes(2.1, 1.7)


def jar(shape, at, kind):
    shape.turned(at, ((.055, 0), (.062, .02), (.062, .13), (.045, .155), (.045, .17)), kind, sides=10, tone=1.15)
    shape.turned((at[0], at[1] + .168, at[2]), ((.05, 0), (.05, .022)), "rust", sides=10, tone=1.2)


def seed_bank():
    """A small store on stone feet, so that no mouse comes in, its front open on shelves of labelled jars."""
    shape = Shape()
    for x in (-1.55, 1.55):
        for z in (-1.1, 1.1):
            shape.turned((x, FEET, z), ((.20, 0), (.17, .95)), "stone", sides=12)
            shape.turned((x, .24, z), ((.30, 0), (.27, .09)), "stone", sides=14, tone=1.1)
    shape.box((0, .42, 0), (3.7, .14, 2.8), "dark_wood")
    for n in range(12):
        shape.box((-1.69 + .307 * n, .51, 0), (.29, .04, 2.75), "wood", tone=.92 + .05 * (n * 5 % 4))
    for side in (-1, 1):
        for n in range(7):
            shape.box((side * 1.74, .68 + .25 * n, 0), (.05, .235, 2.6), "old_wood", tone=.95 + .05 * (n * 3 % 4))
        for z in (-1.28, 1.28):
            shape.box((side * 1.74, 1.45, z), (.12, 1.95, .12), "dark_wood")
    for n in range(7):
        shape.box((0, .68 + .25 * n, -1.28), (3.5, .235, .05), "old_wood", tone=.92 + .05 * (n * 3 % 4))
    for row, y in enumerate((.92, 1.36, 1.80)):
        shape.box((-.55, y, -.95), (2.2, .04, .42), "wood", tone=1.1)
        for n in range(11):
            jar(shape, (-1.5 + .19 * n, y + .02, -.93 + .03 * (n % 2)), ("bottle", "straw", "ochre", "carrot", "leaf")[(n * 3 + row) % 5])
    shape.box((1.15, .98, -.7), (.95, .06, .9), "wood", tone=1.05)
    for x in (.75, 1.55):
        shape.box((x, .74, -.4), (.07, .46, .07), "dark_wood")
    shape.box((1.15, 1.06, -.65), (.5, .08, .36), "old_wood")
    for n in range(8):
        shape.bar((.98 + .05 * n, 1.08, -.72), (.98 + .05 * n + .02, 1.34, -.70 + .02 * (n % 3)), .006, "straw", 4, 1.2)
    for side in (-1, 1):            # a roof of planks under straw
        shape.box((0, 2.72, side * .78), (4.3, .07, 1.9), "old_wood", (0, side * .42, 0))
        for n in range(30):
            x = -2.1 + 4.2 * n / 29
            shape.beam((x, 3.12, side * .02), (x + .03 * (n % 3 - 1), 2.30, side * 1.72), .15, "straw", .85 + .07 * (n * 5 % 5))
    shape.box((1.35, 2.12, 1.33), (.9, .30, .04), "wood", tone=1.2)
    for n in range(3):
        shape.bar((1.1 + .25 * n, 2.02, 1.36), (1.1 + .25 * n, 2.2, 1.36), .016, "leaf", 5, 1.2, end=.004)
    for k in range(2):
        shape.box((0, .05 + .2 * k, 1.68 - .24 * k), (1.1, .07, .30), "wood")
    return shape


def stakes_mill():
    return stakes(2.4, 2.5)


def house(shape, top, seed):
    """The four walls of a mill around its door and its window, `top` being their height."""
    for a, b, n in (((-2.2, -2.3), (2.2, -2.3), 1), ((-2.2, 2.3), (-2.2, -2.3), 2), ((2.2, -2.3), (2.2, 2.3), 3)):
        wall(shape, a, b, FEET - .5, top, seed=seed + n)
    wall(shape, (-2.2, 2.3), (-.62, 2.3), FEET - .5, top, seed=seed + 4)
    wall(shape, (.62, 2.3), (2.2, 2.3), FEET - .5, top, seed=seed + 5)
    wall(shape, (-.62, 2.3), (.62, 2.3), FEET - .5, .06, seed=seed + 6)


def mill():
    """Walls of stone, a roof of tiles, a door of planks, sacks beside it, and the shaft of the wheel, which is a model of its own."""
    shape = Shape()
    house(shape, 2.55, 20)
    wall(shape, (-.62, 2.3), (.62, 2.3), 2.15, 2.55, seed=31)
    shape.box((0, 2.14, 2.34), (1.55, .16, .48), "dark_wood")
    for side in (-1, 1):            # gables
        for n in range(6):
            half = 2.3 * (1 - (n + .5) / 6.4)
            wall(shape, (side * 2.2, -half), (side * 2.2, half), 2.55 + .26 * n, 2.81 + .26 * n, seed=40 + n, thick=.38)
        tiles(shape, (2.42, side * 2.72), (4.28, 0), 5.1, 5 + side)
    shape.box((0, 4.33, 0), (5.1, .10, .26), "brick", tone=1.2)
    for n in range(5):
        shape.box((-.46 + .23 * n, 1.08, 2.28), (.22, 2.0, .06), "wood", tone=.9 + .07 * (n * 3 % 4))
    for y in (.5, 1.65):
        shape.box((0, y, 2.33), (1.1, .12, .04), "dark_wood")
    shape.turned((.36, 1.05, 2.38), ((.03, 0), (.035, .05)), "rust", (0, 1.57, 0), 10)
    shape.box((-1.4, 1.5, 2.54), (.62, .7, .03), "glass")
    for x in (-1.74, -1.4, -1.06):
        shape.box((x, 1.5, 2.56), (.05, .78, .05), "wood", tone=1.1)
    for y in (1.13, 1.5, 1.87):
        shape.box((-1.4, y, 2.56), (.74, .05, .05), "wood", tone=1.1)
    x, y, z = AXLE
    shape.bar((1.9, y, z), (x + .75, y, z), .11, "dark_wood", 12)
    shape.box((x + .78, y - .2, z), (.16, .9, .34), "dark_wood")
    for side in (-1, 1):
        shape.beam((x + .78, FEET - .9, z + side * .8), (x + .78, y, z), .15, "dark_wood")
    shape.box((x - .9, y - .18, z), (.5, .22, .5), "stone")
    # an old millstone against the wall, and a step
    shape.turned((1.62, .46, 2.66), ((.50, 0), (.52, .04), (.52, .15), (.50, .18)), "stone", (0, 1.38, 0), 28, tone=1.12)
    shape.turned((1.62, .49, 2.83), ((.08, 0), (.08, .02)), "soot", (0, 1.38, 0), 12)
    shape.box((0, .0, 2.72), (1.5, .2, .5), "stone", tone=1.08)
    return shape


def mill_wheel(whole=True):
    """The wheel, around its axle along x: two rims, their spokes and the paddles."""
    shape, rng = Shape(), Random(6)
    gone = () if whole else (2, 3, 4, 9, 10)
    for x in (-.42, .42):
        for n in range(20):
            if not whole and n in (3, 4, 5, 6):
                continue
            a, b = (k * math.tau / 20 for k in (n, n + 1))
            shape.beam((x, WHEEL * math.cos(a), WHEEL * math.sin(a)), (x, WHEEL * math.cos(b), WHEEL * math.sin(b)), .12, "wood" if whole else "old_wood", .9 + .05 * (n % 4))
        for n in range(8):
            a = n * math.tau / 8
            if whole or n not in (1, 2, 5):
                shape.beam((x, 0, 0), (x, (WHEEL - .05) * math.cos(a), (WHEEL - .05) * math.sin(a)), .09, "wood" if whole else "old_wood", .95)
    shape.bar((-.55, 0, 0), (.55, 0, 0), .17, "dark_wood", 14)
    for n in range(16):
        if n not in gone:
            a = n * math.tau / 16
            shape.box((0, (WHEEL + .02) * math.cos(a), (WHEEL + .02) * math.sin(a)), (.86, .44, .05), "old_wood", (0, a, 0), rng.uniform(.9, 1.2))
    return shape


def old_mill():
    """The same house without its roof: fallen stones, three rafters, and what is left of the wheel."""
    shape, rng = Shape(), Random(17)
    for a, b, tops, n in (((-2.2, -2.3), (2.2, -2.3), (2.5, 2.1, 1.5), 1), ((-2.2, 2.3), (-2.2, -2.3), (1.2, 1.9, 2.5), 2), ((2.2, -2.3), (2.2, 2.3), (1.6, 2.3, 2.5), 3), ((.62, 2.3), (2.2, 2.3), (2.2, 2.5, 2.5), 5), ((-2.2, 2.3), (-.62, 2.3), (1.1, .8, .5), 4)):
        for k, top in enumerate(tops):      # a broken top
            p, q = (tuple(u + (v - u) * t for u, v in zip(a, b)) for t in (k / 3, (k + 1) / 3))
            wall(shape, p, q, FEET - .5, top, tone=.9, seed=60 + 7 * n + k)
    for x, high in ((1.7, 4.1), (.5, 3.7), (-.9, 3.)):
        shape.beam((x, 2.1, -2.2), (x + .15, high, .1), .14, "old_wood", .85)
    shape.beam((1.75, 4.05, .1), (-.1, 3.5, .1), .14, "old_wood", .8)
    for n in range(26):
        a, r = n * 2.4, .5 + .32 * math.sqrt(n)
        x, z = -1. + r * math.sin(a), 2.4 + .8 * r * math.cos(a)
        shape.box((x, .02 + .05 * rng.random(), z), (rng.uniform(.25, .5), rng.uniform(.16, .26), rng.uniform(.2, .36)), "stone" if n % 4 else "brick", (rng.uniform(0, 6), rng.uniform(-.4, .4), rng.uniform(-.3, .3)), rng.uniform(.85, 1.1))
    x, y, z = AXLE
    shape.bar((1.9, y, z), (x + .6, y - .45, z), .11, "dark_wood", 12)
    v = mill_wheel(False).vertices
    c, s = math.cos(.22), math.sin(.22)
    shape.parts.append(len(shape.vertices))
    for n in range(0, len(v), 8):       # the wheel leans in its dry bed
        shape.vertices.extend((x + v[n] * c - v[n + 1] * s, y - .35 + v[n] * s + v[n + 1] * c, z + v[n + 2], v[n + 3] * c - v[n + 4] * s, v[n + 3] * s + v[n + 4] * c, *v[n + 5:n + 8]))
    shape.turned((-1.5, .45, 2.9), ((.50, 0), (.52, .04), (.52, .15), (.50, .18)), "stone", (.4, 1.2, 0), 28)
    return shape


def stakes_bakery():
    return stakes(2.5, 1.9)


def bakery():
    """A dome of clay and brick on its stone base, its chimney, a table to knead, under a roof on posts."""
    shape = Shape()
    for a, b, n in (((-2.1, -1.35), (.5, -1.35), 1), ((-2.1, .65), (-2.1, -1.35), 2), ((.5, -1.35), (.5, .65), 3), ((-2.1, .65), (.5, .65), 4)):
        wall(shape, a, b, FEET, .80, seed=80 + n, thick=.34)
    shape.box((-.8, .84, -.35), (2.9, .10, 2.3), "stone", tone=1.1)
    shape.loft((-.8, .86, -.45), ((0, 1.18, .98), (.35, 1.14, .94), (.70, .92, .76), (.95, .56, .46), (1.06, .1, .08)), "mud", sides=26, tone=1.22, rough=.02, seed=5)
    for n in range(11):         # the arch of its mouth
        a = -math.pi / 2 + math.pi * n / 10
        shape.box((-.8 + .46 * math.sin(a), .92 + .42 * math.cos(a), .56), (.13, .20, .26), "brick", (0, 0, -a), 1. + .06 * (n % 3))
    shape.box((-.8, 1.06, .54), (.74, .44, .1), "soot", tone=.7)
    shape.box((-.8, .93, .62), (.5, .07, .06), "ember", tone=1.)
    shape.turned((-.8, 1.72, -.9), ((.20, 0), (.18, 1.9), (.24, 1.94), (.24, 2.04)), "brick", sides=14, tone=1.1)
    for x in (-2.35, 2.35):
        for z in (-1.7, 1.6):
            shape.box((x, 1.2 + FEET / 2, z), (.14, 2.5 - FEET - .1, .14), "dark_wood")
    for z, y in ((-1.7, 2.42), (1.6, 2.42)):
        shape.beam((-2.5, y, z), (2.5, y, z), .14, "dark_wood", 1.05)
    for side in (-1, 1):
        for n in range(17):
            x = -2.64 + .33 * n
            if side < 0 and abs(x + .8) < .35:
                continue            # the chimney goes through
            shape.box((x, 2.86, side * .98), (.32, .045, 2.15), "tin" if n * 7 % 5 else "rust", (0, side * .40, 0), .9 + .06 * (n % 3))
    shape.box((1.5, .82, .1), (1.15, .09, 1.9), "wood", tone=1.1)
    for x in (1.02, 1.98):
        for z in (-.7, .9):
            shape.box((x, .40 + FEET / 2, z), (.09, .8 - FEET, .09), "dark_wood")
    for n in range(5):
        shape.loft((1.28 + .42 * (n % 2), .86, -.55 + .33 * n), ((0, .13, .10), (.06, .155, .12), (.12, .09, .07), (.14, .02, .02)), "ochre", (.4 * n, 0, 0), 12, 1.2)
    shape.bar((.72, .1, 1.2), (.62, 2.0, .78), .02, "wood", 8)
    shape.box((.60, 2.12, .74), (.24, .34, .025), "wood", (0, .2, 0), 1.1)
    for n in range(12):             # its wood
        shape.bar((2.05 - .13 * (n % 4) - .06 * (n // 4 % 2), .10 + .13 * (n // 4), -1.5), (2.05 - .13 * (n % 4) - .06 * (n // 4 % 2), .11 + .13 * (n // 4), -.85), .062, "bark", 8, .9 + .06 * (n % 4))
    return shape


def sluice():
    """A gate of planks between two posts of stone, with its screw and a gauge."""
    shape = Shape()
    for side in (-1, 1):
        shape.box((side * .72, .45 + FEET / 2, 0), (.30, 1.5 - FEET, .42), "stone", tone=.95 + .1 * (side > 0))
    shape.box((0, 1.28, 0), (1.9, .14, .24), "dark_wood")
    for n in range(4):
        shape.box((.02 * (n % 2), .05 + .24 * n, 0), (1.14, .225, .07), "old_wood", (0, 0, .015 * (n % 3 - 1)), .85 + .07 * n)
    shape.bar((0, .75, 0), (0, 1.85, 0), .028, "rust", 9)
    shape.turned((0, 1.72, 0), ((.22, 0), (.24, .02), (.22, .04)), "rust", sides=18)
    shape.box((.98, .8, .1), (.14, 1.5, .03), "white_fur", tone=1.1)
    for n in range(7):
        shape.box((.98, .2 + .2 * n, .12), (.10, .025, .01), "can")
    return shape


# --- what they give

def sack_of(paint, tone, seed):
    """A tied sack, standing."""
    return Shape().loft((0, 0, 0), ((0, .17, .14), (.05, .20, .17), (.28, .19, .16), (.36, .08, .07), (.40, .045, .04), (.47, .09, .08)), paint, sides=18, tone=tone, rough=.05, pleats=.10, seed=seed)


def grain():
    """An open sack, full to its edge."""
    shape = Shape().loft((0, 0, 0), ((0, .18, .16), (.05, .21, .19), (.26, .21, .19), (.34, .20, .18)), "burlap", sides=18, rough=.05, pleats=.05, seed=4)
    shape.loft((0, .30, 0), ((0, .185, .165), (.05, .14, .12), (.085, .03, .03)), "straw", sides=14, tone=1.15, rough=.05)
    return shape


def flour():
    return sack_of("shirt", 1.3, 8)


def bread():
    """Four round loaves in a crate."""
    shape = Shape()
    for side in (-1, 1):
        shape.box((0, .08, side * .19), (.52, .14, .02), "wood", tone=1.1)
        shape.box((side * .25, .08, 0), (.02, .14, .38), "wood", tone=1.05)
    shape.box((0, .02, 0), (.5, .02, .38), "wood")
    for n in range(4):
        x, z = -.12 + .24 * (n % 2), -.09 + .18 * (n // 2)
        shape.loft((x, .05 + .012 * n, z), ((0, .095, .08), (.05, .115, .095), (.10, .07, .06), (.12, .015, .012)), "ochre", (.7 * n, 0, 0), 14, 1.05 + .07 * (n % 3), rough=.04, seed=n)
        for k in (-.03, .03):
            shape.box((x + k, .155 + .012 * n, z), (.012, .012, .10), "shirt", (.7 * n, 0, 0), 1.2)
    return shape


def lentils():
    """A bowl of lentils, for their button."""
    shape = Shape().turned((0, 0, 0), ((.10, 0), (.20, .05), (.26, .15), (.24, .15)), "dark_wood", sides=20, tone=1.2)
    v = mound("olive", "ochre", 5).vertices
    shape.vertices.extend(w * (.62 if n % 8 in (0, 2) else .5 if n % 8 == 1 else 1) + (.10 if n % 8 == 1 else 0) for n, w in enumerate(v))
    return shape
