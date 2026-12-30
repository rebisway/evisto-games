"""Models of the drowned lands: plants, fish, vessels, machines and swimmers. Vessels face +z, their waterline at y = 0."""

from functools import partial
import math

from .drowned import (BUBBLE, CANVAS, CORAL, DECK, GLOW, KELP, LAMP, RIVERBED, ROOFTOP, RUST,
                      SITES_OF_BLOCKS, TOWER, WEED, YELLOW)
from .finale import cuboid
from .models import GOLD, SYMBOLS, boxes, dome, tube
from .render import quad
from .voxels import (BLUE, BRONZE, CANOPY, CLOTHING, DARK, FRAME, GLASS, GREEN, HULL, PAD, PIPE, RED, RELIC, ROCK, SILICA,
                     SOLAR, TRUNK)

SYMBOLS.update({
    "anchor": ("..#..", ".###.", "..#..", "#.#.#", ".###."),
    "sail": ("..#..", ".##..", "###..", "..#..", "#####"),
    "tower": (".###.", ".#.#.", ".###.", ".#.#.", ".###."),
    "arch": (".###.", "#####", "#...#", "#...#", "#...#"),
    "peak": (".....", "..#..", ".###.", "#####", "#####"),
    "house": ("..#..", ".###.", "#####", ".#.#.", ".#.#."),
    "fish": (".....", ".##.#", "#####", ".##.#", "....."),
    "crate": ("#####", "##.##", "#.#.#", "##.##", "#####"),
    "rotor": ("##..#", ".##.#", "..#..", "#.##.", "#..##"),
    "plus": ("..#..", "..#..", "#####", "..#..", "..#.."),
    "minus": (".....", ".....", "#####", ".....", "....."),
    "port": ("#...#", "#...#", "#...#", "#####", ".###."),
})


# Plants.
def palm_tree(vertices):
    for step in range(5):
        cuboid(vertices, (.06*step*step*.6, .5+step, 0), (.34-.03*step, 1.04, .34-.03*step), TRUNK)
    for index in range(8):
        angle = math.tau*index/8
        for step, (away, height, size) in enumerate(((.5, 5.1, .8), (1.1, 5., .7), (1.65, 4.65, .55), (2., 4.2, .4))):
            cuboid(vertices, (.6+math.cos(angle)*away, height+.12*(index % 2), math.sin(angle)*away), (size, .1, size), CANOPY)
    for x, z in ((.8, .2), (.4, -.2), (.5, .3)):
        cuboid(vertices, (x, 4.75, z), (.26, .28, .26), TRUNK)


def weeds(height, count):
    def build(vertices):
        for index in range(count):
            angle, away = index*2.4, .12+.16*index
            x, z = away*math.cos(angle), away*math.sin(angle)
            tall = height*(.6+.4*((index*7) % 5)/4)
            for step in range(int(tall/.7)):
                lean = .12*math.sin(step*.9+index)
                cuboid(vertices, (x+lean, .35+step*.7, z+.1*math.cos(step*.7+index)), (.12, .74, .07), KELP)
                cuboid(vertices, (x+lean+(.17 if step % 2 else -.17), .45+step*.7, z), (.26, .16, .05), KELP)
    return build


def fan(vertices):
    for row, wide in enumerate((1, 3, 5, 5, 3)):
        for column in range(wide):
            if (row*3+column) % 4 != 3:
                cuboid(vertices, ((column-(wide-1)/2)*.28, .2+row*.3, .05*(column % 2)), (.2, .28, .1), CORAL)


def bush(vertices):
    for index in range(9):
        angle, away = index*2.4, .1*index
        tall = .5+.12*((index*5) % 7)
        x, z = away*math.cos(angle)*.7, away*math.sin(angle)*.7
        cuboid(vertices, (x, tall/2, z), (.16, tall, .16), CORAL)
        cuboid(vertices, (x, tall, z), (.26, .16, .26), CORAL)


def shrub(vertices):
    for x, y, z, size in ((0, .35, 0, .8), (.4, .25, .2, .5), (-.35, .28, -.2, .56), (.05, .75, -.05, .5)):
        cuboid(vertices, (x, y, z), (size, size*.8, size), CANOPY)


def sapling(vertices):
    cuboid(vertices, (0, .7, 0), (.14, 1.4, .14), TRUNK)
    for y, size in ((1.4, 1.2), (1.9, .9), (2.3, .5)):
        cuboid(vertices, (0, y, 0), (size, .46, size), CANOPY)


# Animals.
def fish(pose, color, vertices):
    swing = .14*math.sin(math.tau*pose/4)
    cuboid(vertices, (0, 0, .12), (.13, .3, .44), color)
    cuboid(vertices, (0, 0, .4), (.1, .18, .16), color)
    cuboid(vertices, (swing*.5, 0, -.2), (.09, .2, .24), color)
    cuboid(vertices, (swing, 0, -.42), (.04, .34, .2), CLOTHING)
    cuboid(vertices, (0, .2, .1), (.04, .14, .22), CLOTHING)
    for side in (-.07, .07):
        cuboid(vertices, (side, .05, .38), (.03, .05, .05), DARK)


def jelly(vertices):
    dome(vertices, (0, .5, 0), .34, .34, GLOW, 3, 9)
    for index in range(6):
        angle = math.tau*index/6
        cuboid(vertices, (.2*math.cos(angle), .22, .2*math.sin(angle)), (.05, .6, .05), GLOW)


# Vessels.
def raft(stage, vertices):
    """Four modules of logs, then a mast and a seat."""
    for index, (x, z) in enumerate(((-.72, .95), (.72, .95), (-.72, -.95), (.72, -.95))[:stage]):
        for log in range(3):
            cuboid(vertices, (x+(log-1)*.47, .1, z), (.42, .34, 1.84), TRUNK if (log+index) % 2 else DECK)
        for side in (-.6, .6):
            cuboid(vertices, (x, .3, z+side), (1.42, .08, .14), CANVAS)
    if stage == 4:
        cuboid(vertices, (0, .45, -.7), (.8, .3, .5), DECK)


def hull(vertices, length, width, material, trim, deck=.34):
    """Open hull whose bow is narrower."""
    half = length/2
    for step in range(8):
        z = -half+length*(step+.5)/8
        wide = width*(1. if step < 5 else (.86, .6, .28)[step-5])
        rise = .12*max(0, step-5)
        cuboid(vertices, (0, -.12+rise/2, z), (wide, .5, length/8+.02), material)
        cuboid(vertices, (0, deck-.14, z), (wide-.1, .1, length/8+.02), DECK)
        for side in (-1, 1):
            cuboid(vertices, (side*(wide/2-.05), .36+rise, z), (.12, .62, length/8+.02), material)
            cuboid(vertices, (side*(wide/2-.05), .70+rise, z), (.2, .08, length/8+.02), trim)
    cuboid(vertices, (0, .36, -half), (width, .62, .12), material)


def canvas(vertices, x, y, z, wide, tall, belly=.34):
    """Swollen sail, whose lower edge is the widest."""
    for row in range(6):
        for column in range(6):
            a, b = (column-2.5)/3, (row+.5)/6
            size = wide*(1-.42*b)
            cuboid(vertices, (x+a*size/2, y+b*tall, z+belly*(1-a*a)*math.sin(math.pi*b)), (size/6+.02, tall/6+.02, .05), CANVAS)


def boat(stage, vertices):
    """Hull, mast, sail, then rudder."""
    if stage > 0:
        hull(vertices, 5.6, 2.2, DECK, FRAME)
        cuboid(vertices, (0, .5, -1.5), (1.7, .12, .5), DECK)
    if stage > 1:
        cuboid(vertices, (0, 2.7, .5), (.16, 4.8, .16), FRAME)
        cuboid(vertices, (0, 4.6, .56), (2.4, .1, .1), FRAME)
        cuboid(vertices, (0, 1.5, .56), (3.2, .1, .1), FRAME)
    if stage > 2:
        canvas(vertices, 0, 1.55, .62, 3.1, 3.05)
        cuboid(vertices, (0, 5.2, .3), (.05, .3, .6), RED)
    if stage > 3:
        cuboid(vertices, (0, .1, -2.95), (.08, 1., .4), BRONZE)
        cuboid(vertices, (0, .85, -2.6), (.08, .08, .9), FRAME)


def submarine(stage, vertices):
    """Rings of the hull, portholes, engine, ballasts, then sonar and lights. Strengthened at the last stage."""
    rings = min(6, stage*2)
    for ring in range(rings):
        z = -2.5+ring
        radius = (.72, 1.05, 1.2, 1.2, 1.05, .74)[ring]
        for index in range(10):
            angle = math.tau*(index+.5)/10
            cuboid(vertices, (radius*math.sin(angle), radius*math.cos(angle)-.2, z), (.72*radius, .72*radius, 1.02), YELLOW)
        cuboid(vertices, (0, -.2, z+.48), (radius*2.62, radius*2.62, .08), DARK)
    if stage >= 4:
        dome(vertices, (0, 1., .3), .78, .8, GLASS, 4, 10)
        cuboid(vertices, (0, 1.02, .3), (1.7, .14, 1.7), YELLOW)
        for side in (-1.36, 1.36):
            tube(vertices, (side, -.45, .9), .3, .5, BRONZE, 1., 8)
    if stage >= 5:
        cuboid(vertices, (0, -.2, -3.2), (.3, .3, .7), DARK)
        for angle in (0, 1):
            cuboid(vertices, (0, -.2, -3.5), (1.5 if angle else .2, .2 if angle else 1.5, .08), BRONZE)
        for side in (-1, 1):
            cuboid(vertices, (side*1.1, -.2, -2.6), (1., .1, .7), YELLOW)
        cuboid(vertices, (0, .9, -2.6), (.1, 1., .7), YELLOW)
    if stage >= 6:
        for side in (-1.5, 1.5):
            cuboid(vertices, (side, -.95, 0), (.5, .5, 3.2), RUST)
    if stage >= 7:
        for side in (-.6, .6):
            cuboid(vertices, (side, -.55, 2.95), (.34, .34, .3), DARK)
            cuboid(vertices, (side, -.55, 3.12), (.26, .26, .06), LAMP)
        cuboid(vertices, (0, -1.2, 2.2), (.5, .3, .5), GREEN)
    if stage >= 8:
        for side in (-1.32, 1.32):
            for z in (-1.1, 1.1):
                cuboid(vertices, (side, .1, z), (.14, 1., 1.3), HULL)


def shuttle(stage, vertices):
    if stage > 0:
        hull(vertices, 7.2, 2.8, BLUE, CANVAS)
    if stage > 1:
        for z in (-1.8, -.4):
            for x in (-.68, .68):
                cuboid(vertices, (x, .55, z), (1., .12, .5), DECK)
                cuboid(vertices, (x, .8, z-.24), (1., .5, .08), DECK)
    if stage > 2:
        for x in (-1.2, 1.2):
            for z in (-2.6, .9):
                cuboid(vertices, (x, 1.5, z), (.1, 2.1, .1), FRAME)
        cuboid(vertices, (0, 2.6, -.85), (2.9, .12, 4.), CANVAS)
    if stage > 3:
        cuboid(vertices, (0, .8, 1.5), (1., .9, .3), BRONZE)
        cuboid(vertices, (0, 1.4, 1.5), (.7, .08, .08), FRAME)
        cuboid(vertices, (0, .1, -3.75), (.1, 1., .4), BRONZE)
        cuboid(vertices, (0, 3., -.85), (.06, .8, .06), FRAME)
        cuboid(vertices, (.3, 3.2, -.85), (.6, .36, .04), RED)


def skiff(vertices):
    hull(vertices, 4.4, 1.8, RUST, CANVAS)
    cuboid(vertices, (0, 1.9, .3), (.12, 3.2, .12), FRAME)
    canvas(vertices, 0, 1.2, .4, 2.2, 2.2, .26)


# Swimmers.
def swimmer(pose, suited, vertices):
    """Someone lying on the water or under it, facing +z: the arms pull, the legs beat."""
    cloth, skin, legs = (YELLOW, HULL, DARK) if suited else (16, 17, 18)
    beat, pull = math.sin(math.tau*pose/8), math.tau*pose/8
    cuboid(vertices, (0, 0, 0), (.44, .28, .72), cloth)
    cuboid(vertices, (0, .08, .54), (.3, .3, .3), skin if not suited else HULL)
    if suited:
        cuboid(vertices, (0, .06, .70), (.24, .2, .05), GLASS)
        cuboid(vertices, (0, .26, -.02), (.3, .24, .5), BRONZE)
    else:
        cuboid(vertices, (0, .2, .48), (.32, .1, .3), 3)
    for side in (-1, 1):
        kick = beat*side
        cuboid(vertices, (side*.13, .03*kick, -.56), (.17, .17, .44), legs)
        cuboid(vertices, (side*.13, .13*kick, -.95), (.15, .15, .40), legs)
        cuboid(vertices, (side*.13, .22*kick-.02, -1.24), (.24, .05, .34), GREEN if suited else 17)
        # Breast stroke: forward together, out, then back along the body.
        reach, open_ = math.cos(pull), .5-.5*math.cos(pull)
        cuboid(vertices, (side*(.28+.16*open_), 0, .30+.16*reach), (.14, .13, .36), cloth)
        cuboid(vertices, (side*(.24+.42*open_), -.04, .52+.34*reach), (.12, .12, .36), skin)


# Machines and furniture.
def tide_rotor(vertices):
    """Wheel turned by the current, its axle along z."""
    cuboid(vertices, (0, 0, 0), (.5, .5, .9), BRONZE)
    for index in range(6):
        angle = math.tau*index/6
        for step in range(3):
            away = .55+step*.5
            cuboid(vertices, (away*math.cos(angle), away*math.sin(angle), .12*step-.1), (.48, .48, .1), RELIC if index % 2 else BRONZE)


def wind_wheel(vertices):
    tube(vertices, (0, 0, 0), .2, 4.2, HULL, .6, 8)
    cuboid(vertices, (0, 4.2, .1), (.4, .4, .8), YELLOW)
    for index in range(3):
        angle = math.tau*index/3+.5
        for step in range(4):
            away = .4+step*.42
            cuboid(vertices, (away*math.sin(angle), 4.2+away*math.cos(angle), .55), (.36, .36, .06), CLOTHING)


def chest(vertices):
    cuboid(vertices, (0, .32, 0), (1., .62, .66), DECK)
    cuboid(vertices, (0, .72, 0), (1.04, .22, .7), FRAME)
    for x in (-.34, .34):
        cuboid(vertices, (x, .42, 0), (.1, .86, .74), BRONZE)
    cuboid(vertices, (0, .56, .36), (.16, .2, .06), GOLD)


def bell(vertices):
    """Bell which calls the boat."""
    for x in (-.5, .5):
        cuboid(vertices, (x, 1., 0), (.14, 2., .14), FRAME)
    cuboid(vertices, (0, 2., 0), (1.3, .16, .3), FRAME)
    tube(vertices, (0, 1.3, 0), .3, .5, BRONZE, .55, 10)
    cuboid(vertices, (0, 1.24, 0), (.12, .16, .12), DARK)


def spring(vertices):
    """Bell of air resting on the bed."""
    tube(vertices, (0, 0, 0), .9, .3, HULL, .9, 12)
    for index in range(4):
        angle = math.tau*(index+.5)/4
        cuboid(vertices, (.75*math.cos(angle), .9, .75*math.sin(angle)), (.1, 1.4, .1), BRONZE)
    dome(vertices, (0, 1.5, 0), .95, .5, BRONZE, 3, 12)
    cuboid(vertices, (0, .5, 0), (.5, .3, .5), GLOW)


def buoy(vertices):
    tube(vertices, (0, -.35, 0), .6, .7, RED, .85, 10)
    tube(vertices, (0, .35, 0), .16, 1.4, CLOTHING, .7, 6)
    cuboid(vertices, (0, 1.85, 0), (.3, .3, .3), LAMP)


def pontoon(vertices):
    """Floating quay which slides between two masts."""
    cuboid(vertices, (0, .2, 0), (5.2, .3, 3.6), DECK)
    for x in (-2., 0, 2.):
        cuboid(vertices, (x, -.15, 0), (.9, .5, 3.4), YELLOW)
    for x in (-2.4, 2.4):
        for z in (-1.5, 1.5):
            cuboid(vertices, (x, .7, z), (.12, .8, .12), FRAME)
    cuboid(vertices, (0, .5, 1.4), (.3, .4, .3), BRONZE)


def lens(panes):
    def build(vertices):
        cuboid(vertices, (0, .2, 0), (2., .4, 2.), BRONZE)
        cuboid(vertices, (0, 1.5, 0), (.5, 2., .5), LAMP if panes > 2 else DARK)
        for index in range(3):
            angle = math.tau*index/3
            for step in (-1, 0, 1):
                way = angle+step*.55
                cuboid(vertices, (.95*math.sin(way), 1.5, .95*math.cos(way)), (.16, 2.2, .16), BRONZE)
                if index < panes:
                    cuboid(vertices, (.86*math.sin(way), 1.5, .86*math.cos(way)), (.42, 1.9, .42), GLASS)
        cuboid(vertices, (0, 2.7, 0), (2., .2, 2.), BRONZE)
    return build


def skyline(vertices):
    """Plain copies of the buildings, hidden by the shader where the blocks are drawn."""
    for site, blocks in SITES_OF_BLOCKS:
        for x, z, w, d, top in blocks:
            low, high = RIVERBED+1., top+1.
            x0, z0, x1, z1 = site[0]+x, site[1]+z, site[0]+x+w, site[1]+z+d
            for normal, corners in (((1, 0, 0), ((x1, low, z0), (x1, high, z0), (x1, high, z1), (x1, low, z1))),
                                    ((-1, 0, 0), ((x0, low, z1), (x0, high, z1), (x0, high, z0), (x0, low, z0))),
                                    ((0, 0, 1), ((x0, low, z1), (x1, low, z1), (x1, high, z1), (x0, high, z1))),
                                    ((0, 0, -1), ((x1, low, z0), (x0, low, z0), (x0, high, z0), (x1, high, z0))),
                                    ((0, 1, 0), ((x0, high, z1), (x1, high, z1), (x1, high, z0), (x0, high, z0)))):
                quad(vertices, corners, normal, TOWER, (7, 7, 7, 7))


def leaning(vertices):
    """Tower which leans on its neighbours, half out of the water."""
    turn, wide, deep, tall = .20, 9., 9., 40.
    sn, cs = math.sin(turn), math.cos(turn)

    def place(x, y, z):
        return x*cs+y*sn, y*cs-x*sn-2., z

    for normal, corners in (((cs, -sn, 0), ((1, 0, -1), (1, 1, -1), (1, 1, 1), (1, 0, 1))), ((-cs, sn, 0), ((-1, 0, 1), (-1, 1, 1), (-1, 1, -1), (-1, 0, -1))),
                            ((0, 0, 1), ((-1, 0, 1), (1, 0, 1), (1, 1, 1), (-1, 1, 1))), ((0, 0, -1), ((1, 0, -1), (-1, 0, -1), (-1, 1, -1), (1, 1, -1)))):
        for step in range(5):
            quad(vertices, tuple(place(a*wide/2, (b+step)*tall/5, c*deep/2) for a, b, c in corners), normal, TOWER)
    quad(vertices, tuple(place(a*wide/2, tall, c*deep/2) for a, c in ((-1, 1), (1, 1), (1, -1), (-1, -1))), (sn, cs, 0), ROOFTOP)
    for x, z, size in ((-2, 1, 3.), (1.5, -2, 2.4), (2, 2, 1.8)):
        cuboid(vertices, place(x, tall+.3, z), (size, 1., size), WEED)


MODELS = {
    "palm tree": palm_tree, "kelp": weeds(2.6, 4), "tall kelp": weeds(6., 5), "coral fan": fan, "coral bush": bush, "shrub": shrub,
    "sapling": sapling,
    "reef rock": boxes(((0, .35, 0), (1.5, .9, 1.2), ROCK), ((.4, .8, .1), (.8, .6, .8), ROCK), ((-.3, 1., .2), (.3, .4, .3), CORAL),
                       ((-.6, .2, .5), (.6, .5, .6), ROCK), ((.5, 1.2, 0), (.24, .3, .24), CORAL)),
    **{f"fish{kind}{pose}": partial(fish, pose, color) for kind, color in enumerate((YELLOW, BLUE, CORAL)) for pose in range(4)},
    "jelly": jelly, **{f"raft{stage}": partial(raft, stage) for stage in range(1, 5)},
    **{f"boat{stage}": partial(boat, stage) for stage in range(1, 5)}, **{f"sub{stage}": partial(submarine, stage) for stage in range(1, 9)},
    **{f"shuttle{stage}": partial(shuttle, stage) for stage in range(1, 5)}, "skiff": skiff,
    **{f"{name}{pose}": partial(swimmer, pose, suited) for name, suited in (("swimmer", False), ("diver", True)) for pose in range(8)},
    "tide rotor": tide_rotor, "wind wheel": wind_wheel, "chest": chest, "boat bell": bell, "air spring": spring, "buoy": buoy,
    "pontoon": pontoon, **{f"lens{panes}": lens(panes) for panes in range(4)}, "skyline": skyline, "leaning": leaning,
    "air": boxes(((0, 0, 0), (.16, .16, .16), BUBBLE), ((.1, .16, .06), (.1, .1, .1), BUBBLE)),
    "workbench": boxes(((0, .8, 0), (1.5, .14, .9), DECK), ((-.6, .38, 0), (.14, .76, .7), FRAME), ((.6, .38, 0), (.14, .76, .7), FRAME),
                       ((.3, .95, .1), (.5, .16, .2), BRONZE)),
    "collector": boxes(((0, .5, 0), (.7, 1., .7), FRAME), ((0, 1.1, 0), (1.5, .1, 1.5), CANVAS), ((-.7, 1.3, 0), (.1, .4, 1.5), CANVAS),
                       ((.7, 1.3, 0), (.1, .4, 1.5), CANVAS), ((0, 1.16, 0), (.6, .06, .6), PIPE)),
    "hearth": boxes(*(((.5*math.cos(math.tau*step/8), .1, .5*math.sin(math.tau*step/8)), (.26, .22, .26), ROCK) for step in range(8)),
                    ((0, .2, 0), (.6, .16, .16), TRUNK), ((0, .2, 0), (.16, .16, .6), TRUNK), ((0, .45, 0), (.26, .5, .26), GOLD),
                    ((.08, .3, .1), (.3, .3, .3), RED)),
    "anchor": boxes(((0, .7, 0), (.12, 1.2, .12), DARK), ((0, 1.2, 0), (.6, .1, .1), DARK), ((0, .14, 0), (.9, .16, .14), DARK),
                    ((-.44, .3, 0), (.14, .3, .2), DARK), ((.44, .3, 0), (.14, .3, .2), DARK)),
    "survey": boxes(((0, .6, 0), (.1, 1.2, .1), FRAME), ((0, 1.3, 0), (.5, .34, .34), YELLOW), ((0, 1.3, .2), (.2, .2, .1), GLASS)),
    "pump": boxes(((0, .5, 0), (1.1, 1., 1.1), YELLOW), ((0, 1.2, 0), (.5, .5, .5), DARK), ((.7, .4, 0), (.5, .3, .3), PIPE),
                  ((0, 2.4, 0), (.3, 2.2, .3), PIPE)),
    "cabinet": boxes(((0, 1., 0), (1.1, 2., .7), HULL), ((0, 1., .36), (.06, 1.8, .04), DARK), ((.2, 1., .38), (.08, .3, .06), BRONZE)),
    "rotted cabinet": boxes(((0, .8, 0), (1.1, 1.6, .7), DECK), ((.2, 1.7, .1), (.6, .3, .5), WEED), ((0, .8, .36), (.06, 1.4, .04), DARK)),
    "vent station": boxes(((0, .4, 0), (1.6, .8, 1.6), HULL), ((0, 1.3, 0), (.7, 1., .7), BRONZE), ((0, 1.9, 0), (1.2, .2, 1.2), RED),
                          ((.9, .5, 0), (.3, .4, .9), GREEN)),
    "terminal": boxes(((0, .5, 0), (1.4, 1., .7), HULL), ((0, 1.5, -.1), (1.3, .9, .16), DARK), ((0, 1.5, 0), (1.1, .7, .04), GREEN)),
    "still": boxes(((0, .8, 0), (1.2, 1.6, 1.2), HULL), ((0, 1.8, 0), (.8, .5, .8), GLASS), ((.9, .9, 0), (.6, .2, .2), BRONZE)),
    "trough": boxes(((0, .3, 0), (1.3, .6, 1.3), BLUE), ((0, .62, 0), (1.1, .06, 1.1), PIPE)),
    "beach beacon": boxes(((0, .15, 0), (1., .3, 1.), YELLOW), ((0, 1., 0), (.16, 1.6, .16), FRAME), ((0, 1.9, 0), (.4, .4, .4), LAMP)),
    "crate": boxes(((0, .45, 0), (.9, .9, .9), DECK), ((0, .45, 0), (.94, .16, .94), BRONZE)),
    "metal crate": boxes(((0, .45, 0), (.9, .9, .9), RUST), ((0, .45, 0), (.94, .16, .94), HULL)),
    "food crate": boxes(((0, .35, 0), (.9, .7, .9), DECK), ((0, .8, 0), (.7, .2, .7), CANOPY), ((.2, .92, .1), (.2, .2, .2), RED)),
    "valve": boxes(((0, .4, 0), (.4, .8, .4), PIPE), ((0, .95, 0), (.9, .12, .12), RED), ((0, .95, 0), (.12, .12, .9), RED)),
    "patch": boxes(((0, .5, 0), (1.04, 1.04, 1.04), YELLOW)),
    "clamp": boxes(((0, .5, 0), (.5, 1., .5), BRONZE), ((0, 1.05, 0), (.8, .14, .8), YELLOW)),
    "tidal clock": boxes(((0, .7, 0), (.5, 1.4, .5), HULL), ((0, 1.5, 0), (.7, .2, .7), BRONZE)),
    "tablet map": boxes(((0, .85, 0), (5., .14, 2.6), DECK), ((-2.2, .4, 0), (.2, .8, 2.2), FRAME), ((2.2, .4, 0), (.2, .8, 2.2), FRAME)),
    "solar raft": boxes(((0, .1, 0), (2., .2, 2.), DECK), ((0, .5, 0), (1.6, .08, 1.6), SOLAR)),
    "slate": boxes(((0, .06, 0), (.9, .12, .7), PAD), ((0, .14, 0), (.7, .04, .5), SILICA)),
}
