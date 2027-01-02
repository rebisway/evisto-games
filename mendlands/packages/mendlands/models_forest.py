"""Models of the burnt forest: its charred trees, the sawmill, the nursery and the fascines which hold a slope."""
import math
from random import Random

from .models_yard import FEET, stakes
from .shapes import Shape


def burnt_tree():
    """A spruce which the fire has left standing: a black trunk, short broken branches, a pale wound where the bark has gone."""
    shape, rng = Shape(), Random(7)
    shape.loft((0, 0, 0), ((-.4, .36, .34), (0, .25, .24), (.3, .18, .17), (1.6, .145, .14, .02, .01), (3.4, .115, .11, -.02, .04), (5.2, .080, .078, .03, .05), (6.6, .045, .044, .09, .01), (7.0, .012, .012, .12, -.02)),
               "soot", sides=13, tone=1.05, rough=.07, seed=3)
    for n in range(5):              # roots
        a = n * math.tau / 5 + .9
        shape.bar((.14 * math.sin(a), .15, .14 * math.cos(a)), (.60 * math.sin(a), -.12, .60 * math.cos(a)), .075, "soot", 8, .95, end=.03)
    shape.box((.02, 1.25, .135), (.12, 1.1, .05), "bark", (.1, .02, .04), 1.1, narrow=.4)
    shape.box((-.01, 3.0, -.10), (.08, .7, .05), "dark_wood", (.2, -.02, 0), 1.1, narrow=.4)
    for n in range(19):
        high, a = 1.5 + .28 * n, n * 2.4 + rng.uniform(-.3, .3)
        long, drop = (1.25 - .15 * high + .5) * rng.uniform(.35, 1.), rng.uniform(-.25, .10)
        end = long * math.sin(a), high + drop * long, long * math.cos(a)
        shape.bar((.05 * math.sin(a), high, .05 * math.cos(a)), end, .032 - .002 * high, "soot", 6, .9 + .2 * rng.random(), end=.010)
        if n % 3 == 0:
            turn = a + rng.choice((-.8, .8))
            shape.bar(end, (end[0] + .3 * math.sin(turn), end[1] + .05, end[2] + .3 * math.cos(turn)), .010, "soot", 5, 1., end=.004)
    return shape


def log(shape, a, b, radius, paint="bark", tone=1.):
    shape.bar(a, b, radius, paint, 12, tone)
    for end, way in ((a, -1), (b, 1)):      # the pale wood of the cut
        d = [q - p for p, q in zip(a, b)]
        long = math.sqrt(sum(v * v for v in d))
        shape.bar(end, tuple(p + way * .012 * v / long for p, v in zip(end, d)), radius * .88, "wood", 12, 1.15)


def sawmill():
    """A light sawmill under its roof: the rails, the carriage, a large blade, its motor, and the logs which wait."""
    shape = Shape()
    for x in (-3.2, 3.2):
        for z in (-2., 2.):
            shape.box((x, 1.35, z), (.18, 2.9, .18), "dark_wood", tone=1.05)
        shape.beam((x, 2.75, -2.3), (x, 3.25, 0), .14, "old_wood")
        shape.beam((x, 2.75, 2.3), (x, 3.25, 0), .14, "old_wood")
    for z, y in ((-2., 2.78), (2., 2.78), (0, 3.24)):
        shape.beam((-3.6, y, z), (3.6, y, z), .13, "old_wood", .95)
    for side in (-1, 1):
        for n in range(6):          # two sheets have gone
            if (side, n) in ((1, 4), (-1, 1)):
                continue
            x = -3.05 + 1.22 * n
            slope = math.atan2(.52, 2.4)
            shape.box((x, 3.10, side * 1.22), (1.16, .035, 2.55), "rust" if (n + side) % 3 else "tin", (0, side * slope, .01 * (n % 3 - 1)), .9 + .06 * (n % 3))
    for z in (-.38, .38):           # rails on their sleepers
        shape.beam((-3.9, .32, z), (3.9, .32, z), .07, "steel", .9)
    for n in range(7):
        shape.box((-3.6 + 1.2 * n, .16, 0), (.18, .26, 1.3), "dark_wood", (0, 0, .01 * (n % 3 - 1)), .9)
    shape.box((-1.5, .50, 0), (2.6, .12, .9), "green_paint", tone=.95)
    for x in (-2.5, -.5):
        for z in (-.38, .38):
            shape.turned((x, .42, z - .03), ((.10, 0), (.10, .06)), "rust", (0, math.pi / 2, 0), 12)
    log(shape, (-2.7, .80, .04), (-.25, .80, -.02), .235)
    # the blade, its guard and its motor
    shape.turned((.35, .78, .46), ((.02, 0), (.62, .004), (.62, .014), (.02, .018)), "steel", (0, math.pi / 2, 0), 36, tone=1.1)
    shape.box((.35, .42, .98), (.9, .75, .62), "green_paint", tone=1.)
    shape.box((.35, .84, .98), (.7, .10, .5), "rust", tone=1.1)
    shape.turned((.35, .78, .56), ((.05, 0), (.05, .5)), "steel", (0, math.pi / 2, 0), 12)
    shape.bar((.62, .86, 1.05), (.62, 1.75, 1.05), .035, "soot", 10)
    shape.box((1.9, .62, -.95), (1.6, .05, .5), "wood", tone=1.05)
    for k in (-.6, .6):
        shape.box((1.9 + k, .30, -.95), (.07, .6, .42), "old_wood")
    for row, count in enumerate((3, 2)):        # boards, and the logs which wait outside
        for n in range(count):
            shape.box((2.2 + .02 * n, .70 + .05 * row, -1.06 + .2 * n + .1 * row), (1.5, .035, .18), "wood", (.02 * n, 0, 0), 1.1)
    for n, (z, y) in enumerate(((-2.85, .24), (-3.33, .24), (-3.81, .24), (-3.09, .66), (-3.57, .66))):
        log(shape, (-2.3 + .1 * (n % 3), y, z), (1.7 - .12 * (n % 2), y, z + .03), .23, "soot" if n % 2 else "bark", 1.1)
    shape.turned((1.2, .0, .7), ((.9, -.05), (.7, .14), (.35, .32), (.04, .42)), "straw", sides=14, rough=.06, tone=1.1)      # sawdust
    return shape


TRAYS = tuple((x, z) for z in (-.95, .15) for x in (-1.7, 0, 1.7))


def stakes_nursery():
    return stakes(2.9, 1.9)


def nursery():
    """Two rows of trays on trestles, under hoops with a shade cloth rolled on one side, and a potting bench."""
    shape = Shape()
    for x, z in TRAYS:
        shape.box((x, .62, z), (1.5, .05, .8), "old_wood", tone=1.)
        for side in (-1, 1):
            shape.box((x, .72, z + side * .39), (1.5, .18, .035), "wood", tone=.95)
            shape.box((x + side * .735, .72, z), (.035, .18, .8), "wood", tone=1.)
            shape.box((x + side * .6, .30 + FEET / 2, z), (.06, .62 - FEET, .6), "dark_wood")
        shape.box((x, .74, z), (1.43, .10, .74), "soil", tone=1.1)
    for x in (-2.7, -.9, .9, 2.7):
        last = None
        for n in range(9):
            a = math.pi * n / 8
            point = x, .9 + 1.35 * math.sin(a), -.4 - 1.65 * math.cos(a)
            if last:
                shape.bar(last, point, .018, "tin", 7)
            last = point
        for z in (-2.05, 1.25):
            shape.bar((x, FEET, z), (x, .92, z), .022, "tin", 7)
    shape.sheet(lambda u, v: (-2.72 + 5.44 * u, .9 + 1.37 * math.sin(math.pi * (.10 + .48 * v)) + .012 * math.sin(40 * u), -.4 - 1.67 * math.cos(math.pi * (.10 + .48 * v))), 30, 12, "awning", 1.1)
    shape.bar((-2.72, 2.28, .02), (2.72, 2.28, .02), .05, "awning", 10, .95)
    for n in range(7):              # pots under the trestles
        shape.turned((-2.3 + .72 * n, .0, .95), ((.085, 0), (.12, .20), (.13, .20), (.11, .21)), "ochre", sides=12, tone=.85 + .05 * (n % 3))
    return shape


def seedlings(grown):
    """What a tray holds, from 0 to 1."""
    shape, rng = Shape(), Random(5)
    for i in range(6):
        for j in range(3):
            x, z, high = -.60 + .24 * i, -.24 + .24 * j, (.05 + .24 * grown) * rng.uniform(.8, 1.15)
            shape.bar((x, .78, z), (x, .80 + high, z), .006, "bark", 5, 1.2)
            for n in range(4):
                a, y = n * 2.4 + i, .80 + high * (.45 + .17 * n)
                long = .035 + .07 * grown
                shape.face(((x, y, z), (x + long * math.sin(a - .5), y + .03, z + long * math.cos(a - .5)), (x + 1.5 * long * math.sin(a), y + .045, z + 1.5 * long * math.cos(a)),
                            (x + long * math.sin(a + .5), y + .03, z + long * math.cos(a + .5))), "leaf", .95 + .08 * (n % 4))
    return shape


def young():
    return seedlings(.25)


def grown():
    return seedlings(1.)


def fascine():
    """A bundle of burnt branches held by stakes across a slope, its length along x."""
    shape, rng = Shape(), Random(11)
    for n in range(9):
        y, z = .07 + .075 * (n // 3), -.12 + .11 * (n % 3) + .04 * (n // 3 % 2)
        shape.bar((-2.3 + rng.uniform(-.15, .15), y + rng.uniform(-.02, .02), z), (2.3 + rng.uniform(-.15, .15), y + rng.uniform(-.02, .02), z + rng.uniform(-.04, .04)), rng.uniform(.030, .048),
                  ("soot", "bark", "dark_wood")[n % 3], 7, .9 + .1 * rng.random())
    for x in (-1.8, -.6, .6, 1.8):
        for z in (-.24, .22):
            shape.bar((x, -.5, z), (x + .01, .42, z + .02), .032, "old_wood", 7)
        shape.turned((x + .25, .15, -.02), ((.19, -.02), (.19, .02)), "rope", (math.pi / 2, math.pi / 2, 0), 12)
    return shape


def branches():
    """What blocks the bed of the stream: charred branches in a heap, half in the mud."""
    shape, rng = Shape(), Random(17)
    for n in range(11):
        a, long, y = rng.uniform(0, math.tau), rng.uniform(.7, 1.9), .05 + .05 * n * rng.uniform(.5, 1.)
        x, z = rng.uniform(-.5, .5), rng.uniform(-.5, .5)
        shape.bar((x - long * math.sin(a), y - .1, z - long * math.cos(a)), (x + long * math.sin(a), y + rng.uniform(0, .25), z + long * math.cos(a)), rng.uniform(.03, .08), ("soot", "bark")[n % 2], 8, .9 + .2 * rng.random(), end=.02)
    shape.loft((0, -.1, 0), ((0, 1.1, .9), (.16, .8, .6), (.24, .3, .25)), "mud", sides=14, rough=.12, seed=5)
    return shape
