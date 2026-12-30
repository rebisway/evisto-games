"""Models of the kitchen garden: its raised beds, its scarecrow, what grows there and the crates of the harvest."""
import math

from .models_yard import FEET, stakes
from .shapes import Shape

BEDS = -2.5, 2.5            # x of the middle of the beds, as in garden.py
ROWS = -1.62, -.54, .54, 1.62       # z of the ridges
EDGE, SOIL = .30, .16       # metres of the top of the planks and of the soil between the ridges
RIDGE = SOIL + .08          # the same of the top of a ridge
ALLEY = .12                 # the same of the alley


def stakes_garden():
    return stakes(5., 2.5)


def garden():
    """Two beds edged with old boards, a plank alley between them, and a scarecrow which looks after both."""
    shape = Shape()
    for middle in BEDS:
        def soil(u, v, middle=middle):
            x, z = middle - 2.12 + 4.24 * v, -2.2 + 4.4 * u
            clod = .012 * math.sin(9.1 * x + 3.7 * z) + .010 * math.sin(17.3 * x - 11.9 * z)
            return x, SOIL + .04 + .04 * math.cos(math.tau * (z - ROWS[0]) / (ROWS[1] - ROWS[0])) + clod, z
        shape.sheet(soil, 48, 24, "soil", 1.)
        for side in (-1, 1):
            for n, y in enumerate((EDGE - .10, EDGE - .33, EDGE - .56, EDGE - .79)):
                shape.box((middle, y, side * 2.25), (4.46, .22, .045), "old_wood", (0, 0, .004 * side), .92 + .07 * (n % 2))
                shape.box((middle + side * 2.18, y, 0), (.045, .22, 4.5), "old_wood", (0, .003, 0), .98 - .06 * (n % 2))
            for x in (-2.14, 0, 2.14):
                shape.bar((middle + x, FEET, side * 2.31), (middle + x, EDGE + .07 + .02 * (x > 0), side * 2.31), .04, "wood", 9, 1.05)
    for n in range(15):
        shape.box((.01 * (n * 7 % 5 - 2), ALLEY - .02, -2.15 + .307 * n), (.56, .04, .27), "old_wood", tone=.82 + .05 * (n * 5 % 6))
    for x in (-.22, .22):
        shape.box((x, ALLEY - .30, 0), (.07, .5, 4.4), "dark_wood")
    scarecrow(shape, 0, -1.7)
    return shape


def scarecrow(shape, x, z):
    shape.bar((x, 0, z), (x, 1.75, z), .035, "wood", 9)
    shape.bar((x - .62, 1.34, z), (x + .62, 1.38, z), .028, "wood", 8, 1.1)
    shape.loft((x, .72, z), ((0, .21, .10), (.25, .19, .10), (.52, .24, .11), (.68, .17, .09), (.74, .06, .05)), "denim", sides=20, rough=.05, pleats=.10, seed=4)
    for side in (-1, 1):
        shape.bar((x + side * .14, 1.37, z), (x + side * .52, 1.36, z), .085, "denim", 12, 1.05, end=.075)
        for n in range(5):
            shape.bar((x + side * .52, 1.36, z), (x + side * .68, 1.30 + .03 * n, z + .03 * (n - 2)), .008, "straw", 5, 1.2)
    shape.loft((x, 1.46, z), ((0, .05, .05), (.06, .12, .11), (.16, .135, .125), (.27, .10, .09), (.31, .03, .03)), "burlap", sides=18, rough=.04, seed=2)
    shape.turned((x, 1.66, z), ((.27, 0), (.25, .03), (.13, .05), (.11, .17), (.03, .21)), "straw", (.3, .06, .08), 20, tone=1.1)
    shape.turned((x, 1.695, z), ((.137, 0), (.128, .035)), "can", (.3, .06, .08), 20)


def leaf(shape, at, turn, long, wide, rise, paint, tone):
    """A curved leaf from its foot; `rise` is how steep it stands, in radians."""
    s, c = math.sin(turn), math.cos(turn)

    def surface(u, v):
        away, across = long * v, wide * (2 * u - 1) * math.sin(math.pi * min(1., .12 + .86 * v)) ** .7
        flat, high = away * math.cos(rise), away * math.sin(rise) - .45 * long * v * v * math.cos(rise) + .35 * abs(across)
        return at[0] + flat * s + across * c, at[1] + high, at[2] + flat * c - across * s
    shape.sheet(surface, 4, 5, paint, tone, .004)


def cabbage():
    shape = Shape()
    for n in range(8):
        leaf(shape, (0, .02, 0), n * math.tau / 8, .30, .13, .55, "cabbage", .80 + .06 * (n % 3))
    for n in range(6):
        leaf(shape, (0, .03, 0), n * math.tau / 6 + .3, .24, .12, 1.0, "cabbage", 1.0 + .05 * (n % 2))
    return shape.loft((0, .02, 0), ((0, .05, .05), (.07, .125, .125), (.14, .125, .12), (.20, .05, .05)), "cabbage", sides=14, rough=.05, tone=1.2, seed=3)


def carrots():
    """A tuft of thin leaves over an orange neck."""
    shape = Shape().turned((0, -.05, 0), ((.03, 0), (.045, .06), (.02, .085)), "carrot", sides=10, tone=1.15)
    for n in range(11):
        turn, lean = n * 2.4, .10 + .025 * (n % 5)
        top = lean * math.sin(turn), .30 + .03 * (n % 4), lean * math.cos(turn)
        shape.bar((0, .02, 0), top, .006, "leaf", 5, 1.2)
        for k in range(4):
            t = .45 + .17 * k
            leaf(shape, tuple(t * v for v in top), turn + (1.1 if k % 2 else -1.1), .10, .022, .5, "leaf", 1. + .08 * (k % 3))
    return shape


def beans():
    """A climbing plant around its stake."""
    shape = Shape().bar((0, -.1, 0), (.02, 1.15, .01), .013, "wood", 7, 1.1)
    for n in range(20):
        turn, y = n * 2.1, .06 + .052 * n
        at = .02 * math.sin(turn), y, .02 * math.cos(turn)
        leaf(shape, at, turn, .19 - .003 * n, .065, .45, "leaf", .9 + .08 * (n % 4))
        if n % 4 == 1:
            low = .10 * math.sin(turn + 1), .10 * math.cos(turn + 1)
            shape.bar((low[0], y, low[1]), (1.2 * low[0], y - .15, 1.2 * low[1]), .010, "cabbage", 6, 1.2)
    return shape


CROPS = cabbage, carrots, beans, cabbage


def vegetables():
    """A crate full of the harvest."""
    shape = Shape()
    shape.box((0, .02, 0), (.60, .02, .42), "wood")
    for side in (-1, 1):
        for y in (.07, .17):
            shape.box((0, y, side * .21), (.62, .08, .015), "wood", tone=1.05)
            shape.box((side * .305, y, 0), (.015, .08, .42), "wood", tone=.95)
    for n, (x, z) in enumerate(((-.18, -.09), (-.17, .10), (.0, -.10))):
        shape.loft((x, .10, z), ((0, .05, .05), (.06, .10, .10), (.12, .10, .095), (.17, .03, .03)), "cabbage", sides=12, rough=.06, tone=1.1 + .06 * n, seed=n)
    for n in range(8):
        x, y = .10 + .025 * (n % 4), .15 + .03 * (n // 4)
        shape.bar((x + .10, y, -.13 + .04 * n), (x - .10, y + .01, -.11 + .04 * n), .024, "carrot", 9, 1.1, end=.006)
        shape.bar((x + .10, y, -.13 + .04 * n), (x + .19, y + .03, -.14 + .04 * n), .010, "leaf", 6, 1.1)
    return shape
