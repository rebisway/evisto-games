"""Models of the market, of the road and of the soiled terrace."""
import math

from .models_yard import FEET, stakes
from .shapes import Shape


def stakes_market():
    return stakes(3.3, 2.6)


def market():
    """A long counter under a striped awning, shelves behind, scales, and a slate for the prices."""
    shape = Shape()
    for x in (-3.1, 0, 3.1):
        shape.box((x, .65, -2.3), (.12, 2.9, .12), "dark_wood", tone=1.1)
        shape.box((x, .90, 1.5), (.12, 3.4, .12), "dark_wood", tone=1.1)
        shape.beam((x, 2.02, -2.55), (x, 2.60, 2.15), .09, "dark_wood")
    for y, z in ((2.07, -2.3), (2.54, 1.5)):
        shape.box((0, y, z), (6.5, .10, .10), "dark_wood", tone=1.05)
    for n in range(12):         # stripes of the awning
        left, wide = -3.42 + .57 * n, .57

        def cloth(u, v, left=left, wide=wide):
            x = left + wide * u
            sag = .07 * math.sin(math.pi * v) * (1 - .8 * abs(math.cos(math.pi * (x + 3.1) / 3.1)))
            return x, 2.12 + .60 * v - sag, -2.65 + 5.0 * v
        shape.sheet(cloth, 4, 10, "canvas" if n % 2 else "red_cloth", 1.1 if n % 2 else 1., inner=.7)
        shape.sheet(lambda u, v, left=left, wide=wide: (left + wide * u, 2.71 - (.16 + .10 * math.sin(math.pi * u)) * v, 2.36 + .015 * math.sin(9 * u + n)), 6, 2, "canvas" if n % 2 else "red_cloth", 1.05, inner=.8)
    # counter
    for n in range(4):
        shape.box((-.55, .93, .72 + .17 * n), (4.9, .045, .16), "old_wood", tone=.95 + .06 * (n * 3 % 4))
    for n in range(17):
        shape.box((-2.90 + .294 * n, .44, 1.28), (.27, .94, .03), "old_wood", (0, 0, .006 * (n % 3 - 1)), .86 + .06 * (n * 7 % 6))
    for x in (-2.95, 1.85):
        shape.box((x, .30, .98), (.07, 1.24, .60), "wood")
    # shelves along the back
    for y in (.45, 1.05, 1.62):
        shape.box((0, y, -2.12), (6.0, .035, .40), "old_wood", tone=.95)
    for n in range(9):
        x, y = -2.55 + .62 * n, (.47, 1.07, 1.64)[n % 3]
        if n % 2:
            shape.turned((x, y, -2.12), ((.10, 0), (.115, .02), (.115, .24), (.09, .29), (.05, .31), (.05, .34)), ("bottle", "blue")[n // 2 % 2], sides=16)
        else:
            shape.box((x, y + .13, -2.12), (.40, .26, .30), ("wood", "carton")[n // 2 % 2], (.06 * (n % 3), 0, 0))
    # scales on the counter
    shape.box((-.3, .985, 1.0), (.34, .06, .24), "green_paint")
    shape.bar((-.3, 1.0, 1.0), (-.3, 1.30, 1.0), .018, "steel", 10)
    shape.bar((-.56, 1.28, 1.0), (-.04, 1.28, 1.0), .010, "steel", 8)
    for x in (-.55, -.05):
        for a in range(3):
            shape.bar((x, 1.28, 1.0), (x + .10 * math.sin(a * 2.1), 1.11, 1.0 + .10 * math.cos(a * 2.1)), .002, "steel", 4)
        shape.turned((x, 1.085, 1.0), ((.05, 0), (.115, .03), (.12, .032)), "tin", sides=18)
    # a basket, folded cloth, and the slate at the entrance
    shape.turned((-2.2, .955, .98), ((.15, 0), (.19, .10), (.20, .18), (.17, .17)), "straw", sides=20)
    for n in range(7):
        shape.loft((-2.2 + .09 * math.sin(n * 2.4), 1.07 + .012 * n, .98 + .09 * math.cos(n * 2.4)), ((0, .025, .025), (.03, .04, .04), (.065, .02, .02)), "carrot" if n % 3 else "leaf", sides=10)
    for n, paint in enumerate(("awning", "ochre", "sky")):
        shape.box((.95, .975 + .05 * n, 1.0), (.42, .045, .30), paint, (.04 * n, 0, 0))
    shape.box((2.62, .78, 1.72), (.72, .92, .04), "soot", (0, -.16, 0), 1.2)
    for x in (-.37, .37):
        shape.box((2.62 + x, .62, 1.735), (.05, 1.36, .05), "wood", (0, -.16, 0), 1.1)
    for n in range(5):
        shape.box((2.55 + .05 * (n % 2), 1.08 - .13 * n, 1.80 - .022 * n), (.42 - .06 * (n % 3), .022, .008), "shirt", (0, -.16, 0), 1.3)
    return shape


def soiled_earth():
    """An open drum full of oily earth."""
    shape = Shape()
    shape.turned((0, 0, 0), ((.25, 0), (.265, .02), (.255, .05), (.255, .20), (.27, .22), (.255, .24), (.255, .40), (.268, .43), (.24, .43), (.235, .36)), "yellow_paint", sides=28)
    shape.turned((0, .34, 0), ((.24, 0), (.20, .05), (.10, .10), (.02, .12)), "oil", sides=20, rough=.10, tone=1.2)
    for n in range(4):
        shape.box((.262 * math.sin(.9 * n - .5), .13, .262 * math.cos(.9 * n - .5)), (.10, .12, .006), "soot", (.9 * n - .5, 0, .7))
    return shape


def rubble(seed):
    """Fallen stones and earth across the road."""
    shape = Shape()
    for n in range(17):
        away, turn = 1.65 * math.sqrt((n + .5) / 17), n * 2.4 + seed
        size = (.10 + .24 * ((n * 7 + seed * 5) % 9 / 9) ** 1.5)
        shape.loft((away * math.sin(turn), -.4 * size, away * math.cos(turn)), ((0, .9 * size, .8 * size), (.6 * size, size, .85 * size), (1.2 * size, .8 * size, .7 * size), (1.6 * size, .35 * size, .3 * size)),
                   "stone" if n % 3 else "gravel", (turn, .25 * math.sin(n), .2 * math.cos(3 * n)), 9, .85 + .05 * (n * 5 % 8), .75, .20, seed=seed * 31 + n)
    return shape


def rubble0():
    return rubble(0)


def rubble1():
    return rubble(1)


def rubble2():
    return rubble(2)


def marker():
    """A white stake on the side of the road."""
    return Shape().box((0, .30, 0), (.09, .95, .09), "wood", tone=1.1).box((0, .80, 0), (.10, .20, .10), "shirt", tone=1.3)


def flag(paint):
    shape = Shape().bar((0, -.2, 0), (0, .85, 0), .009, "steel", 7)
    return shape.sheet(lambda u, v: (.26 * u, .84 - .17 * v - .02 * u, .025 * math.sin(6 * u + v)), 10, 4, paint, 1.2, .004)


def flag_bad():
    return flag("can")


def flag_poor():
    return flag("yellow")


def flag_good():
    return flag("leaf")


def flag_rock():
    return flag("blue")


def fuel_depot():
    """What is left of the fuel depot: two rusted tanks on their cradle, a pump, fallen drums."""
    shape = Shape()
    for z in (-.75, .75):
        shape.loft((-1.55, 1.05, z), ((0, .30, .30), (.06, .52, .52), (.12, .58, .58), (2.98, .58, .58), (3.04, .52, .52), (3.10, .30, .30)), "rust", (math.pi / 2, math.pi / 2, 0), 28, 1.1)
        for x in (-1., 0, 1.):
            shape.loft((x - .02, 1.05, z), ((0, .595, .595), (.05, .595, .595)), "rust", (math.pi / 2, math.pi / 2, 0), 28, .85)
        shape.turned((.4, 1.60, z), ((.14, 0), (.14, .10), (.17, .10), (.17, .14), (.05, .16)), "rust", sides=16, tone=.9)
    for x in (-1.1, 1.1):
        for z in (-1.25, 0, 1.25):
            shape.box((x, .20, z), (.12, 1.1, .12), "rust", tone=.8)
        shape.box((x, .48, 0), (.14, .10, 2.7), "rust", tone=.8)
    shape.box((2.35, .62, .2), (.46, 1.35, .38), "can", (.15, .03, .05), .8)
    shape.box((2.37, 1.05, .405), (.30, .26, .02), "shirt", (.15, .03, .05), .9)
    shape.box((2.33, 1.34, .2), (.50, .10, .42), "rust", (.15, .03, .05))
    for n in range(9):
        a, b = math.pi * n / 9, math.pi * (n + 1) / 9
        shape.bar((2.62 + .16 * math.sin(a), .25 + .75 * (1 + math.cos(a)) / 2, .3), (2.62 + .16 * math.sin(b), .25 + .75 * (1 + math.cos(b)) / 2, .3), .018, "soot", 7)
    for x, z, turn, lying in ((-2.4, .6, 0, 0), (-2.7, -.3, .6, 1), (3.1, -1.0, 2.2, 1)):
        shape.turned((x, .28 if lying else FEET + .3, z), ((.27, 0), (.29, .02), (.28, .05), (.28, .28), (.295, .30), (.28, .32), (.28, .57), (.295, .60), (.29, .84), (.27, .86)), "blue" if lying else "rust", (turn, math.pi / 2 * lying, 0), 22, tone=.85)
    return shape
