"""Models of the lake: the filter bed, the spring, the mouth of its outlet, and its fish."""
import math

from .models_yard import FEET, stakes
from .shapes import Shape

WIDE, DEEP, TOP = 5.0, 3.0, .42         # metres of a filter bed, and height of its edge
MOUTH = .34                             # radius of the outlet


def stakes_filter_bed():
    return stakes(2.6, 1.6)


def filter_bed():
    """A frame of old beams full of gravel, where reeds drink what soils the water; it comes in on one side and leaves by the other."""
    shape = Shape()
    for side in (-1, 1):
        for n, y in enumerate((TOP - .10, TOP - .32, TOP - .54, TOP - .76)):
            shape.box((0, y, side * (DEEP / 2)), (WIDE + .1, .21, .09), "old_wood", (0, 0, .003 * side), .95 + .06 * (n % 2))
            shape.box((side * WIDE / 2, y, 0), (.09, .21, DEEP), "old_wood", (0, .004, 0), 1.02 - .06 * (n % 2))
        for x in (-WIDE / 2, -.85, .85, WIDE / 2):
            shape.bar((x, FEET, side * (DEEP / 2 + .08)), (x, TOP + .08, side * (DEEP / 2 + .08)), .05, "wood", 9, 1.05)
    for x in (-.85, .85):               # two weirs make three pools
        shape.box((x, TOP - .13, 0), (.07, .26, DEEP - .1), "wood", tone=.95)

    def stones(u, v):
        x, z = -WIDE / 2 + .05 + (WIDE - .1) * v, -DEEP / 2 + .05 + (DEEP - .1) * u
        return x, TOP - .19 + .03 * math.sin(7.3 * x + 4.1 * z) + .02 * math.sin(15.1 * x - 9.7 * z), z
    shape.sheet(stones, 30, 20, "gravel", .95)
    for n in range(46):                 # larger stones, then the reeds
        x, z = (n * .6180 % 1 - .5) * (WIDE - .3), (n * .7549 % 1 - .5) * (DEEP - .3)
        size = .05 + .05 * (n * 7 % 5) / 5
        shape.loft((x, TOP - .20, z), ((0, size, .8 * size), (size, .9 * size, .7 * size), (1.5 * size, .3 * size, .3 * size)), "stone", (n, .2, .1), 7, .9 + .06 * (n % 5), rough=.15, seed=n)
    for n in range(150):
        x, z = (n * .7549 % 1 - .5) * (WIDE - .3), (n * .5698 % 1 - .5) * (DEEP - .3)
        high, turn = .7 + .75 * (n * .3819 % 1), n * 2.4
        lean = .10 + .16 * (n * .271 % 1)
        shape.bar((x, TOP - .22, z), (x + lean * high * math.sin(turn), TOP - .22 + high, z + lean * high * math.cos(turn)), .011, "leaf" if n % 3 else "olive", 4, .95 + .08 * (n % 5), end=.003)
        if n % 8 == 0:
            tip = x + .04 * math.sin(turn), TOP - .22 + 1.08 * high, z + .04 * math.cos(turn)
            shape.bar((x, TOP - .22, z), tip, .007, "straw", 4)
            shape.bar((tip[0], tip[1] - .16, tip[2]), tip, .022, "dark_wood", 7, .9)
    shape.bar((-WIDE / 2 - .5, TOP - .02, -.6), (-WIDE / 2 + .2, TOP - .02, -.6), .06, "blue", 12)
    return shape.bar((WIDE / 2 - .2, TOP - .2, .6), (WIDE / 2 + .5, TOP - .24, .6), .06, "blue", 12)


def spring():
    """Boulders around a dark cleft."""
    shape = Shape()
    shape.loft((0, .15, -.25), ((-.35, .42, .20), (.05, .45, .24), (.30, .20, .12)), "soot", sides=14, rough=.10, seed=3, tone=.8)
    for n, (x, z, size) in enumerate(((-.75, -.15, .52), (.78, -.10, .47), (-.30, -.62, .58), (.38, -.66, .62), (-1.05, .55, .30), (1.08, .50, .34), (0, -.95, .50), (.62, .95, .20), (-.60, .98, .23))):
        shape.loft((x, -.25 * size, z), ((0, .95 * size, .85 * size), (.55 * size, size, .9 * size), (1.15 * size, .85 * size, .7 * size), (1.6 * size, .45 * size, .35 * size)),
                   "stone", (n * 1.3, .15 * math.sin(n), .12 * math.cos(2 * n)), 12, 1. + .05 * (n % 4), .8, .16, seed=n + 40)
    # a slab over the cleft
    return shape.loft((0, .46, -.42), ((0, .72, .42), (.10, .78, .46), (.20, .66, .36)), "stone", (.1, .10, .05), 12, 1.1, .7, .10, seed=77)


def intake():
    """Where the lake leaves by: stones set in a half circle, and a grating which keeps the fish."""
    shape = Shape()
    for n in range(9):
        a = math.pi * (n / 8 - .5)
        for k in range(2):
            shape.box((1.05 * math.sin(a), -.45 + .40 * k, .75 * math.cos(a)), (.46, .38, .34), "stone", (a, 0, .03 * (n % 3 - 1)), .9 + .07 * ((n + k) % 4))
    shape.box((0, .33, .95), (1.3, .13, .75), "concrete", (0, -.04, 0), 1.05)
    for n in range(11):
        shape.bar((-.75 + .15 * n, -.75, -.05), (-.75 + .15 * n, .34, .22), .016, "rust", 7)
    for y, z in ((-.35, .06), (.30, .22)):
        shape.bar((-.82, y, z), (.82, y, z), .022, "rust", 8)
    return shape


def outfall():
    """The end of the outlet in the wall of the pit, looking towards +z."""
    shape = Shape()
    profile = ((MOUTH, -1.4), (MOUTH + .06, -1.38), (MOUTH + .06, .55), (MOUTH, .57), (MOUTH - .05, .50), (MOUTH - .05, -.6), (.02, -.62))
    shape.turned((0, 0, 0), [(r, z) for r, z in profile], "concrete", (0, math.pi / 2, 0), 26, tone=.95, rough=.01)
    for n in range(8):
        a = n * math.tau / 8 + .3
        size = .22 + .07 * (n % 3)
        shape.loft((.62 * math.cos(a), .62 * math.sin(a) - .5 * size, -.1 - .08 * (n % 3)), ((0, size, .8 * size), (.6 * size, 1.05 * size, .9 * size), (1.3 * size, .5 * size, .5 * size)), "stone", (n, .2, .1), 9, .95 + .06 * (n % 3), .8, .16, seed=n + 9)
    return shape


def fish():
    """A trout, its head towards +z."""
    shape = Shape()
    rings = ((-.20, .004, .022), (-.14, .012, .024), (-.05, .030, .050), (.05, .036, .058), (.13, .028, .044), (.18, .012, .018), (.195, .003, .005))
    shape.loft((0, 0, 0), [(z, wide, high, 0, 0) for z, wide, high in rings], "khaki", (0, math.pi / 2, 0), 14, .9)
    shape.loft((0, -.012, 0), [(z, .86 * wide, .84 * high, 0, 0) for z, wide, high in rings[1:-1]], "white_fur", (0, math.pi / 2, 0), 12, 1.05)
    for tip in (.085, -.085):
        shape.face(((0, 0, -.18), (.002, tip, -.285), (0, tip * .25, -.25)), "olive", .9)
        shape.face(((0, 0, -.18), (0, tip * .25, -.25), (-.002, tip, -.285)), "olive", .9)
    for side in (1, -1):
        fin = (0, .045, .06), (0, .100, -.01), (0, .045, -.05)
        shape.face(fin[::side], "olive", .85)
        shape.loft((side * .024, .012, .150), ((-.004, .003, .003), (0, .007, .007), (.004, .003, .003)), "eye", (0, 0, math.pi / 2), 8)
    return shape


def swimmer():
    """The same seen from above through the water: a dark shape on its surface."""
    shape = Shape()
    outline = (0, .22), (.040, .13), (.044, .03), (.026, -.08), (.008, -.17), (.050, -.27), (0, -.235), (-.050, -.27), (-.008, -.17), (-.026, -.08), (-.044, .03), (-.040, .13)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        shape.face(((0, 0, 0), (a[0], 0, a[1]), (b[0], 0, b[1])), "blue", .62)
        shape.face(((0, 0, 0), (b[0], 0, b[1]), (a[0], 0, a[1])), "blue", .62)
    return shape
