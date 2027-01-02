"""Models of the scarred land: the three houses of its village, ruined then used again, the stone of the place of memory, what marks a closed zone, and the earth washer."""
import math
from random import Random

from .models_vale import tiles, wall
from .models_yard import FEET, stakes
from .shapes import Shape

LONG, DEEP, HIGH = 9.6, 5.8, 2.9        # metres of a house: along x, along z, and up to its gutters
RIDGE = 2.3                             # metres of its roof


def openings(shape, paint, seed, whole, doors, windows):
    """The front wall, between its doors and its windows: (x, half width, height) of each door, x of each window."""
    low = FEET - .3
    cuts = sorted([(x, half, 0., high) for x, half, high in doors] + [(x, .48, 1., 2.15) for x in windows])
    at = -LONG / 2
    for n, (x, half, under, over) in enumerate((*cuts, (LONG / 2, 0., 0., 0.))):
        if x - half > at + .05:
            wall(shape, (at, DEEP / 2), (x - half, DEEP / 2), low, HIGH if whole or n % 3 else HIGH - .9, paint, 1., seed + n)
        if half:
            if under:
                wall(shape, (x - half, DEEP / 2), (x + half, DEEP / 2), low, under, paint, .97, seed + 20 + n)
            if over < HIGH - .2 and (whole or n % 2):
                wall(shape, (x - half, DEEP / 2), (x + half, DEEP / 2), over + .14, HIGH, paint, 1., seed + 40 + n)
            if whole or n % 2:
                shape.box((x, over + .07, DEEP / 2 + .02), (2 * half + .4, .16, .50), "dark_wood")
            at = x + half


def framed(shape, x, whole):
    """A window in its hole."""
    z = DEEP / 2
    shape.box((x, .98, z + .10), (1.2, .08, .62), "stone", tone=1.15)
    if whole:
        shape.box((x, 1.57, z - .02), (.92, 1.12, .03), "glass", tone=1.2)
        for a in (-.45, 0, .45):
            shape.box((x + a, 1.57, z + .02), (.06, 1.15, .07), "white_fur", tone=1.05)
        for y in (1.03, 1.57, 2.11):
            shape.box((x, y, z + .02), (.94, .06, .07), "white_fur", tone=1.05)
        for side in (-1, 1):
            shape.box((x + side * .76, 1.57, z + .27), (.50, 1.16, .05), "blue_paint", tone=1.1)
    else:
        shape.beam((x - .42, 1.1, z), (x + .40, 2.0, z + .04), .07, "old_wood", .9)


def house(whole, seed, paint, doors, windows, gable=True):
    """Four walls of stone and a roof of tiles; a ruin has lost a part of both."""
    shape, rng = Shape(), Random(seed)
    low, x, z = FEET - .3, LONG / 2, DEEP / 2
    openings(shape, paint, seed, whole, doors, windows)
    wall(shape, (x, -z), (-x, -z), low, HIGH, paint, .97, seed + 61) if whole else [wall(shape, (x - k * LONG / 4, -z), (x - (k + 1) * LONG / 4, -z), low, (HIGH, 2.2, 1.3, 2.6)[k], paint, .92, seed + 61 + k) for k in range(4)]
    for side in (-1, 1):
        broken = not whole and side > 0
        wall(shape, (side * x, -z), (side * x, z), low, HIGH if not broken else 2.0, paint, .97, seed + 70 + side)
        if not broken:
            rows = 7
            for n in range(rows):
                half = z * (1 - (n + .5) / (rows + .3))
                wall(shape, (side * x, -half), (side * x, half), HIGH + RIDGE / rows * n, HIGH + RIDGE / rows * (n + 1), paint, .97, seed + 90 + n, .36)
    left = (lambda x_, t: True) if whole else (lambda x_, t: x_ < 1.1 + 1.4 * math.sin(7 * t) and rng.random() > .10)
    for side in (-1, 1):
        tiles(shape, (HIGH - .12, side * (z + .42)), (HIGH + RIDGE + .05, 0), LONG + .6, seed + side, left if whole or side > 0 else (lambda x_, t: x_ < -1.6 and rng.random() > .15))
    for n in range(7):          # rafters, seen where the tiles are gone
        a = -x + LONG * n / 6
        if whole and n % 6:
            continue
        for side in (-1, 1):
            if not whole and n > 4 and side < 0:
                continue
            shape.beam((a, HIGH - .1, side * z), (a, HIGH + RIDGE - .10, side * .05), .13, "dark_wood" if whole else "old_wood", .95)
    shape.box((0 if whole else -1.6, HIGH + RIDGE + .02, 0), (LONG + .6 if whole else 6.4, .12, .26), "brick" if whole else "old_wood", tone=1.15)
    for x_ in windows:
        framed(shape, x_, whole)
    if not whole:
        for n in range(34):
            a, r = n * 2.4, .4 + .40 * math.sqrt(n)
            shape.box((2.4 + 1.2 * r * math.sin(a), .02 + .07 * rng.random(), z + .5 + .7 * r * math.cos(a)), (rng.uniform(.25, .5), rng.uniform(.14, .26), rng.uniform(.2, .36)), "stone" if n % 3 else "brick", (rng.uniform(0, 6), rng.uniform(-.4, .4), rng.uniform(-.3, .3)), rng.uniform(.85, 1.15))
    return shape


def planks(shape, x, half, high, paint, tone=1.):
    """A door of planks in its hole."""
    count = round(2 * half / .24)
    for n in range(count):
        shape.box((x - half + 2 * half * (n + .5) / count, high / 2 + .03, DEEP / 2 - .04), (2 * half / count - .012, high - .05, .06), paint, tone=tone * (.92 + .06 * (n * 3 % 4)))
    for y in (.45, high - .5):
        shape.box((x, y, DEEP / 2 + .01), (2 * half - .08, .13, .05), "dark_wood")


def barn_of(whole):
    shape = house(whole, 401, "stone", ((0., 1.55, 2.55),), (-3.4, 3.4))
    if whole:
        for side in (-1, 1):        # both leaves of its gate, open
            for n in range(6):
                shape.box((side * (1.68 + .12), 1.3, DEEP / 2 + .22 + .24 * n), (.07, 2.45, .225), "wood", tone=.9 + .06 * (n * 3 % 4))
        for n in range(7):
            shape.loft((-3.2 + .9 * (n % 4), .1 + .55 * (n // 4), -1.6), ((0, .42, .34), (.25, .46, .38), (.5, .42, .34)), "straw", (.3 * n, 0, 0), 12, 1.05, square=.6, rough=.08, seed=n)
    return shape


def old_barn():
    return barn_of(False)


def old_barn_mended():
    return barn_of(True)


def forge_of(whole):
    shape = house(whole, 433, "stone", ((-1.2, 1.35, 2.4),), (2.6,))
    top = HIGH + RIDGE + (1.3 if whole else .2)
    for side in (-1, 1):            # a large chimney against its side
        shape.box((LONG / 2 + .42, (top + FEET) / 2, side * .46), (.9, top - FEET, .22), "brick", tone=.92)
        shape.box((LONG / 2 + .42 + side * .36, (top + FEET) / 2, 0), (.20, top - FEET, 1.1), "brick", tone=1.)
    for n in range(round((top - .2) / .22)):
        shape.box((LONG / 2 + .42, .1 + .22 * n, 0), (.955, .02, 1.165), "gravel", tone=.85)
    shape.box((LONG / 2 + .42, top + .05, 0), (1.15, .14, 1.35), "stone", tone=1.05)
    if whole:
        shape.box((-1.2, .62, 1.2), (.5, .5, .5), "dark_wood")          # the anvil on its block, seen through the door
        shape.box((-1.2, .96, 1.2), (.66, .16, .24), "steel", tone=.9)
        shape.bar((-.87, .97, 1.2), (-.60, .99, 1.2), .07, "steel", 10, .9, end=.02)
        shape.box((1.05, 2.5, DEEP / 2 + .62), (.05, .5, .62), "dark_wood", tone=1.2)
        shape.beam((1.05, 2.82, DEEP / 2), (1.05, 2.82, DEEP / 2 + 1.), .06, "rust")
    return shape


def forge():
    return forge_of(False)


def forge_mended():
    return forge_of(True)


def school_of(whole):
    shape = house(whole, 467, "gravel", ((0., .62, 2.25),), (-3.6, -2., 2., 3.6))
    if whole:
        planks(shape, 0, .62, 2.25, "green_paint", 1.1)
        for side in (-1, 1):            # a small bell over the roof
            shape.beam((side * .40, HIGH + RIDGE - .1, 0), (side * .40, HIGH + RIDGE + 1.15, 0), .12, "dark_wood")
            shape.box((side * .30, HIGH + RIDGE + 1.32, 0), (.78, .05, .8), "brick", (0, 0, -side * .55), 1.15)
        shape.beam((-.40, HIGH + RIDGE + .98, 0), (.40, HIGH + RIDGE + .98, 0), .08, "dark_wood")
        shape.turned((0, HIGH + RIDGE + .48, 0), ((.23, 0), (.21, .05), (.15, .20), (.12, .36), (.04, .42)), "yellow_paint", sides=18, tone=1.05)
    shape.box((0, 2.66, DEEP / 2 + .25), (2.1, .36, .06), "stone", tone=1.2)
    for n in range(2):
        shape.box((0, .02 - .14 * n, DEEP / 2 + .45 + .32 * n), (1.9, .16, .5), "stone", tone=1.08)
    return shape


def school():
    return school_of(False)


def school_mended():
    return school_of(True)


def cenotaph():
    """A plain standing stone on three steps. Nothing is written on it but lines which the rain has worn."""
    shape = Shape()
    for n in range(3):
        shape.box((0, -.25 + .20 * n, 0), (2.6 - .5 * n, .5 - .1 * n, 2. - .45 * n), "stone", (.01 * n, 0, 0), 1. + .04 * n)
    shape.loft((0, .28, 0), ((0, .46, .20), (.9, .44, .19), (1.8, .40, .17), (2.1, .33, .14), (2.25, .16, .08)), "stone", sides=28, tone=1.1, square=.45, rough=.02, seed=4)
    for n in range(9):
        shape.box((.01 * (n * 7 % 5 - 2), 1.95 - .13 * n, .190), (.46 - .05 * (n * 5 % 4), .018, .02), "soot", tone=1.1)
    for n in range(16):             # a wreath at its foot
        a = n * math.tau / 16
        at = .27 * math.cos(a), .46 + .27 * math.sin(a) * .9, .34 + .05 * math.sin(a)
        shape.loft(at, ((-.03, .02, .02), (0, .05, .045), (.03, .02, .02)), "leaf", (a, .4, 0), 7, 1. + .1 * (n % 3))
        if n % 3 == 0:
            shape.loft((at[0], at[1], at[2] + .05), ((-.012, .012, .012), (0, .036, .030), (.014, .02, .018)), "red_cloth", (0, .9, 0), 9, 1.25)
    return shape


# --- what marks a zone, one piece each four metres along its edge, which goes along x

def zone_post(paint, lean, cloth):
    shape = Shape()
    shape.bar((0, FEET, 0), (.06 * lean, 1.25, .04 * lean), .035, "rust" if lean else "wood", 8, 1.05)
    for k in range(8):              # a cord to the next one
        a, b = (( .06 * lean + 4. * t, (1.02 if not lean else .9) - (.30 if not lean else .62) * t * (1 - t) * 4 * .5, .04 * lean * (1 - t)) for t in (k / 8, (k + 1) / 8))
        shape.bar(a, b, .010, "rope", 5, 1.15 if not lean else .8)
    if cloth:
        for t in (.0, .5):
            x = 4 * t
            y = 1.02 - .30 * t * (1 - t) * 2
            shape.sheet(lambda u, v, x=x, y=y: (x + .02 + .34 * u, y - .02 - .26 * v + .03 * math.sin(5 * u), .035 * math.sin(6 * u + 2 * v)), 7, 4, paint, 1.15, .004)
    return shape


def zone_old():
    """Rusty pickets which lean, and what is left of a cord."""
    return zone_post("shirt", 1.6, False)


def zone_mapped():
    return zone_post("yellow_paint", 0, True)


def zone_visited():
    return zone_post("white_fur", 0, True)


def zone_fence():
    """A low fence of split wood."""
    shape = Shape()
    shape.bar((0, FEET, 0), (.01, 1.10, 0), .060, "wood", 9, 1., end=.05)
    for y in (.45, .85):
        shape.beam((-.1, y, .05), (4.1, y + .03, .05), .075, "old_wood", 1.08)
    shape.bar((2., FEET, 0), (2.01, .98, 0), .045, "wood", 8, .95)
    return shape


def bench():
    shape = Shape()
    for x in (-.7, .7):
        shape.box((x, .1, 0), (.14, .9, .38), "stone")
    for z in (-.13, .13):
        shape.box((0, .57, z), (1.9, .07, .23), "wood", tone=1.05)
    return shape


# --- the earth washer

def stakes_washer():
    return stakes(3., 1.9)


def washer():
    """A hopper, a drum which turns over its frame, a tank of clear water and its pipes."""
    shape = Shape()
    shape.box((0, .04, -.2), (5.8, .24, 3.2), "concrete", tone=.95)
    for x in (-1.1, 1.5):
        for z in (-1.1, .3):
            shape.beam((x, .1, z), (x, 1.05, z), .12, "steel", .8)
        shape.beam((x, 1., -1.2), (x, 1., .4), .12, "steel", .8)
    shape.turned((-1.35, 1.52, -.4), ((.40, 0), (.66, .25), (.70, .5), (.70, 2.5), (.66, 2.75), (.46, 3.)), "green_paint", (math.pi / 2, math.pi / 2 - .07, 0), 30, tone=1.05)
    for d in (.55, 1.5, 2.45):
        shape.turned((-1.35 + d, 1.53 - .07 * d, -.4), ((.705, 0), (.745, .01), (.745, .11), (.705, .12)), "rust", (math.pi / 2, math.pi / 2 - .07, 0), 30)
    shape.loft((-2.2, 1.35, -.4), ((0, .30, .30), (.55, .80, .72), (.68, .86, .78)), "rust", sides=4, tone=1.05, ends=False)
    for x, z in ((-2.75, -.95), (-2.75, .15), (-1.7, -.95), (-1.7, .15)):
        shape.beam((x, .1, z), (x, 1.75, z), .08, "steel", .85)
    shape.box((2.05, .75, .1), (.9, .05, .8), "tin", (0, .45, 0), 1.05)
    shape.turned((2.35, .1, -1.05), ((.50, 0), (.52, .03), (.52, 1.5), (.50, 1.55), (.10, 1.66)), "blue_paint", sides=24, tone=1.1)
    for a, b in (((2.35, 1.55, -1.05), (2.35, 2.15, -1.05)), ((2.35, 2.15, -1.05), (-1.9, 2.25, -1.05)), ((-1.9, 2.25, -1.05), (-2.1, 1.95, -.6))):
        shape.bar(a, b, .045, "steel", 9)
    shape.box((.3, .55, .95), (.6, .8, .30), "green_paint", tone=.95)
    for n in range(3):
        shape.box((.14 + .16 * n, .75, 1.105), (.08, .08, .02), ("red_cloth", "yellow_paint", "leaf")[n], tone=1.2)
    return shape
