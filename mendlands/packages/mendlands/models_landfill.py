"""Models of the landfill: its compost, the composter, the vault, the lookout, the waste of the mountain and the lorry as it was left."""
import math
from random import Random

from .models_machine_yard import LORRY_AXLES, lorry, lorry_wheel
from .models_yard import FEET, heap as mound, stakes
from .shapes import Shape


def compost():
    """A heap of dark earth with some straw."""
    shape, rng = mound("soil", "bark", 21), Random(8)
    for n in range(9):
        a, r = n * 2.4, .05 + .035 * n
        shape.bar((r * math.sin(a), .20 - .25 * r, r * math.cos(a)), (r * math.sin(a) + rng.uniform(-.1, .1), .23 - .25 * r, r * math.cos(a) + rng.uniform(-.1, .1)), .006, "straw", 4)
    return shape


def hauler():
    """The lorry where it was left, its tyres flat."""
    shape = Shape()
    made, wheel = lorry(), lorry_wheel()
    for model, places in ((made, ((0, -.10, 0),)), (wheel, tuple((side * k, .44, z) for z, side in LORRY_AXLES for k in (-1, 1)))):
        for x, y, z in places:
            v = model.vertices
            shape.parts.append(len(shape.vertices))
            for n in range(0, len(v), 8):
                shape.vertices.extend((v[n] + x, v[n + 1] + y, v[n + 2] + z, *v[n + 3:n + 8]))
    return shape


def stakes_composter():
    return stakes(2.3, 1.4)


def composter():
    """Three bays of old planks, a fork and a sieve."""
    shape = Shape()
    for n in range(4):
        x = -2. + 1.333 * n
        for k in range(5):
            shape.box((x, .14 + .2 * k, -.1), (.05, .18, 1.9), "old_wood", tone=.9 + .05 * ((n + k) % 4))
        for z in (-1.08, .88):
            shape.box((x, .45 + FEET / 2, z), (.10, 1.15 - FEET, .10), "dark_wood")
    for k in range(5):
        shape.box((0, .14 + .2 * k, -1.06), (4.05, .17, .05), "old_wood", tone=.95 + .04 * (k % 3))
    for n in range(3):
        for k in range(2):
            shape.box((-1.333 + 1.333 * n, .14 + .2 * k, .9), (1.26, .17, .045), "wood", tone=.95 + .06 * k)
    shape.bar((2.14, .1, .55), (2.2, 1.65, .2), .025, "wood", 8)
    for k in (-.08, 0, .08):
        shape.bar((2.14 + .3 * k, .32, .5 + k), (2.12 + .3 * k, -.02, .6 + k), .008, "steel", 5)
    return shape


def stakes_vault():
    return stakes(3., 2.)


def vault():
    """A bunker of concrete with a lip, a roof of sheets and a yellow sign."""
    shape = Shape()
    shape.box((0, .08, 0), (6., .34, 4.), "concrete", tone=.95)
    shape.box((0, 1., -1.85), (6., 1.7, .22), "concrete", tone=1.02)
    for x in (-2.9, 2.9):
        shape.box((x, 1., -.2), (.22, 1.7, 3.5), "concrete", tone=.98)
    shape.box((.95, .7, -.5), (.16, 1.1, 2.5), "concrete")
    shape.box((0, .36, 1.45), (5.6, .24, .18), "concrete", tone=1.08)
    for x in (-2.85, 0, 2.85):
        shape.box((x, 1.5, 1.6), (.12, 2.7, .12), "steel", tone=.8)
    for n in range(6):
        shape.box((-2.6 + 1.04 * n, 2.85, -.1), (1., .04, 4.3), "tin" if n % 2 else "rust", (0, .12, 0), 1.)
    shape.box((-1.6, 2.25, 1.68), (.9, .7, .04), "yellow_paint", tone=1.25)
    shape.face(((-1.85, 2.02, 1.705), (-1.35, 2.02, 1.705), (-1.6, 2.46, 1.705)), "soot", 1.)
    return shape


def stakes_lookout():
    return stakes(1.7, 1.7)


def lookout():
    """A platform on posts with its ladder, its roof and a bench, to watch what comes back."""
    shape = Shape()
    for x in (-1.3, 1.3):
        for z in (-1.3, 1.3):
            shape.box((x, 2.2 + FEET / 2, z), (.16, 4.9 - FEET, .16), "dark_wood", tone=1.05)
    for side in (-1, 1):
        shape.beam((-1.3, .4, side * 1.3), (1.3, 2.2, side * 1.3), .09, "old_wood")
        shape.beam((side * 1.3, 2.2, -1.3), (side * 1.3, .4, 1.3), .09, "old_wood")
    for n in range(10):
        shape.box((-1.4 + .311 * n, 2.5, 0), (.29, .07, 3.), "wood", tone=.92 + .05 * (n * 3 % 4))
    for y in (2.95, 3.35):
        shape.beam((-1.3, y, -1.3), (1.3, y, -1.3), .08, "wood")
        for x in (-1.3, 1.3):
            shape.beam((x, y, -1.3), (x, y, 1.3), .08, "wood")
    shape.beam((.45, 3.35, 1.3), (1.3, 3.35, 1.3), .08, "wood")
    for side in (-1, 1):
        for n in range(6):
            shape.box((side * .75, 4.87, -1.45 + .58 * n), (1.72, .05, .54), "old_wood", (0, 0, -side * .32), .95 + .05 * (n % 3))
        shape.beam((-.95 + side * .22, -.1, 2.35), (-.95 + side * .22, 2.55, 1.45), .07, "wood")
    for n in range(8):
        t = (n + .6) / 8
        shape.beam((-1.17, -.1 + 2.6 * t, 2.35 - .88 * t), (-.73, -.1 + 2.6 * t, 2.35 - .88 * t), .045, "wood", 1.1)
    shape.box((.2, 2.9, -.8), (1.7, .06, .3), "wood", tone=1.1)
    for x in (-.5, .9):
        shape.box((x, 2.7, -.8), (.06, .36, .26), "dark_wood")
    shape.bar((.9, 3.4, -1.3), (.9, 3.62, -1.3), .02, "steel", 7)
    shape.bar((.9, 3.66, -1.05), (.9, 3.72, -1.55), .05, "green_paint", 12, end=.07)
    return shape


def junk():
    """What sticks out of the mountain: a tyre, a pallet, a broken chair, a bent pipe and bags."""
    shape = Shape()
    shape.loft((-.5, .05, .2), ((0, .30, .30), (.06, .37, .37), (.15, .37, .37), (.21, .30, .30)), "soot", (.4, .5, 0), 18)
    for n in range(4):
        shape.box((.45, .18 + .02 * n, -.35 + .2 * n), (.9, .03, .13), "old_wood", (.3, .25, .1), .9 + .1 * (n % 2))
    shape.bar((-.1, -.1, -.5), (.25, .85, -.35), .05, "rust", 9)
    shape.loft((.05, -.05, .55), ((0, .20, .2), (.15, .26, .25), (.34, .15, .14), (.42, .04, .04)), "bag", sides=16, pleats=.18, rough=.06)
    shape.loft((.45, -.05, .45), ((0, .16, .2), (.12, .22, .21), (.28, .12, .11), (.34, .03, .03)), "blue", sides=14, pleats=.2, rough=.06)
    shape.box((-.75, .1, -.45), (.5, .05, .45), "can", (.5, .6, .2), 1.)
    shape.box((-.55, .25, -.55), (.45, .5, .04), "can", (.5, -.3, .2), .95)
    return shape


def litter():
    """A scatter of small things: bottles, cans, cartons, rags."""
    shape, rng = Shape(), Random(31)
    for n in range(15):
        a, r = n * 2.4, .18 * math.sqrt(n)
        at = r * math.sin(a), .05 + .03 * rng.random(), r * math.cos(a)
        turn = rng.uniform(0, 6), rng.uniform(-.4, .4), rng.uniform(-.4, .4)
        kind = n % 5
        if kind == 0:
            shape.turned(at, ((.035, 0), (.045, .03), (.045, .16), (.015, .21), (.015, .25)), "bottle", (turn[0], 1.5, 0), 10)
        elif kind == 1:
            shape.turned(at, ((.035, 0), (.035, .11)), "can", (turn[0], 1.5, 0), 10, tone=1.1)
        elif kind == 2:
            shape.box(at, (.22, .14, .18), "carton", turn, .95)
        elif kind == 3:
            shape.sheet(lambda u, v, at=at: (at[0] + .34 * u - .15, at[1] + .04 * math.sin(7 * u + 3 * v) + .03, at[2] + .3 * v - .15), 6, 5, ("shirt", "blue", "blanket")[n // 5], 1.1)
        else:
            shape.loft(at, ((0, .09, .1), (.07, .12, .12), (.17, .05, .05), (.2, .01, .01)), "bag" if n % 2 else "shirt", sides=10, pleats=.2)
    return shape
