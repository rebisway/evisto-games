"""Models of the pen: its fence, its shelter, its trough and its rack, and what these hold."""
import math

from .models_yard import FEET, stakes
from .shapes import Shape

WIDE, DEEP = 4.1, 3.1       # half sizes of the fence
GATE = .75                  # half width of the gate, in the middle of the front
TROUGH = -2.6, 1.7          # x and z of its middle
RACK = 2.7, -1.9
SURFACE = .30               # height of the water


def stakes_pen():
    return stakes(4.2, 3.2)


def pen():
    shape = Shape()

    def fence(a, b):
        long = math.dist(a, b)
        count = max(1, round(long / 1.45))
        for n in range(count + 1):
            x, z = (p + (q - p) * n / count for p, q in zip(a, b))
            shape.bar((x, FEET, z), (x + .02 * (n * 5 % 3 - 1), 1.28 + .05 * (n * 3 % 4), z), .055, "bark", 10, .95 + .05 * (n % 3), end=.045)
        for k, y in enumerate((.18, .50, .82, 1.12)):
            for n in range(count):
                (x, z), (u, w) = (tuple(p + (q - p) * m / count for p, q in zip(a, b)) for m in (n, n + 1))
                lift = .02 * ((n + k) * 7 % 3 - 1)
                shape.beam((x, y + lift, z), (u, y - lift, w), .055, "old_wood", .86 + .06 * ((n + k) % 4))
    fence((-WIDE, DEEP), (-GATE, DEEP))
    fence((GATE, DEEP), (WIDE, DEEP))
    fence((-WIDE, -DEEP), (WIDE, -DEEP))
    fence((-WIDE, -DEEP), (-WIDE, DEEP))
    fence((WIDE, -DEEP), (WIDE, DEEP))
    # the gate, closed
    for y in (.22, .62, 1.05):
        shape.box((0, y, DEEP), (2 * GATE - .10, .09, .04), "wood", tone=1.1)
    for x in (-GATE + .10, GATE - .10):
        shape.box((x, .64, DEEP), (.09, .95, .045), "wood", tone=1.15)
    shape.beam((-GATE + .1, .22, DEEP + .03), (GATE - .1, 1.05, DEEP + .03), .06, "wood", 1.05)
    shape.bar((GATE - .1, .78, DEEP + .05), (GATE + .06, .78, DEEP + .05), .02, "steel", 8)
    # the shelter, open to the front
    for x in (-3.7, -.5):
        shape.bar((x, FEET, -2.75), (x, 1.45, -2.75), .06, "wood", 10)
        shape.bar((x, FEET, -1.05), (x, 1.85, -1.05), .06, "wood", 10)
    for n in range(9):
        shape.box((-2.1, .10 + .155 * n, -2.80), (3.35, .145, .035), "old_wood", tone=.84 + .05 * (n * 5 % 6))
        for x in (-3.74, -.46):
            shape.box((x, .10 + .155 * n, -1.92), (.035, .145, 1.70), "old_wood", tone=.88 + .05 * (n * 7 % 5))
    shape.sheet(lambda u, v: (-3.95 + 3.7 * u, 1.93 - .46 * v + .025 * math.cos(60 * u), -.85 - 2.15 * v), 90, 3, "tin", .95, .02, .7)
    for n in range(40):         # straw on its ground
        x, z, a = -3.5 + 2.8 * (n * .618 % 1), -2.6 + 1.6 * (n * .7549 % 1), n * 2.4
        shape.bar((x, .03, z), (x + .30 * math.sin(a), .05, z + .30 * math.cos(a)), .012, "straw", 5, .9 + .06 * (n % 5))
    x, z = TROUGH
    for side in (-1, 1):
        shape.box((x, .20, z + side * .24), (1.5, .36, .05), "wood", tone=1.05)
        shape.box((x + side * .73, .20, z), (.05, .36, .48), "wood", tone=.95)
        shape.box((x + side * .5, .05, z), (.10, .14, .62), "dark_wood")
    shape.box((x, .10, z), (1.42, .05, .46), "dark_wood")
    x, z = RACK
    for side in (-1, 1):
        shape.bar((x + side * .8, FEET, z), (x + side * .8, 1.05, z), .045, "wood", 10)
        for n in range(8):
            shape.bar((x - .7 + .2 * n, .42, z), (x - .7 + .2 * n, 1.0, z + side * .34), .016, "wood", 7, 1.1)
        shape.bar((x - .82, 1.0, z + side * .34), (x + .82, 1.0, z + side * .34), .024, "wood", 8)
    return shape


def hay():
    """A bundle in the rack, from its bottom."""
    shape = Shape()
    shape.loft((0, 0, 0), ((0, .10, .05), (.20, .25, .15), (.42, .27, .24), (.56, .20, .16), (.62, .06, .05)), "straw", sides=16, rough=.10, pleats=.12, seed=5)
    for n in range(26):
        a, y = n * 2.4, .16 + .40 * (n * .618 % 1)
        shape.bar((.16 * math.sin(a), y, .12 * math.cos(a)), (.34 * math.sin(a), y + .09, .28 * math.cos(a)), .007, "straw" if n % 3 else "olive", 4, .9 + .07 * (n % 5))
    return shape


def trough_water():
    return Shape().box((0, 0, 0), (1.42, .012, .44), "blue", tone=1.1)
