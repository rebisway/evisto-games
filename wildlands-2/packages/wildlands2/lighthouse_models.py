"""Models of the world without a day, added to the shared ones."""

import math

from .finale import cuboid
from .lighthouse import BEAM, CRAG, CRYSTAL, GILT, LANTERN, SLATE, WHITE
from .mechanical_models import bar, ring
from .models import GOLD, boxes, dome, tube
from .voxels import BRONZE, BULB, CANOPY, CROP, DARK, FRAME, GLASS, HULL, RED, SILICA, TRUNK, VIOLET


def fir(vertices):
    tube(vertices, (0, 0, 0), .2, 2.2, TRUNK, .8, 6)
    for level, (height, radius) in enumerate(((1.2, 1.7), (2.3, 1.4), (3.4, 1.05), (4.5, .7), (5.4, .4))):
        tube(vertices, (0, height, 0), radius, 1.5, CANOPY, .12, 8)
        for index in range(4):               # tips of the branches
            angle = math.tau*(index+.5*(level % 2))/4
            cuboid(vertices, (radius*.86*math.sin(angle), height+.08, radius*.86*math.cos(angle)), (.34, .2, .34), CANOPY)


def oak(vertices):
    tube(vertices, (0, 0, 0), .26, 2.6, TRUNK, .8, 6)
    for x, y, z, radius in ((0, 3.6, 0, 1.5), (1., 3.1, .4, 1.), (-.9, 3.3, .5, 1.05), (.1, 3.2, -1., 1.05), (.1, 4.6, .1, .95)):
        dome(vertices, (x, y, z), radius, radius*.8, CANOPY, 3, 8)
        dome(vertices, (x, y, z), radius, -radius*.45, CANOPY, 2, 8)


def lantern_tree(vertices):
    """Forked tree whose fruits shine in the dark."""
    tube(vertices, (0, 0, 0), .24, 2.4, TRUNK, .8, 6)
    for side in (-1, 1):
        for step in range(4):
            cuboid(vertices, (side*(.2+step*.3), 2.3+step*.42, 0), (.3, .56, .26), TRUNK)
        dome(vertices, (side*1.3, 3.9, 0), 1.25, .9, CANOPY, 3, 8)
        dome(vertices, (side*1.3, 3.9, 0), 1.25, -.4, CANOPY, 2, 8)
        for index in range(4):
            angle = math.tau*index/4+side*.4
            x, z = side*1.3+.95*math.sin(angle), .95*math.cos(angle)
            drop = .5+.25*(index % 3)
            cuboid(vertices, (x, 3.75-drop/2, z), (.03, drop, .03), CROP)
            cuboid(vertices, (x, 3.7-drop, z), (.2, .26, .2), BULB)


def toadstool(vertices):
    for x, z, high, wide in ((0, 0, .9, .52), (.5, .25, .5, .32), (-.38, .36, .36, .26)):
        tube(vertices, (x, 0, z), wide*.24, high, SILICA, .8, 6)
        dome(vertices, (x, high, z), wide, wide*.6, BULB, 3, 9)
        for index in range(3):
            angle = math.tau*index/3+x
            cuboid(vertices, (x+wide*.55*math.sin(angle), high+wide*.46, z+wide*.55*math.cos(angle)), (.09, .06, .09), HULL)


def spikes(material, parts):
    def build(vertices):
        for x, z, height, width in parts:
            tube(vertices, (x, 0, z), width, height*.75, material, .85, 6)
            tube(vertices, (x, height*.75, z), width*.85, height*.25, material, .05, 6)
    return build


def shadow(vertices):
    """Creature of shadow: a cloak without feet, two eyes."""
    tube(vertices, (0, 0, 0), .62, .5, DARK, .82, 9)
    tube(vertices, (0, .5, 0), .51, .8, DARK, .62, 9)
    dome(vertices, (0, 1.3, 0), .36, .4, DARK, 3, 9)
    for side in (-1, 1):
        cuboid(vertices, (side*.14, 1.42, .30), (.1, .13, .06), CRYSTAL)
        cuboid(vertices, (side*.12, 1.78, 0), (.1, .26, .1), DARK)
    for index in range(7):
        angle = math.tau*index/7
        cuboid(vertices, (.58*math.sin(angle), .02, .58*math.cos(angle)), (.18, .24, .18), DARK)


def lens(vertices):
    """Great lens in its golden ring, around its middle."""
    ring(vertices, 1.55, 1.85, .34, GILT, 24)
    for index in range(6):
        bar(vertices, math.tau*index/6, 0., 1.6, .07, .2, GILT)
    ring(vertices, .02, 1.55, .12, GLASS, 24)
    for index in range(6):
        angle = math.tau*(index+.5)/6
        cuboid(vertices, (1.85*math.sin(angle), 1.85*math.cos(angle), 0), (.24, .24, .44), WHITE)


def standing(build, height):
    """A model around its middle, raised on two feet."""
    def made(vertices):
        start = len(vertices)
        build(vertices)
        for index in range(start+1, len(vertices), 8):
            vertices[index] += height
        for side in (-1, 1):
            cuboid(vertices, (side*1.6, height/2, 0), (.26, height, .4), SLATE)
        cuboid(vertices, (0, .1, 0), (3.6, .2, 1.1), SLATE)
    return made


def disc(material, radius, teeth):
    """Heavenly disc on a post, with marks around its rim."""
    def build(vertices):
        start = len(vertices)
        ring(vertices, .02, radius, .16, material, 20)
        for index in range(teeth):
            bar(vertices, math.tau*index/teeth, radius, radius*1.35, radius*.26, .14, GOLD)
        for index in range(start+1, len(vertices), 8):
            vertices[index] += 1.9
        cuboid(vertices, (0, .5, 0), (.2, 1., .2), FRAME)
    return build


def core(vertices):
    """The core of the sun, around its middle."""
    for sign in (1, -1):
        dome(vertices, (0, 0, 0), .55, sign*.55, LANTERN, 5, 12)
    for index in range(8):
        angle = math.tau*index/8
        cuboid(vertices, (.74*math.sin(angle), 0, .74*math.cos(angle)), (.14, .14, .14), GOLD)


def sky_ring(radius, material, studs):
    """Ring of the mechanism of the sky, around its middle."""
    def build(vertices):
        ring(vertices, radius-.35, radius+.35, .5, material, 48)
        for index in range(studs):
            angle = math.tau*index/studs
            cuboid(vertices, (radius*math.sin(angle), radius*math.cos(angle), 0), (.9, .9, .9), CRYSTAL if index % 3 else LANTERN)
    return build


def cabin(vertices):
    """Cabin of light: a round floor, a rail and a halo."""
    tube(vertices, (0, -.2, 0), 1.5, .2, GILT, 1., 16)
    for index in range(8):
        angle = math.tau*index/8
        cuboid(vertices, (1.38*math.sin(angle), .5, 1.38*math.cos(angle)), (.08, 1., .08), GILT)
        cuboid(vertices, (1.38*math.sin(angle), 1.05, 1.38*math.cos(angle)), (.5, .08, .5), LANTERN)


FIELD = boxes(((0, .3, 0), (1.1, .7, .9), CRAG), ((.5, .2, .4), (.7, .5, .6), CRAG), ((-.45, .15, -.4), (.6, .4, .5), CRAG))
POST = ((0, 1.2, 0), (.16, 2.4, .16), BEAM), ((0, .1, 0), (.5, .2, .5), SLATE), ((.2, 2.3, 0), (.5, .1, .1), BEAM)
MODELS = {
    "fir": fir, "oak tree": oak, "lantern tree": lantern_tree, "toadstool": toadstool, "boulders": FIELD,
    "torch stand": boxes(((0, .7, 0), (.14, 1.4, .14), BEAM), ((0, 1.42, 0), (.3, .12, .3), FRAME), ((0, 1.62, 0), (.22, .32, .22), LANTERN),
                         ((0, 1.84, 0), (.12, .16, .12), GOLD)),
    "bare post": boxes(*POST),
    "street lamp": boxes(*POST, ((.4, 1.98, 0), (.32, .4, .32), LANTERN), ((.4, 2.22, 0), (.42, .08, .42), FRAME), ((.4, 1.76, 0), (.4, .06, .4), FRAME)),
    "pit prop": boxes(((0, 1.9, -1.8), (.4, 3.8, .4), BEAM), ((0, 1.9, 1.8), (.4, 3.8, .4), BEAM), ((0, 3.7, 0), (.5, .4, 4.4), BEAM)),
    "low crystal": spikes(BULB, ((0, 0, 1.1, .2), (.2, .1, .6, .14), (-.18, .1, .7, .13))),
    "high crystal": spikes(VIOLET, ((0, 0, 1.3, .17), (.2, -.1, .9, .12), (-.2, .05, .8, .12))),
    "great crystal": spikes(CRYSTAL, ((0, 0, 2., .4), (.4, .2, 1.2, .24), (-.36, .24, 1.4, .24), (.05, -.42, 1., .2))),
    "lens stand": boxes(((0, .5, 0), (.3, 1., .3), SLATE), ((0, .08, 0), (.8, .16, .8), SLATE), ((0, 1.5, 0), (.12, 1., 1.), CRYSTAL),
                        ((0, 2.04, 0), (.24, .12, 1.1), GILT), ((0, .96, 0), (.24, .12, 1.1), GILT), ((0, 1.5, .54), (.24, 1.1, .12), GILT),
                        ((0, 1.5, -.54), (.24, 1.1, .12), GILT)),
    "lens segment": boxes(((0, .5, 0), (.9, .8, .1), CRYSTAL), ((0, .08, 0), (1., .1, .2), GILT), ((0, .92, 0), (.6, .1, .2), GILT)),
    "master lens": standing(lens, 2.1), "bare lens": lens,
    "receiver": boxes(((0, .5, 0), (.2, 1., .2), FRAME), ((0, 1.5, 0), (1.3, 1.1, .1), SILICA), ((0, 1.5, .02), (.3, .3, .14), RED),
                      ((0, .06, 0), (.8, .12, .6), SLATE)),
    "tube": boxes(((0, .4, 0), (.5, .5, 1.5), BRONZE), ((0, .4, .78), (.62, .62, .14), GILT)),
    "telescope": boxes(((0, .5, 0), (.5, 1., .5), SLATE), ((0, .06, 0), (1.4, .12, 1.4), SLATE), ((0, 1.5, 0), (.36, .5, .5), GILT),
                       ((0, 2., .5), (.8, .8, 1.4), BRONZE), ((0, 2.5, 1.6), (.8, .8, 1.4), BRONZE), ((0, 3., 2.7), (.94, .94, 1.2), GILT),
                       ((0, 1.6, -.4), (.4, .4, .7), GILT)),
    "reflector": boxes(((0, .5, 0), (.2, 1., .2), SLATE), ((0, .06, 0), (.8, .12, .8), SLATE), ((0, 1.6, 0), (1.5, 1.2, .1), SILICA),
                       ((0, 1.6, -.08), (1.7, 1.4, .08), GILT)),
    "sun disc": disc(LANTERN, .7, 12), "moon disc": disc(CRYSTAL, .6, 3),
    "solar core": core, "shadow": shadow, "light cabin": cabin,
    "ring0": sky_ring(16., GILT, 12), "ring1": sky_ring(12., SLATE, 9), "ring2": sky_ring(8., GILT, 6),
    "light ray": boxes(((0, 0, 0), (.0014, .0014, 1.), LANTERN)), "great ray": boxes(((0, 0, 0), (.007, .007, 1.), LANTERN)), "wide ray": boxes(((0, 0, 0), (.006, .006, 1.), LANTERN)),
    "daisy": boxes(((0, .25, 0), (.05, .5, .05), CROP), ((0, .52, 0), (.34, .06, .34), HULL), ((0, .57, 0), (.14, .06, .14), GOLD)),
}
