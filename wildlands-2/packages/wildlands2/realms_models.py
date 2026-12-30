"""Models and signs of the ten realms, added to the shared ones."""

from functools import partial
import math

from .finale import cuboid
from .models import CATALOG, GOLD, SYMBOLS, boxes, dome, tube
from .realms import BARK, CHAR, DUSKLEAF, EMBER, ESSENCE, LAND, PALELEAF, QUARTZ
from .voxels import (BLUE, BRONZE, BULB, CANOPY, CLOTHING, CROP, DARK, FLUID, FRAME, HULL, RED, RELIC, SILICA, SOLAR,
                     TRUNK, VIOLET)

SYMBOLS.update({
    "diamond": ("..#..", ".#.#.", "#...#", ".#.#.", "..#.."),
    "four": ("#...#", ".....", ".....", ".....", "#...#"),
    "six": ("#...#", ".....", "#...#", ".....", "#...#"),
    "nine": ("#.#.#", ".....", "#.#.#", ".....", "#.#.#"),
    "earth": (".....", "..#..", ".###.", "#####", "#####"),
    "flame": ("..#..", ".##..", ".###.", "##.##", ".###."),
    "wind": (".##..", "...#.", "####.", ".....", "####."),
    "moon": (".###.", "##...", "##...", "##...", ".###."),
    "magnet": ("##.##", "#...#", "#...#", "#...#", ".###."),
    "clock": ("#####", ".#.#.", "..#..", ".#.#.", "#####"),
    "pillar": ("#####", ".###.", ".###.", ".###.", "#####"),
    "waves": (".#.#.", "#.#.#", ".....", ".#.#.", "#.#.#"),
    "sprout": (".#.#.", "##.##", "..#..", "..#..", "#####"),
    "cycle": (".###.", "#...#", "#.#.#", "#..##", ".##.#"),
    "arrows": ("..#..", "...#.", "#####", "...#.", "..#.."),
    "seed": (".....", "..#..", ".###.", "..#..", "....."),
    "tree": (".###.", "#####", ".###.", "..#..", "..#.."),
    "fruit": ("...#.", "..#..", ".###.", ".###.", "....."),
    "plus": ("..#..", "..#..", "#####", "..#..", "..#.."),
    "minus": (".....", ".....", "#####", ".....", "....."),
    "disc": (".####", "#..##", "#..##", "#..##", ".####"),
    "heart": (".#.#.", "#####", "#####", ".###.", "..#.."),
})
ELEMENTS = ("earth", "drop", "flame", "wind", "sun", "moon", "magnet", "leaf", "clock")


def layered(trunk, height, levels, leaf):
    """Tree made of slabs: (height, width) of each level."""
    def build(vertices):
        tube(vertices, (0, 0, 0), .22, height, trunk, .7, 6)
        for index, (y, width) in enumerate(levels):
            cuboid(vertices, (0, y, 0), (width, .46, width*.7), leaf)
            cuboid(vertices, (0, y+.04, 0), (width*.7, .46, width), leaf)
    return build


def willow(vertices):
    tube(vertices, (0, 0, 0), .26, 3.4, TRUNK, .8, 6)
    cuboid(vertices, (0, 3.6, 0), (2.4, .6, 1.6), CANOPY)
    cuboid(vertices, (0, 3.65, 0), (1.6, .6, 2.4), CANOPY)
    for index in range(10):
        angle = math.tau*index/10
        long = 1.2+.7*((index*7) % 3)/2
        cuboid(vertices, (math.cos(angle)*1.25, 3.4-long/2, math.sin(angle)*1.25), (.24, long, .24), CANOPY)


def charred(vertices):
    tube(vertices, (0, 0, 0), .24, 3.1, CHAR, .5, 6)
    for x, y, z, w, d in ((.45, 1.9, 0, .9, .12), (-.35, 2.4, .1, .7, .12), (0, 2.7, .4, .12, .8)):
        cuboid(vertices, (x, y, z), (w, .12, d), CHAR)
    for x, z in ((.85, 0), (0, .8)):
        cuboid(vertices, (x, 2.15 if x else 2.95, z), (.1, .5, .1), CHAR)
    cuboid(vertices, (0, .5, .2), (.1, .5, .1), EMBER)


def shade(vertices):
    """Tree with a wide roof of dark leaves."""
    tube(vertices, (0, 0, 0), .3, 4., CHAR, .6, 6)
    for x, y, z, w in ((0, 4.1, 0, 3.4), (.9, 3.4, .5, 1.6), (-.8, 3.6, -.7, 1.7), (0, 4.5, 0, 2.)):
        cuboid(vertices, (x, y, z), (w, .4, w*.8), DUSKLEAF)
    for x, z in ((1.3, .9), (-1.2, -.9), (-1., 1.)):
        cuboid(vertices, (x, 3.4, z), (.12, .9, .12), DUSKLEAF)


def shards(material, tips):
    def build(vertices):
        for x, z, height, width in tips:
            tube(vertices, (x, 0, z), width, height*.7, material, .85, 5)
            tube(vertices, (x, height*.7, z), width*.85, height*.3, material, .05, 5)
    return build


def oak(vertices):
    tube(vertices, (0, 0, 0), .32, 2.9, TRUNK, .75, 7)
    for x, y, z, w, h in ((0, 3.5, 0, 2.9, 1.1), (.8, 3.1, .6, 1.5, .8), (-.8, 3.2, -.6, 1.6, .8), (0, 4.3, 0, 1.7, .8)):
        cuboid(vertices, (x, y, z), (w, h, w*.86), CANOPY)


def isle(index, vertices):
    """Floating island of a realm, its roots hanging below."""
    soil = LAND+index
    for depth, radius in enumerate((3.6, 3.2, 2.4, 1.5, .7)):
        tube(vertices, (0, -depth*1.1-1.1, 0), radius*(.86 if depth else .97), 1.1, soil, 1.1 if depth else 1.03, 10)
    for angle in (.4, 1.9, 3.3, 5.):
        x, z = math.sin(angle)*2.1, math.cos(angle)*2.1
        cuboid(vertices, (x, -3.4, z), (.2, 3.4, .2), BARK)
    if index == 0:
        for x, z, h in ((-1.2, 0, 2.2), (1.2, 0, 2.2)):
            cuboid(vertices, (x, h/2, z), (.6, h, .6), HULL)
        cuboid(vertices, (0, 2.4, 0), (3.4, .5, .9), HULL)
    elif index == 1:
        cuboid(vertices, (0, .06, .6), (2.6, .14, 5.4), FLUID)
        cuboid(vertices, (0, -3.4, 3.4), (1.6, 7., .16), FLUID)
    elif index == 2:
        tube(vertices, (0, 0, 0), 2.2, 2.2, DARK, .4, 9)
        cuboid(vertices, (0, 2.25, 0), (.9, .16, .9), EMBER)
    elif index == 3:
        cuboid(vertices, (0, 1.8, 0), (1., 3.6, 1.), HULL)
        for width, height, axis in ((4., .4, 0), (.4, 4., 1)):
            cuboid(vertices, (0, 3.2, .7), (width, height, .1), CLOTHING)
    elif index == 4:
        shards(QUARTZ, ((0, 0, 4.4, .7), (1.2, .6, 2.6, .5), (-1.1, .5, 3., .5)))(vertices)
    elif index == 5:
        shade(vertices)
    elif index == 6:
        shards(LAND+6, ((0, 0, 3.8, .6), (1.3, -.5, 2.4, .5), (-1.2, .8, 2.8, .5)))(vertices)
        cuboid(vertices, (0, .5, -1.4), (1.6, 1., 1.), BRONZE)
    elif index == 7:
        oak(vertices)
    else:
        cuboid(vertices, (0, 1.6, 0), (1.5, 3.2, 1.5), HULL)
        cuboid(vertices, (0, 3.6, 0), (2., .8, 2.), SOLAR)
        cuboid(vertices, (0, 2.3, .8), (1., 1., .1), GOLD)


def glider(vertices):
    """Seated pilot under a wing, facing +z."""
    for step in range(5):
        for side in (-1, 1):
            cuboid(vertices, (side*(.35+step*.62), .62-step*.05, -.16*step), (.66, .05, 1.2-.14*step),
                   CLOTHING if step % 2 else BLUE)
    cuboid(vertices, (0, .3, .1), (.08, .6, .08), FRAME)
    cuboid(vertices, (0, 0, -.1), (.1, .1, 2.3), FRAME)
    cuboid(vertices, (0, .28, -1.2), (.06, .6, .5), RED)
    cuboid(vertices, (0, .05, -1.2), (1.3, .05, .42), CLOTHING)
    cuboid(vertices, (0, .1, .1), (.34, .44, .3), 16)
    cuboid(vertices, (0, .42, .14), (.24, .24, .24), 17)
    cuboid(vertices, (0, -.12, .42), (.3, .14, .5), 18)


def mill(blades):
    """Wheel of a windmill with the blades mounted so far, facing +z."""
    def build(vertices):
        cuboid(vertices, (0, 0, .2), (.5, .5, .6), BRONZE)
        for index in range(blades):
            x, y = ((0, 1), (1, 0), (0, -1), (-1, 0))[index]
            for step in range(4):
                away = .8+step*.75
                cuboid(vertices, (x*away+y*.3, y*away-x*.3, .35), (.75 if x else 1., .75 if y else 1., .08), CLOTHING)
            cuboid(vertices, (x*1.8, y*1.8, .42), (3.4 if x else .12, 3.4 if y else .12, .1), FRAME)
    return build


def golem(joints):
    """Kneeling guardian, which straightens up as its joints come back."""
    def build(vertices):
        up = .5*(joints > 2)
        cuboid(vertices, (0, 1.9+up, 0), (1.5, 1.5, .9), HULL)
        cuboid(vertices, (0, 1.95+up, .48), (.5, .5, .08), ESSENCE+6 if joints > 2 else DARK)
        cuboid(vertices, (0, 3.05+up, .05), (.8, .7, .7), HULL)
        for x in (-.2, .2):
            cuboid(vertices, (x, 3.1+up, .42), (.14, .12, .05), GOLD if joints > 2 else DARK)
        for index, x in enumerate((-1.05, 1.05)):
            ready = joints > index
            cuboid(vertices, (x, 2.1+up, 0), (.5, 1.1, .6), HULL)
            cuboid(vertices, (x, 1.4+up, .1), (.4, .3, .5), BRONZE if ready else DARK)
            cuboid(vertices, (x, .8+up, .2), (.5, .9, .6), HULL)
        for x in (-.42, .42):
            cuboid(vertices, (x, .75+up/2, 0), (.56, 1.1+up, .7), HULL)
            cuboid(vertices, (x, .7, .3), (.4, .3, .3), BRONZE if joints > 2 else DARK)
            cuboid(vertices, (x, .15, .2), (.62, .3, 1.), DARK)
    return build


def deer(pose, vertices):
    """Animal of the fossil forest: still, or one of the four poses of its walk."""
    cuboid(vertices, (0, .85, 0), (.42, .46, 1.05), 17)
    cuboid(vertices, (0, 1.2, .55), (.24, .6, .26), 17)
    cuboid(vertices, (0, 1.5, .7), (.26, .26, .46), 17)
    for x in (-.14, .14):
        cuboid(vertices, (x*1.3, 1.8, .56), (.05, .5, .05), TRUNK)
        cuboid(vertices, (x*2.2, 1.95, .56), (.24, .05, .05), TRUNK)
        for z in (-.4, .4):
            swing = .22*math.sin(math.pi/2*pose+(math.pi if x*z > 0 else 0)) if pose else 0.
            cuboid(vertices, (x, .48, z+swing*.4), (.14, .36, .15), TRUNK)
            cuboid(vertices, (x, .16, z+swing), (.12, .34, .12), TRUNK)
    cuboid(vertices, (0, .98, -.56), (.14, .2, .12), CLOTHING)


def statue(vertices):
    cuboid(vertices, (0, .3, 0), (1., .6, 1.), HULL)
    cuboid(vertices, (0, 1.2, 0), (.6, 1.2, .5), HULL)
    cuboid(vertices, (0, 2.05, .04), (.44, .5, .44), HULL)
    cuboid(vertices, (0, 1.45, .45), (.16, .16, .7), BRONZE)
    cuboid(vertices, (0, 1.45, .85), (.26, .26, .1), GOLD)


def pendulum(vertices):
    for x in (-.7, .7):
        cuboid(vertices, (x, 1.3, 0), (.12, 2.6, .2), FRAME)
    cuboid(vertices, (0, 2.6, 0), (1.6, .16, .26), FRAME)


def bob(vertices):
    """Moving part of a pendulum, around its axis."""
    cuboid(vertices, (0, -.8, 0), (.06, 1.6, .06), BRONZE)
    cuboid(vertices, (0, -1.6, 0), (.5, .5, .16), BRONZE)


def night_flower(open_):
    def build(vertices):
        cuboid(vertices, (0, .35, 0), (.08, .7, .08), CROP)
        cuboid(vertices, (.16, .25, 0), (.26, .05, .14), CROP)
        cuboid(vertices, (-.16, .35, 0), (.26, .05, .14), CROP)
        if open_:
            for x, z in ((.24, 0), (-.24, 0), (0, .24), (0, -.24)):
                cuboid(vertices, (x, .78, z), (.24, .08, .24), ESSENCE+5)
            cuboid(vertices, (0, .82, 0), (.2, .14, .2), GOLD)
        else:
            cuboid(vertices, (0, .8, 0), (.18, .3, .18), DUSKLEAF)
    return build


def basin(vertices):
    for x, z, w, d in ((-.6, 0, .16, 1.36), (.6, 0, .16, 1.36), (0, -.6, 1.36, .16), (0, .6, 1.36, .16)):
        cuboid(vertices, (x, .8, z), (w, 1.6, d), HULL)
    cuboid(vertices, (0, .1, 0), (1.2, .2, 1.2), HULL)


def crucible(vertices):
    tube(vertices, (0, 0, 0), 1., .5, HULL, .8, 10)
    tube(vertices, (0, .5, 0), .7, .7, BRONZE, 1.6, 10)
    cuboid(vertices, (0, 1.22, 0), (1.3, .08, 1.3), ESSENCE+9)


def germ(vertices):
    tube(vertices, (0, 0, 0), .5, 3., TRUNK, .5, 8)
    for index in range(7):
        angle = math.tau*index/7
        cuboid(vertices, (math.cos(angle)*.9, 2.4+.2*(index % 3), math.sin(angle)*.9), (.9, .16, .9), CANOPY)
    dome(vertices, (0, 3., 0), .8, 1.1, BULB, 4, 9)


def orb(material):
    def build(vertices):
        dome(vertices, (0, 0, 0), 1., 1., material, 4, 10)
        dome(vertices, (0, 0, 0), 1., -1., material, 4, 10)
    return build


CATALOG.update({
    "pine": layered(TRUNK, 4.6, ((1.7, 2.5), (2.5, 2.1), (3.3, 1.6), (4.1, 1.1), (4.8, .6)), CANOPY),
    "poplar": layered(TRUNK, 4.4, ((1.9, 1.1), (2.6, 1.5), (3.3, 1.5), (4., 1.2), (4.6, .7)), PALELEAF),
    "willow": willow, "charred": charred, "shade": shade, "oak": oak,
    "quartz": shards(QUARTZ, ((0, 0, 3., .5), (.6, .3, 1.7, .36), (-.5, .35, 2.1, .34), (.1, -.55, 1.3, .3))),
    "spike": shards(LAND+6, ((0, 0, 3.4, .55), (.7, .2, 1.9, .4), (-.6, -.3, 2.3, .4))),
    "boulder": boxes(((0, .35, 0), (1.5, .9, 1.2), HULL), ((.4, .8, .1), (.8, .6, .8), HULL), ((-.6, .2, .5), (.6, .5, .6), HULL)),
    **{f"isle{index}": partial(isle, index) for index in range(9)},
    **{f"mill{blades}": mill(blades) for blades in range(5)},
    **{f"golem{joints}": golem(joints) for joints in range(4)},
    **{f"orb{index}": orb(ESSENCE+index) for index in range(10)},
    "glider": glider, **{f"deer{pose}": partial(deer, pose) for pose in range(5)}, "statue": statue, "pendulum": pendulum, "bob": bob, "germ": germ,
    "night flower": night_flower(True), "bud": night_flower(False), "stone basin": basin, "crucible": crucible,
    "strata": boxes(((0, .25, 0), (.9, .5, .9), HULL), ((0, .55, 0), (.92, .14, .92), DARK), ((0, .8, 0), (.86, .4, .86), HULL)),
    "fossil": boxes(((0, .06, 0), (1., .12, .8), SILICA), ((0, .16, 0), (.6, .1, .1), HULL), ((.2, .16, .16), (.1, .1, .3), HULL),
                    ((-.1, .16, -.14), (.1, .1, .3), HULL)),
    "vane": boxes(((0, .8, 0), (.1, 1.6, .1), FRAME), ((0, 1.6, 0), (.1, .1, 1.2), BRONZE), ((0, 1.6, -.5), (.06, .4, .4), RED),
                  ((0, 1.6, .6), (.2, .2, .2), GOLD)),
    "turbine": boxes(((0, .9, 0), (.3, 1.8, .3), FRAME), ((0, 2., 0), (.5, .5, .9), BRONZE), ((0, 2., .5), (2.6, .2, .08), CLOTHING),
                     ((0, 2., .5), (.2, 2.6, .08), CLOTHING)),
    "prism stand": boxes(((0, .5, 0), (.5, 1., .5), HULL), ((0, 1.3, 0), (.5, .5, .5), QUARTZ)),
    "mirror": boxes(((0, .5, 0), (.14, 1., .14), FRAME), ((0, 1.35, 0), (.9, .9, .08), SILICA), ((0, 1.35, -.06), (1., 1., .05), BRONZE)),
    "brazier": boxes(((0, .3, 0), (.2, .6, .2), DARK), ((0, .7, 0), (.7, .2, .7), BRONZE), ((0, .95, 0), (.4, .4, .4), EMBER),
                     ((0, 1.25, 0), (.2, .3, .2), GOLD)),
    "den": boxes(((-.8, .5, 0), (.2, 1., 1.4), FRAME), ((.8, .5, 0), (.2, 1., 1.4), FRAME), ((0, 1.1, 0), (2., .24, 1.7), CANOPY),
                 ((0, .5, -.7), (1.8, 1., .2), FRAME)),
    "horseshoe": boxes(((0, .4, 0), (.6, .8, .6), FRAME), ((0, 1., 0), (1.1, .3, .3), HULL), ((-.45, 1.4, 0), (.24, .6, .3), RED),
                       ((.45, 1.4, 0), (.24, .6, .3), BLUE)),
    "weight": boxes(((0, .4, 0), (.86, .8, .86), DARK), ((0, .84, 0), (.4, .1, .4), BRONZE)),
    "stele": boxes(((0, .8, 0), (1., 1.6, .3), HULL), ((0, .1, 0), (1.2, .2, .6), HULL)),
    "socle": boxes(((0, .35, 0), (.8, .7, .8), HULL), ((0, .74, 0), (.96, .1, .96), BRONZE)),
    "moon lamp": boxes(((0, .8, 0), (.12, 1.6, .12), FRAME), ((0, 1.75, 0), (.4, .4, .4), GOLD), ((0, 2.02, 0), (.5, .1, .5), BRONZE)),
    "dark lamp": boxes(((0, .8, 0), (.12, 1.6, .12), FRAME), ((0, 1.75, 0), (.4, .4, .4), DARK), ((0, 2.02, 0), (.5, .1, .5), BRONZE)),
    "wide wheel": boxes(*(((math.cos(math.tau*step/12)*.8, .95+math.sin(math.tau*step/12)*.8, 0), (.34, .34, .2), BRONZE)
                          for step in range(12)), ((0, .95, 0), (1.4, .16, .14), BRONZE), ((0, .95, 0), (.16, 1.4, .14), BRONZE)),
    "crack": boxes(((0, .5, 0), (.9, 1., .9), RELIC)),
    "bones": boxes(((0, .08, 0), (.9, .12, .14), SILICA), ((.44, .1, 0), (.16, .2, .3), SILICA), ((-.44, .1, 0), (.16, .2, .3), SILICA)),
    "violet glass": boxes(((0, .4, 0), (.5, .8, .5), VIOLET)),
})
