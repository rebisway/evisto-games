"""Models of the first camp."""
import math
from random import Random

from .shader_fire import PANE
from .shapes import Shape, wavy


def hut():
    """Old cabin of planks with an iron roof. The door looks towards +z."""
    shape = Shape()
    wide, deep, tall, floor = 4.2, 3.2, 2.3, .3
    for x in (-2, 0, 2):
        for z in (-1.45, 0, 1.45):
            shape.loft((x, -.1, z), ((0, .24, .2), (.12, .25, .22), (.3, .2, .18)), "stone", sides=9, rough=.12, square=.6, seed=int(9 + x + 5 * z))
    shape.box((0, floor + tall / 2, 0), (wide - .06, tall, deep - .06), "soot")        # dark behind the gaps between the planks
    shape.box((0, .24, 0), (wide + .12, .14, deep + .12), "dark_wood")
    for side in (-1, 1):
        for n in range(24):
            x = -wide / 2 + (n + .5) * wide / 24
            tone = .84 + .06 * ((n * 7 + side) % 6)
            parts = ((floor + tall / 2, tall),)
            if side > 0 and -1.25 < x < -.35:       # over the door
                parts = ((floor + 2.13, .34),)
            elif side > 0 and .5 < x < 1.6:         # around the window
                parts = ((floor + .42, .84), (floor + 1.98, .64))
            for y, high in parts:
                shape.box((x, y, side * deep / 2), (.168, high, .035), "old_wood", tone=tone)
        for n in range(18):
            z = -deep / 2 + (n + .5) * deep / 18
            high = tall + 1.02 * (1 - abs(z) / (deep / 2))
            shape.box((side * wide / 2, floor + high / 2, z), (.035, high, .17), "old_wood", tone=.82 + .06 * (n * 5 % 6))
        for z in (-1, 1):
            shape.box((side * (wide / 2 + .02), floor + tall / 2, z * (deep / 2 + .01)), (.11, tall, .11), "dark_wood", tone=1.15)
        # roof: battens, then overlapping sheets
        low, high = floor + tall - .22, floor + tall + 1.10
        for part in (.2, .6):
            shape.box((0, low + (high - low) * part - .02, side * (deep / 2 + .35) * (1 - part)), (wide + .5, .05, .07), "dark_wood")
        for n in range(4):
            x = -wide / 2 - .35 + n * 1.21
            slope = side * (deep / 2 + .35)
            up = (0, .81, side * .58)
            shape.sheet(wavy((x, low + .012 * (n % 2), slope), (0, high - low, -slope), (1.27, 0, 0), up, 9, .016), 45, 2,
                        "rust" if (n + side) % 4 == 0 else "tin", (.95, 1.05, .9, 1.)[n])
    shape.bar((-wide / 2 - .36, floor + tall + 1.12, 0), (wide / 2 + .4, floor + tall + 1.12, 0), .06, "tin", 10)
    front = deep / 2
    for n in range(5):      # door
        shape.box((-1.17 + .185 * n, 1.31, front - .01), (.18, 1.95, .03), "dark_wood", tone=1.2 + .06 * (n % 3))
    for y in (.75, 1.9):
        shape.box((-.8, y, front + .015), (.86, .11, .025), "dark_wood", tone=1.1)
    shape.box((-.8, 1.325, front + .015), (1.32, .10, .02), "dark_wood", (0, 0, .95), 1.1)
    for y in (.75, 1.9):
        shape.box((-1.12, y, front + .032), (.26, .04, .008), "rust")
    shape.bar((-.45, 1.25, front + .05), (-.45, 1.42, front + .05), .012, "steel", 8)
    for x in (-1.29, -.31):
        shape.box((x, 1.33, front + .01), (.09, 2.08, .07), "old_wood", tone=1.15)
    shape.box((-.8, 2.33, front + .01), (1.07, .09, .07), "old_wood", tone=1.15)
    shape.box((1.05, 1.55, front - .02), (1.05, .82, .01), "glass")     # window
    for x in (.50, 1.05, 1.60):
        shape.box((x, 1.55, front + .02), (.05 if x == 1.05 else .09, .86, .05), "old_wood", tone=1.2)
    for y in (1.12, 1.55, 1.97):
        shape.box((1.05, y, front + .02 + .04 * (y == 1.12)), (1.2 if y != 1.55 else 1., .05 if y == 1.55 else .08, .05 + .08 * (y == 1.12)), "old_wood", tone=1.2)
    for n in range(4):      # step
        shape.box((-.8, .20, front + .23 + .15 * n), (1.2, .035, .135), "old_wood", tone=.9 + .07 * (n % 3))
    for x in (-1.3, -.3):
        shape.box((x, .09, front + .45), (.08, .18, .58), "dark_wood")
    shape.turned((1.3, 2.9, -.7), ((.10, 0), (.10, 1.15), (.11, 1.15), (.11, 1.2), (.10, 1.2), (.10, 1.3)), "steel", tone=.75)
    shape.turned((1.3, 4.24, -.7), ((.20, 0), (.19, .02), (.02, .13)), "steel", tone=.8)
    # barrel under the gutter
    return shape.turned((2.45, 0, 1.2), ((.26, 0), (.31, .25), (.33, .45), (.31, .66), (.27, .88), (.25, .88), (.25, .8)), "dark_wood", tone=1.2, sides=20)


def tent():
    """Ridge tent, open towards +z, with a bed inside."""
    shape = Shape()
    wide, deep, tall = 1.15, 1.35, 1.55
    for side in (-1, 1):
        def slope(u, v, side=side):
            z = deep * (2 * u - 1) * side
            sag = .09 * math.sin(math.pi * v) * (.6 + .4 * math.cos(6 * z)) + .05 * math.sin(math.pi * u) * v
            return side * (wide * (1 - v) - .8 * sag), .02 + (tall - .02) * v - sag, z
        shape.sheet(slope, 16, 10, "canvas", 1.02, inner=.62)
        for z in (-deep, 0, deep):
            foot = (side * (wide + .45), 0, z * 1.15)
            shape.bar((side * wide, .06, z), foot, .007, "rope", 5)
            shape.bar((foot[0], -.05, foot[2]), (foot[0] + side * .03, .12, foot[2]), .014, "wood", 6)
        # the two parts of the door, tied open
        shape.sheet(lambda u, v, side=side: (side * (wide * (1 - v) * (1 - .22 * u)), .03 + (tall - .06) * v, deep + .16 * u * (1 - v)), 5, 8, "canvas", 1.12)
    shape.sheet(lambda u, v: ((2 * u - 1) * wide * (1 - v), .02 + (tall - .02) * v, -deep + .04 * math.sin(math.pi * u) * (1 - v)), 8, 8, "canvas", .95, inner=.6)
    for z in (-deep, deep):
        shape.bar((0, 0, z), (0, tall + .1, z), .028, "wood", 10)
        shape.bar((0, tall + .03, z), (0, 0, z * 2.1), .007, "rope", 5)
        shape.bar((0, -.05, z * 2.1), (0, .14, z * 2.12), .014, "wood", 6)
    shape.loft((0, .02, -.1), ((-.95, .34, .035), (-.9, .37, .06), (.85, .37, .06), (.93, .33, .035)), "blanket", (0, math.pi / 2, 0), 16, square=.5)
    return shape.loft((0, .13, -.85), ((-.22, .06, .04), (-.15, .14, .055), (.15, .14, .055), (.22, .06, .04)), "shirt", (math.pi / 2, math.pi / 2, 0), 14, square=.7)


def fireplace():
    shape = Shape()
    for n in range(12):
        a = 2 * math.pi * n / 12
        size = .8 + .12 * (n * 5 % 4)
        shape.loft((.62 * math.sin(a), -.03, .62 * math.cos(a)), ((0, .13 * size, .11), (.08, .17 * size, .14), (.17, .13 * size, .11), (.22, .05, .05)),
                   "stone", (a, 0, 0), 10, .8 + .07 * (n % 5), rough=.13, square=.8, seed=n)
    shape.turned((0, 0, 0), ((.5, 0), (.45, .03), (.1, .06)), "soot", rough=.1)
    for n in range(5):
        a = n * 1.257 + .3
        shape.bar((.44 * math.sin(a), .06, .44 * math.cos(a)), (-.10 * math.sin(a), .36, -.10 * math.cos(a)), .05, "soot" if n % 2 else "bark", 9, end=.04)
    for a in (.4, 2.2, 4.4):    # logs to sit on, see LOGS in camp.py
        x, z = 2.35 * math.sin(a), 2.35 * math.cos(a)
        dx, dz = .75 * math.cos(a), -.75 * math.sin(a)
        shape.bar((x - dx, .2, z - dz), (x + dx, .2, z + dz), .21, "bark", 16, 1.15, end=.19)
        for end in (-1, 1):
            shape.bar((x + end * dx, .2, z + end * dz), (x + end * 1.006 * dx, .2, z + end * 1.006 * dz), .175, "wood", 16, 1.15)
    return shape


def flame():
    """The pane turned to the eye on which shader_fire.py draws the fire. Its normals are its points, from its middle."""
    corners = (-PANE, -PANE, 0), (PANE, -PANE, 0), (PANE, PANE, 0), (-PANE, PANE, 0)
    shape = Shape()
    for n in (0, 1, 2, 0, 2, 3):
        shape.vertices.extend((*corners[n], *corners[n], 0, 0))
    return shape


def depot():
    """Three platforms of pallets under an awning."""
    shape = Shape()
    for n in range(3):
        for k in range(10):
            shape.box((-2 + 2 * n, .15, -1.05 + .233 * k), (1.75, .025, .19), "old_wood", tone=.86 + .06 * (k * 5 % 5))
        for x in (-.75, 0, .75):
            for z in (-1., 0, 1.):
                shape.box((-2 + 2 * n + x, .06, z), (.12, .13, .2), "dark_wood", tone=1.1)
    for x in (-3.15, 0, 3.15):
        shape.bar((x, -.1, -1.5), (x, 2.33, -1.5), .055, "wood", 12, end=.045)
        shape.bar((x, -.1, 1.5), (x, 2.83, 1.5), .055, "wood", 12, end=.045)
        shape.bar((x, 2.28, -1.7), (x, 2.84, 1.7), .042, "wood", 10)
    for z, y in ((-1.5, 2.3), (1.5, 2.8)):
        shape.bar((-3.35, y - .06, z), (3.35, y - .06, z), .038, "wood", 10)

    def cloth(u, v):
        sag = .14 * abs(math.sin(2 * math.pi * u)) * math.sin(math.pi * v) + .03 * math.sin(9 * u) * math.sin(math.pi * v)
        return -3.35 + 6.7 * u, 2.33 + .57 * (1 - v) - sag, 1.8 - 3.6 * v
    shape.sheet(cloth, 36, 12, "awning", 1.05, inner=.7)
    for z, y in ((1.8, 2.90), (-1.8, 2.33)):        # hanging hem
        shape.sheet(lambda u, v, z=z, y=y: (-3.35 + 6.7 * u, y - .14 * v - .02 * math.sin(40 * u) * v, z + .02 * math.sin(30 * u) * v), 48, 2, "awning", .95)
    return shape


def rack():
    """Frame where the tools are kept, with its shelf."""
    shape = Shape()
    for x in (-.8, .8):
        shape.box((x, .72, 0), (.07, 1.5, .07), "wood")
        shape.box((x, .03, 0), (.08, .07, .6), "dark_wood", tone=1.1)
        shape.bar((x, .5, 0), (x, .05, .27), .02, "wood")
    for y in (1.35, .75):
        shape.box((0, y, .02), (1.75, .10, .03), "old_wood")
    for n in range(7):
        shape.bar((-.66 + .22 * n, 1.36, .03), (-.66 + .22 * n, 1.40, .12), .007, "steel", 6)
    shape.box((0, .30, .08), (1.6, .025, .30), "old_wood", tone=1.1)
    shape.box((-.45, .40, .08), (.42, .17, .22), "can", tone=.9)       # tool box
    shape.bar((-.60, .53, .08), (-.30, .53, .08), .012, "steel", 8)
    for x in (-.60, -.30):
        shape.bar((x, .47, .08), (x, .53, .08), .01, "steel", 6)
    return shape.turned((.3, .31, .08), ((.09, 0), (.13, .24), (.12, .24), (.09, .03)), "steel", sides=18)


def water():
    """Barrels on boards and a bucket."""
    shape = Shape()
    for n in range(4):
        shape.box((.3, .03, -.35 + .33 * n), (1.8, .04, .26), "old_wood", tone=.9 + .06 * (n % 3))
    profile = ((.27, .05), (.29, .06), (.29, .30), (.305, .32), (.305, .34), (.29, .36), (.29, .60), (.305, .62), (.305, .64), (.29, .66),
               (.29, .92), (.30, .935), (.28, .95), (.27, .925), (.02, .92))
    for x, z, paint in ((-.15, -.1, "blue"), (.75, .0, "blue"), (.3, .55, "rust")):
        shape.turned((x, 0, z), profile, paint, sides=28, tone=1. + .1 * x)
        shape.turned((x + .15, .92, z), ((.035, 0), (.035, .03), (.03, .035)), "steel", sides=10)
    shape.turned((-.75, 0, .5), ((.10, 0), (.14, .27), (.147, .275), (.135, .275), (.10, .03)), "steel", sides=20)
    return shape.bar((-.89, .27, .5), (-.61, .29, .5), .006, "steel", 6)


def cask():
    """Drinking water: a wooden cask on its stand, with a tap (+z) and a cup."""
    shape = Shape()
    for x in (-.24, .24):
        shape.box((x, .16, 0), (.09, .32, .52), "dark_wood", tone=1.1)
    shape.box((0, .34, 0), (.66, .05, .56), "wood")
    shape.turned((0, .37, 0), ((.21, 0), (.25, .10), (.28, .30), (.25, .50), (.21, .60)), "wood", sides=24, tone=1.1)
    for y, r in ((.05, .238), (.18, .272), (.42, .272), (.55, .238)):
        shape.turned((0, .37 + y - .02, 0), ((r, 0), (r + .006, .02), (r, .04)), "steel", sides=24, ends=False)
    shape.turned((0, .97, 0), ((.22, 0), (.20, .03), (.02, .035)), "old_wood", sides=20)
    shape.bar((0, .46, .22), (0, .46, .34), .018, "gold", 8)
    shape.bar((0, .46, .33), (0, .41, .33), .014, "gold", 8)
    return shape.turned((.20, .365, .22), ((.028, 0), (.035, .08), (.03, .08), (.025, .01)), "tin", sides=12, tone=1.2)


def filter_drum():
    """An old drum on feet, its front open on the layers: gravel, sand, charcoal, sand. Clear water runs into a bucket."""
    shape, r = Shape(), .30
    for n in range(3):
        a = n * math.tau / 3 + math.pi / 3
        shape.bar((.34 * math.sin(a), 0, .34 * math.cos(a)), (.25 * math.sin(a), .52, .25 * math.cos(a)), .028, "dark_wood", 8, 1.1)
    shape.turned((0, .50, 0), ((.02, 0), (r, .01), (r + .015, .03), (r, .06)), "can", sides=28)
    y = .56
    for paint, high, tone in (("gravel", .13, 1.), ("sole", .16, .8), ("carton", .22, 1.2), ("stone", .10, 1.1)):
        shape.turned((0, y, 0), ((r - .02, 0), (r - .02, high)), paint, sides=28, tone=tone, ends=False)
        y += high
    shape.turned((0, y, 0), ((r, 0), (r + .015, .02), (r, .10), (r + .015, .12), (r - .03, .12), (r - .03, .06), (.01, .05)), "can", sides=28)
    shape.turned((0, y + .06, 0), ((.01, .005), (r - .03, 0)), "blue", sides=28, tone=1.35)
    for n in range(4):
        a = n * math.tau / 4 + .8
        shape.box((r * math.sin(a), .5 * (.56 + y), r * math.cos(a)), (.05, y - .56, .02), "can", (a, 0, 0), .95)
    shape.bar((0, .50, 0), (0, .40, 0), .025, "steel", 8)
    shape.turned((0, 0, 0), ((.12, 0), (.16, .28), (.168, .285), (.15, .285), (.14, .22)), "tin", sides=20, tone=1.2, ends=False)
    return shape.turned((0, .22, 0), ((.01, .003), (.14, 0)), "blue", sides=20, tone=1.35)


def cauldron():
    """A pot which hangs over the fire from three poles."""
    shape, top = Shape(), (0, 1.35, 0)
    for n in range(3):
        a = n * math.tau / 3 + .5
        shape.bar((.62 * math.sin(a), 0, .62 * math.cos(a)), (-.05 * math.sin(a), 1.42, -.05 * math.cos(a)), .022, "dark_wood", 8, 1.1)
    shape.bar(top, (0, .86, 0), .008, "steel", 6)
    shape.turned((0, .50, 0), ((.04, 0), (.15, .02), (.21, .10), (.21, .20), (.18, .25), (.20, .27), (.17, .27), (.17, .22)), "steel", sides=24, tone=.8, ends=False)
    return shape.turned((0, .71, 0), ((.01, .004), (.18, 0)), "blue", sides=20, tone=1.2)


def dead_tree():
    """A bare trunk, forked and broken, which has stood dry for years."""
    shape, rng = Shape(), Random(12)
    shape.loft((0, 0, 0), ((-.4, .34, .32), (.0, .25, .24), (.25, .19, .18), (1.2, .155, .150, .03, .02), (2.4, .130, .125, -.02, .05), (3.4, .100, .098, .04, .02), (4.3, .068, .066, .10, -.02)), "old_wood", sides=16, rough=.05, pleats=.10, tone=.86)
    for n in range(5):              # roots
        a = n * math.tau / 5 + .4
        shape.bar((.12 * math.sin(a), .16, .12 * math.cos(a)), (.62 * math.sin(a), -.10, .62 * math.cos(a)), .085, "old_wood", 9, .82, end=.03)

    def limb(at, way, long, thick, depth):
        """A branch of three crooked parts, then two smaller ones."""
        for k in range(3):
            end = tuple(p + long / 3 * w for p, w in zip(at, way))
            shape.bar(at, end, thick * (1 - .22 * k), "old_wood", 9 if depth else 6, .84 + .05 * rng.random(), end=thick * (.78 - .22 * k))
            at, way = end, tuple(w + rng.uniform(-.28, .28) for w in way)
            size = math.sqrt(sum(w * w for w in way))
            way = tuple(w / size for w in way)
            if depth and k:
                turn = rng.uniform(0, math.tau)
                aside = tuple(.62 * w + v for w, v in zip(way, (.75 * math.sin(turn), .22, .75 * math.cos(turn))))
                size = math.sqrt(sum(w * w for w in aside))
                limb(at, tuple(w / size for w in aside), long * .58, thick * .48, depth - 1)
    for high, turn, up, long, thick in ((2.1, .9, .55, 1.9, .075), (2.7, 3.6, .75, 2.1, .080), (3.3, 5.2, .60, 1.7, .062), (3.7, 2.2, .95, 1.8, .060), (4.25, .3, 1.5, 1.5, .052)):
        flat = math.cos(math.atan(up))
        limb((.03, high, .02), (flat * math.sin(turn), math.sin(math.atan(up)), flat * math.cos(turn)), long, thick, 2)
    return shape
