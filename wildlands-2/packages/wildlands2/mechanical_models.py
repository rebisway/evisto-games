"""Models and signs of the mechanical world, added to the shared ones."""

from functools import partial
import math

from .finale import cuboid
from .mechanical import (BRASS, BRICK, GRATE, HALF, KEEL, MIDDLE, MOSS, PLATE, RUST, SEAM, SHUTTER, STEEL,
                         TEAL, TIMBER, VEIN, WINDOW, elevation, inside)
from .models import GOLD, SYMBOLS, boxes, dome, tube
from .orma import noise
from .render import quad
from .voxels import BELT, BULB, CANOPY, CLOTHING, DARK, FRAME, GLASS, GREEN, GROUND, HULL, PIPE, RED

SYMBOLS.update({
    "a": (".###.", "#...#", "#####", "#...#", "#...#"),
    "b": ("####.", "#...#", "####.", "#...#", "####."),
    "c": (".####", "#....", "#....", "#....", ".####"),
    "d": ("####.", "#...#", "#...#", "#...#", "####."),
    "h": ("#...#", "#...#", "#####", "#...#", "#...#"),
    "l": ("#....", "#....", "#....", "#....", "#####"),
    "s": (".####", "#....", ".###.", "....#", "####."),
    "gear": ("#.#.#", ".###.", "##.##", ".###.", "#.#.#"),
    "both": ("##.##", "##.##", "..#..", "..#..", "..#.."),
    "either": ("##...", "##...", "..#..", "...##", "...##"),
    "not": ("#...#", ".#.#.", "..#..", "..#..", "....."),
    "pass": ("..#..", "..#..", "..#..", "..#..", "..#.."),
    "grab": ("#...#", "#...#", ".#.#.", ".....", "..#.."),
    "drop off": ("..#..", ".....", ".#.#.", "#...#", "#...#"),
    "turn left": ("..#..", ".##..", "#####", ".##.#", "..#.#"),
    "turn right": ("..#..", "..##.", "#####", "#.##.", "#.#.."),
    "leg": (".##..", ".##..", ".##..", ".###.", ".####"),
    "limit": ("#####", "..#..", ".###.", "..#..", "....."),
    "crank": ("##...", "##...", ".#...", ".####", "...##"),
    "rail": ("#...#", "#####", "#...#", "#####", "#...#"),
    "wagon": (".....", "#####", "#####", ".#.#.", "....."),
    "saw": ("#.#.#", "#####", "#####", "#.#.#", "....."),
    "titan": (".###.", "#####", "#####", "#.#.#", "#.#.#"),
    "five": ("#...#", ".....", "..#..", ".....", "#...#"),
})


def bar(vertices, angle, start, end, wide, thick, material):
    """Box in the plane of a wheel, along a spoke. `wide` goes around the axle, which is z."""
    sn, cs = math.sin(angle), math.cos(angle)

    def place(r, t, z):
        return sn*r+cs*t, cs*r-sn*t, z
    w, h = wide/2, thick/2
    for normal, corners in (((0, 0, 1), ((start, -w, h), (start, w, h), (end, w, h), (end, -w, h))),
                            ((0, 0, -1), ((end, -w, -h), (end, w, -h), (start, w, -h), (start, -w, -h))),
                            ((sn, cs, 0), ((end, -w, h), (end, w, h), (end, w, -h), (end, -w, -h))),
                            ((-sn, -cs, 0), ((start, -w, -h), (start, w, -h), (start, w, h), (start, -w, h))),
                            ((cs, -sn, 0), ((start, w, h), (start, w, -h), (end, w, -h), (end, w, h))),
                            ((-cs, sn, 0), ((start, -w, -h), (start, -w, h), (end, -w, h), (end, -w, -h)))):
        quad(vertices, tuple(place(*corner) for corner in corners), normal, material)


def ring(vertices, inner, outer, thick, material, pieces=24):
    """Flat ring around z."""
    h = thick/2
    for index in range(pieces):
        a, b = math.tau*index/pieces, math.tau*(index+1)/pieces
        (sa, ca), (sb, cb) = (math.sin(a), math.cos(a)), (math.sin(b), math.cos(b))
        m = (a+b)/2
        for z in (h, -h):
            corners = ((sa*inner, ca*inner, z), (sb*inner, cb*inner, z), (sb*outer, cb*outer, z), (sa*outer, ca*outer, z))
            quad(vertices, corners if z < 0 else corners[::-1], (0, 0, 1 if z > 0 else -1), material)
        for r, way in ((outer, 1), (inner, -1)):
            corners = ((sa*r, ca*r, -h), (sa*r, ca*r, h), (sb*r, cb*r, h), (sb*r, cb*r, -h))
            quad(vertices, corners if way > 0 else corners[::-1], (math.sin(m)*way, math.cos(m)*way, 0), material)


def wheel(teeth, radius, material, vertices, thick=.34, mark=True):
    """Toothed wheel around z, with a coloured spoke which shows its turn."""
    tooth = math.tau*radius/teeth*.5
    root = radius-.12
    ring(vertices, root*.74, root, thick, material, max(16, teeth))
    for index in range(teeth):
        bar(vertices, math.tau*index/teeth, root-.02, radius+.12, tooth*.92, thick*.9, material)
    spokes = 4 if teeth < 16 else 6
    for index in range(spokes):
        bar(vertices, math.tau*index/spokes, .1, root*.78, .16+.05*radius, thick*.55, RED if mark and not index else TIMBER)
    ring(vertices, 0., .16+.1*radius, thick*1.35, STEEL, 12)


def loco_wheel(vertices):
    ring(vertices, .54, .68, .2, STEEL, 20)
    ring(vertices, .42, .56, .14, RED, 20)
    for index in range(6):
        bar(vertices, math.tau*index/6, .1, .46, .1, .1, RED)
    ring(vertices, 0., .16, .26, BRASS, 10)


def great_wheel(vertices):
    """Wheel of radius one, larger than a house once in the land."""
    ring(vertices, .80, .93, .16, BRASS, 48)
    ring(vertices, .74, .80, .10, RUST, 48)
    for index in range(32):
        bar(vertices, math.tau*index/32, .92, 1.04, .095, .15, BRASS)
    for index in range(8):
        bar(vertices, math.tau*index/8, .12, .77, .085, .08, STEEL)
        bar(vertices, math.tau*(index+.5)/8, .40, .77, .03, .05, RUST)
    ring(vertices, .36, .42, .10, RUST, 32)
    ring(vertices, 0., .17, .26, BRASS, 20)
    ring(vertices, 0., .07, .34, SEAM, 12)


def pine(vertices):
    tube(vertices, (0, 0, 0), .2, 2.2, TIMBER, .8, 6)
    for y, wide in ((1.7, 2.5), (2.5, 2.), (3.3, 1.5), (4.1, .95), (4.8, .45)):
        cuboid(vertices, (0, y, 0), (wide, .5, wide*.72), CANOPY)
        cuboid(vertices, (0, y+.05, 0), (wide*.72, .5, wide), CANOPY)


def shrub(vertices):
    for x, y, z, wide in ((0, .35, 0, .9), (.4, .28, .3, .6), (-.35, .3, -.3, .7), (.1, .75, -.1, .55)):
        cuboid(vertices, (x, y, z), (wide, wide*.7, wide*.9), CANOPY)
    for x, z in ((.3, .1), (-.3, .2), (0, -.4)):
        cuboid(vertices, (x, .82, z), (.14, .14, .14), BULB)


def lying_cog(vertices):
    """Old wheel left on its side."""
    tube(vertices, (0, .1, 0), 1., .35, RUST, 1., 14)
    tube(vertices, (0, .1, 0), .4, .7, STEEL, .8, 10)
    for index in range(10):
        a = math.tau*index/10
        cuboid(vertices, (math.sin(a)*1.05, .27, math.cos(a)*1.05), (.3, .33, .3), RUST)


def valve(vertices):
    tube(vertices, (0, 0, 0), .32, 1.1, PIPE, 1., 10)
    tube(vertices, (0, 1.1, 0), .44, .18, BRASS, 1., 10)
    tube(vertices, (0, 1.28, 0), .08, .5, STEEL, 1., 6)
    for index in range(8):
        a = math.tau*index/8
        cuboid(vertices, (math.sin(a)*.42, 1.75, math.cos(a)*.42), (.2, .1, .2), RED)
    cuboid(vertices, (0, 1.75, 0), (.84, .07, .1), RED)
    cuboid(vertices, (0, 1.75, 0), (.1, .07, .84), RED)


def stack(vertices):
    """Bent pipe which comes out of the ground."""
    tube(vertices, (0, 0, 0), .34, 2.2, PIPE, 1., 10)
    for y in (.1, 1.2, 2.1):
        tube(vertices, (0, y, 0), .44, .16, BRASS, 1., 10)
    tube(vertices, (0, 2.2, 0), .34, .5, STEEL, 1.5, 10)


def rails(vertices):
    """Four metres of rail along z."""
    for index in range(5):
        cuboid(vertices, (0, .07, -1.6+index*.8), (2.9, .14, .3), TIMBER)
    for x in (-1.05, 1.05):
        cuboid(vertices, (x, .24, 0), (.13, .2, 4.06), STEEL)
        cuboid(vertices, (x, .15, 0), (.26, .05, 4.06), RUST)


def tube_z(vertices, center, radius, length, material, slices=14, tip=1.):
    """Closed cylinder along z."""
    x, y, z = center
    for index in range(slices):
        a, b = math.tau*index/slices, math.tau*(index+1)/slices
        sa, ca, sb, cb = math.sin(a), math.cos(a), math.sin(b), math.cos(b)
        m, r, t = (a+b)/2, radius, radius*tip
        low, high = z-length/2, z+length/2
        quad(vertices, ((x+sa*r, y+ca*r, low), (x+sa*t, y+ca*t, high), (x+sb*t, y+cb*t, high), (x+sb*r, y+cb*r, low)),
             (math.sin(m), math.cos(m), 0), material)
        quad(vertices, ((x+sb*t, y+cb*t, high), (x+sa*t, y+ca*t, high), (x, y, high), (x, y, high)), (0, 0, 1), material)
        quad(vertices, ((x+sa*r, y+ca*r, low), (x+sb*r, y+cb*r, low), (x, y, low), (x, y, low)), (0, 0, -1), material)


def locomotive(engine, vertices):
    """Heads towards +z. Its wheels are drawn apart."""
    cuboid(vertices, (0, .95, -.1), (1.9, .3, 6.6), FRAME)
    if engine:
        tube_z(vertices, (0, 2., 1.1), .92, 3.8, TEAL)
        for z in (-.5, .8, 2.1):
            tube_z(vertices, (0, 2., z), .97, .16, BRASS)
        tube_z(vertices, (0, 2., 3.05), .8, .16, DARK)
        tube_z(vertices, (0, 2., 3.16), .3, .12, BRASS)
        tube(vertices, (0, 2.8, 2.4), .27, 1.2, DARK, 1.35, 10)
        dome(vertices, (0, 2.85, .9), .42, .6, BRASS)
        dome(vertices, (0, 2.85, -.1), .3, .42, BRASS)
        cuboid(vertices, (0, 2.95, 3.1), (.44, .44, .3), GOLD)
        for x in (-1.12, 1.12):
            cuboid(vertices, (x, 1.05, 2.3), (.4, .5, .9), BRASS)
    # Cab, open at the back.
    cuboid(vertices, (0, 1.15, -2.1), (2.3, .12, 2.4), TIMBER)
    for x in (-1.1, 1.1):
        cuboid(vertices, (x, 1.7, -2.), (.1, 1.1, 2.), TEAL)
        cuboid(vertices, (x, 2.8, -1.1), (.12, 1.3, .16), BRASS)
        cuboid(vertices, (x, 2.8, -2.95), (.12, 1.3, .16), BRASS)
    cuboid(vertices, (0, 1.6, -1.), (2.2, .8, .12), TEAL)
    cuboid(vertices, (0, 3.5, -2.), (2.7, .14, 2.7), RED)
    cuboid(vertices, (0, .75, 3.35), (2.2, .4, .16), RED)
    for x in (-.8, -.27, .27, .8):
        cuboid(vertices, (x, .4, 3.4), (.14, .5, .3), BRASS)
    for x, y in ((-.5, 1.75), (0, 1.85), (.5, 1.75)):
        cuboid(vertices, (x, y+.35, -1.09), (.3, .3, .06), CLOTHING)


def wagon(load, vertices):
    cuboid(vertices, (0, .95, 0), (1.9, .26, 4.4), FRAME)
    cuboid(vertices, (0, .8, 2.4), (.2, .16, .6), STEEL)
    for x in (-1., 1.):
        cuboid(vertices, (x, 1.55, 0), (.12, 1., 4.4), TIMBER)
    for z in (-2.15, 2.15):
        cuboid(vertices, (0, 1.55, z), (2., 1., .12), TIMBER)
    for z in (-1.1, 0, 1.1):
        for x in (-1.08, 1.08):
            cuboid(vertices, (x, 1.55, z), (.06, 1.04, .14), BRASS)
    cuboid(vertices, (0, 1.12, 0), (1.9, .08, 4.2), TIMBER)
    for index in range(load):
        x, z = (-.45, .45)[index % 2], -1.5+.75*(index//2 % 5)
        cuboid(vertices, (x, 1.5+.6*(index//10), z), (.62, .6, .6), (BRASS, TEAL, HULL)[index % 3])


def coach(vertices):
    """Cabin of the cable car, hung under its wheel."""
    cuboid(vertices, (0, .05, 0), (2.2, .1, 2.6), TIMBER)
    for x in (-1.05, 1.05):
        for z in (-1.25, 1.25):
            cuboid(vertices, (x, 1.3, z), (.1, 2.5, .1), BRASS)
        cuboid(vertices, (x, .55, 0), (.08, .9, 2.5), RED)
    cuboid(vertices, (0, 2.6, 0), (2.5, .14, 2.9), TEAL)
    cuboid(vertices, (0, 3.4, 0), (.12, 1.5, .12), STEEL)
    cuboid(vertices, (0, 4.15, 0), (.2, .2, 1.2), BRASS)


def cage(vertices):
    """Platform of the lifts."""
    cuboid(vertices, (0, .06, 0), (2.8, .12, 2.8), GRATE)
    for x in (-1.32, 1.32):
        for z in (-1.32, 1.32):
            cuboid(vertices, (x, 1.4, z), (.12, 2.8, .12), BRASS)
        cuboid(vertices, (x, 1.05, 0), (.07, .08, 2.6), BRASS)
    cuboid(vertices, (0, 2.8, 0), (2.8, .12, 2.8), TIMBER)
    cuboid(vertices, (0, 2.72, 0), (.4, .1, .4), GOLD)


def water_wheel(blades, vertices):
    """Around z, three metres of radius."""
    ring(vertices, 2.35, 2.6, 1.5, TIMBER, 24)
    for index in range(8):
        bar(vertices, math.tau*index/8, .2, 2.5, .16, .16, TIMBER)
    for index in range(blades):
        bar(vertices, math.tau*index/8, 2.1, 3., .12, 2., HULL)
    ring(vertices, 0., .4, 2.4, BRASS, 12)


def boiler(stage, vertices):
    """Body, fire box, chimney, then dial."""
    tube(vertices, (0, 0, 0), 1.35, .4, BRICK, 1., 14)
    if stage > 0:
        tube(vertices, (0, .4, 0), 1.2, 2.4, PIPE, 1., 14)
        for y in (.6, 1.6, 2.6):
            tube(vertices, (0, y, 0), 1.26, .14, BRASS, 1., 14)
        dome(vertices, (0, 2.8, 0), 1.2, .8, PIPE, 4, 14)
    if stage > 1:
        cuboid(vertices, (0, .8, 1.15), (1.1, .9, .4), DARK)
        cuboid(vertices, (0, .8, 1.37), (.7, .5, .05), SEAM)
    if stage > 2:
        tube(vertices, (.0, 3.4, -.4), .28, 2., DARK, 1.3, 10)
    if stage > 3:
        cuboid(vertices, (0, 2.1, 1.2), (.8, .8, .14), CLOTHING)
        ring_at(vertices, (0, 2.1, 1.28), .34, .44, BRASS)
        cuboid(vertices, (.06, 2.2, 1.3), (.06, .34, .04), RED)


def ring_at(vertices, center, inner, outer, material):
    """Flat ring which faces +z."""
    x, y, z = center
    for index in range(16):
        a, b = math.tau*index/16, math.tau*(index+1)/16
        quad(vertices, ((x+math.sin(b)*inner, y+math.cos(b)*inner, z), (x+math.sin(a)*inner, y+math.cos(a)*inner, z),
                        (x+math.sin(a)*outer, y+math.cos(a)*outer, z), (x+math.sin(b)*outer, y+math.cos(b)*outer, z)),
             (0, 0, 1), material)


def dynamo(stage, vertices):
    cuboid(vertices, (0, .15, 0), (2.2, .3, 1.8), TIMBER)
    if stage > 0:
        for x in (-.8, .8):
            cuboid(vertices, (x, 1., 0), (.4, 1.4, 1.4), RED)
        cuboid(vertices, (0, 1.8, 0), (2., .3, 1.4), STEEL)
    if stage > 1:
        tube_z(vertices, (0, 1., 0), .5, 1.9, BRASS)
        tube_z(vertices, (0, 1., 0), .12, 2.6, STEEL)
    if stage > 2:
        cuboid(vertices, (1.2, .8, .3), (.4, .5, .5), TEAL)
        cuboid(vertices, (1.2, 1.15, .3), (.2, .2, .2), GREEN)


def automaton(stage, vertices):
    """Mechanical helper, which faces +z. Its legs are drawn apart."""
    if stage > 0:
        cuboid(vertices, (0, .95, 0), (.9, .7, .7), TEAL)
        cuboid(vertices, (0, .95, .37), (.5, .36, .05), BRASS)
        for y in (.65, 1.27):
            cuboid(vertices, (0, y, 0), (.98, .1, .78), BRASS)
    if stage > 1:
        cuboid(vertices, (0, 1.05, -.48), (.6, .5, .26), RED)
        for x in (-.18, .18):
            tube(vertices, (x, 1.3, -.48), .07, .4, DARK, 1.2, 6)
        cuboid(vertices, (0, .95, .4), (.2, .2, .05), GOLD)
    if stage > 2:
        dome(vertices, (0, 1.42, 0), .4, .5, BRASS)
        for x in (-.17, .17):
            cuboid(vertices, (x, 1.62, .33), (.17, .17, .14), GOLD)
        cuboid(vertices, (0, 2.05, 0), (.05, .34, .05), STEEL)
        cuboid(vertices, (0, 2.24, 0), (.13, .13, .13), RED)
        for x in (-.58, .58):
            cuboid(vertices, (x, 1.05, .1), (.16, .6, .18), STEEL)
            cuboid(vertices, (x, .78, .3), (.2, .16, .4), BRASS)


def arm(vertices):
    """Arm of the crane, along +z from its mast."""
    for x in (-.35, .35):
        cuboid(vertices, (x, 0, 4.4), (.12, .16, 11.4), RED)
        cuboid(vertices, (x, .7, 3.4), (.1, .12, 9.4), RED)
    for index in range(9):
        cuboid(vertices, (0, .35, -.8+index*1.1), (.8, .7, .1), RED)
    cuboid(vertices, (0, .2, -2.), (1.4, 1.2, 1.4), STEEL)


def crane(stage, vertices):
    cuboid(vertices, (0, .2, 0), (3., .4, 3.), STEEL)
    if stage > 1:
        for x in (-.5, .5):
            for z in (-.5, .5):
                cuboid(vertices, (x, 3.6, z), (.14, 6.6, .14), RED)
        for index in range(6):
            cuboid(vertices, (0, .9+index*1.1, 0), (1.1, .1, 1.1), RED)
        cuboid(vertices, (0, 7., 0), (1.6, .3, 1.6), BRASS)
    if stage == 3 or stage == 4:
        arm_at(vertices, 7.3)
    if stage > 3:
        cuboid(vertices, (0, 7.8, -1.5), (.8, .7, .8), BRASS)


def arm_at(vertices, height):
    start = len(vertices)
    arm(vertices)
    for index in range(start, len(vertices), 8):
        vertices[index+1] += height


def pulley(vertices):
    """Heart of the titan: a drum of brass in its cage, whose core glows."""
    dome(vertices, (0, 0, 0), 2.1, 2.5, VEIN, 5, 16)
    dome(vertices, (0, 0, 0), 2.1, -2.5, VEIN, 5, 16)
    for index in range(8):
        a = math.tau*index/8
        sn, cs = math.sin(a), math.cos(a)
        for level in range(-4, 5):
            up = level*.28
            r = 2.25*math.cos(up*.95)
            cuboid(vertices, (sn*r, 2.65*math.sin(up*1.1), cs*r), (.34, .82, .34), BRASS)
    for y in (-1.5, 1.5):
        for index in range(20):
            a = math.tau*index/20
            cuboid(vertices, (math.sin(a)*2.05, y, math.cos(a)*2.05), (.7, .26, .7), STEEL)


def piston(vertices):
    tube(vertices, (0, 0, 0), .7, 2.4, STEEL, 1., 12)
    for y in (.1, 2.1):
        tube(vertices, (0, y, 0), .82, .26, BRASS, 1., 12)


def rod(vertices):
    tube(vertices, (0, 0, 0), .3, 3.2, HULL, 1., 10)
    tube(vertices, (0, 3.1, 0), .6, .4, BRASS, 1., 10)


# The titan, seen from outside. Lengths in tens of blocks of its back.


def titan_back(vertices):
    """The whole land in miniature, on its hull."""
    step, scale = 16, 10.
    count = 704//step

    def height(i, k):
        x, z = min(703, i*step), min(703, k*step)
        return (elevation(x, z)-GROUND)/scale if inside(x, z) > 0 else -1.2

    def spot(i, k):
        x, z = i*step, k*step
        dx, dz = x-MIDDLE[0], z-MIDDLE[1]
        far = max(1., (abs(dx/HALF)**3.2+abs(dz/HALF)**3.2)**.3125)
        return dx/far/scale, height(i, k)*1.9, dz/far/scale

    for i in range(count):
        for k in range(count):
            corners = spot(i, k+1), spot(i+1, k+1), spot(i+1, k), spot(i, k)
            x, z = i*step+8, k*step+8
            if inside(x, z) < -20:
                continue
            top = elevation(x, z)
            material = PLATE if top > GROUND+20 else MOSS if noise(x/52., z/52.) < .58 else RUST
            slope = (corners[3][1]+corners[0][1]-corners[1][1]-corners[2][1])/3.2, (corners[3][1]+corners[2][1]-corners[0][1]-corners[1][1])/3.2
            long = math.sqrt(1+slope[0]**2+slope[1]**2)
            quad(vertices, corners, (slope[0]/long, 1/long, slope[1]/long), material)


def oval(vertices, levels, material, slices=28, power=.72):
    """Body made of rounded squares: (height, half width, half length) of each level, from the top."""
    def spot(level, index):
        y, a, b = level
        angle = math.tau*index/slices
        sn, cs = math.sin(angle), math.cos(angle)
        return math.copysign(abs(sn)**power, sn)*a, y, math.copysign(abs(cs)**power, cs)*b
    for step, (high, low) in enumerate(zip(levels, levels[1:])):
        for index in range(slices):
            corners = spot(low, index), spot(low, index+1), spot(high, index+1), spot(high, index)
            m = math.tau*(index+.5)/slices
            slope = (high[1]-low[1])/max(.1, high[0]-low[0])
            normal = math.sin(m), -slope, math.cos(m)
            long = math.hypot(*normal)
            paint = material[step % len(material)] if isinstance(material, tuple) else material
            quad(vertices, corners, tuple(value/long for value in normal), paint)


def titan_hull(vertices):
    oval(vertices, ((-.4, 30, 30), (-1.6, 31.6, 31.6), (-2.8, 31.2, 31.2), (-6., 28, 29), (-9., 22, 24), (-11.5, 12, 15), (-12.2, 0, 0)),
         (BRASS, KEEL, STEEL, KEEL, RUST, KEEL))
    for index in range(28):
        a = math.tau*index/28
        x, z = math.sin(a), math.cos(a)
        x, z = math.copysign(abs(x)**.72, x)*31., math.copysign(abs(z)**.72, z)*31.
        cuboid(vertices, (x, -2.2, z), (1.1, 1., 1.1), WINDOW)
    # Towers and domes of the works.
    for x, z, h in ((-22, -20, 3.4), (-3, -18, 4.2), (11, -18.5, 5), (20, -7, 3.6), (17, 4.5, 4.4), (7, 16, 3.4), (-10, 19, 3.2), (-20, 7, 3.6)):
        cuboid(vertices, (x, h/2, z), (1.5, h, 1.5), BRICK)
        cuboid(vertices, (x+1.6, h*.35, z+.6), (2., h*.7, 1.6), HULL)
        cuboid(vertices, (x, h, z), (1.8, .3, 1.8), BRASS)
        cuboid(vertices, (x+1.6, h*.4, z+1.42), (1.1, .5, .05), WINDOW)
    dome(vertices, (0, .6, 0), 4.4, 4., GLASS, 6, 20)
    tube(vertices, (0, 0, 0), 4.7, .8, BRASS, 1., 20)


def titan_head(open_, vertices):
    """Head at the end of its neck, which looks at -z. Its origin is the root of the neck."""
    for index in range(5):
        cuboid(vertices, (0, .5+index*.55, -1.4-index*1.9), (6.4-index*.35, 5.2-index*.3, 1.5), STEEL if index % 2 else KEEL)
    cuboid(vertices, (0, 4., -13.6), (8.2, 6., 7.6), KEEL)
    cuboid(vertices, (0, 7.2, -13.2), (7.4, .8, 6.8), BRASS)
    cuboid(vertices, (0, 3.2, -18.), (6.4, 3.6, 3.), STEEL)
    cuboid(vertices, (0, .9, -16.), (6.8, 1., 6.4), RUST)
    cuboid(vertices, (0, 2.8, -19.6), (4.6, .5, .4), DARK)
    for x in (-1, 1):
        cuboid(vertices, (x*2.5, 5.2, -17.5), (2.2, 1.9, .5), BRASS)
        cuboid(vertices, (x*2.5, 5.2, -17.8), (1.7, .3+1.1*open_, .3), SEAM if open_ > .3 else DARK)
        cuboid(vertices, (x*4.6, 5.4, -12.8), (1.2, 3.4, 3.4), BRASS)
        for step in range(3):
            cuboid(vertices, (x*(4.4+step*.9), 8.4+step*1.3, -11.4+step*.8), (.8, 1.8, .9), RUST)


def limb(long, wide, material, vertices):
    """Part of a leg, hung from its joint."""
    tube(vertices, (0, -long, 0), wide*.72, long, material, 1.38, 12)
    for share in (.12, .5, .88):
        tube(vertices, (0, -long*share-.3, 0), wide*(1.06-.3*share), .6, BRASS, 1., 12)
    dome(vertices, (0, -.2, 0), wide*1.15, wide*.8, STEEL, 3, 12)


def foot(vertices):
    tube(vertices, (0, -1.6, 0), 3.4, 1.7, KEEL, .66, 14)
    for index in range(5):
        a = -.9+index*.45
        cuboid(vertices, (math.sin(a)*3.4, -1.2, -math.cos(a)*3.4), (1.3, .9, 1.6), BRASS)


def door_leaf(vertices):
    """Metal door of the workshop, five blocks by four."""
    for index in range(8):
        cuboid(vertices, (0, .25+index*.5, 0), (5., .46, .3), SHUTTER)
    for x in (-2.2, 2.2):
        cuboid(vertices, (x, 2., .18), (.2, 4., .1), BRASS)


def shaft_part(form, vertices):
    """Piece of a shaft whose end has the form of its sign."""
    tube_z(vertices, (0, 0, 0), .16, 1.4, STEEL)
    for z in (-.7, .7):
        if form == "square":
            cuboid(vertices, (0, 0, z), (.5, .5, .24), BRASS)
        elif form == "cross":
            cuboid(vertices, (0, 0, z), (.66, .2, .24), BRASS)
            cuboid(vertices, (0, 0, z), (.2, .66, .24), BRASS)
        else:
            tube_z(vertices, (0, 0, z), .33, .24, BRASS)


MODELS = {
    "great wheel": great_wheel, "pine": pine, "shrub": shrub, "cog": lying_cog, "valve": valve, "stack": stack, "rails": rails,
    "loco0": partial(locomotive, 0), "loco1": partial(locomotive, 1),
    "loco wheel": loco_wheel,
    **{f"wagon{load}": partial(wagon, load) for load in range(11)},
    "coach": coach, "cage": cage, "heart core": pulley, "piston": piston, "rod": rod, "door leaf": door_leaf,
    **{f"wheel{teeth}": partial(wheel, teeth, teeth/8, material) for teeth, material in
       ((8, PIPE), (12, BRASS), (16, STEEL), (24, RUST))},
    **{f"mill{blades}": partial(water_wheel, blades) for blades in range(9)},
    **{f"boiler{stage}": partial(boiler, stage) for stage in range(5)},
    **{f"dynamo{stage}": partial(dynamo, stage) for stage in range(4)},
    **{f"automaton{stage}": partial(automaton, stage) for stage in range(1, 4)},
    **{f"crane{stage}": partial(crane, stage) for stage in range(1, 5)},
    "crane arm": arm, "crane mast": partial(crane, 2),
    "titan back": titan_back, "titan hull": titan_hull, "titan foot": foot,
    **{f"titan head{step}": partial(titan_head, step/4) for step in range(5)},
    "titan thigh": partial(limb, 13., 3.1, KEEL), "titan shin": partial(limb, 13., 2.4, STEEL),
    **{f"shaft {form}": partial(shaft_part, form) for form in ("square", "cross", "circle")},
    "automaton leg": boxes(((0, -.2, 0), (.2, .4, .24), STEEL), ((0, -.46, .08), (.26, .12, .46), BRASS)),
    "workbench1": boxes(((-.8, .42, 0), (.16, .84, .8), STEEL), ((.8, .42, 0), (.16, .84, .8), STEEL), ((0, .3, 0), (1.5, .1, .7), TIMBER)),
    "workbench2": boxes(((0, .9, 0), (1.9, .16, 1.), TIMBER), ((-.8, .42, 0), (.16, .84, .8), STEEL), ((.8, .42, 0), (.16, .84, .8), STEEL),
                        ((0, .3, 0), (1.5, .1, .7), TIMBER)),
    "workbench3": boxes(((0, .9, 0), (1.9, .16, 1.), TIMBER), ((-.8, .42, 0), (.16, .84, .8), STEEL), ((.8, .42, 0), (.16, .84, .8), STEEL),
                        ((0, .3, 0), (1.5, .1, .7), TIMBER), ((0, 1.12, 0), (.5, .28, .4), STEEL), ((0, 1.36, .14), (.5, .24, .12), RED),
                        ((0, 1.36, -.14), (.5, .24, .12), RED), ((.5, 1.36, 0), (.5, .07, .07), BRASS)),
    "pump": boxes(((0, .15, 0), (1.3, .3, 1.1), TIMBER), ((0, .9, 0), (.6, 1.3, .6), PIPE), ((0, 1.6, 0), (.74, .14, .74), BRASS),
                  ((0, 2., 0), (.12, .8, .12), STEEL), ((.4, 2.4, 0), (1.1, .12, .14), BRASS)),
    "saw frame": boxes(((0, .8, 0), (1.8, .2, 3.), TIMBER), ((-.7, .4, 1.2), (.2, .8, .2), TIMBER), ((.7, .4, 1.2), (.2, .8, .2), TIMBER),
                       ((-.7, .4, -1.2), (.2, .8, .2), TIMBER), ((.7, .4, -1.2), (.2, .8, .2), TIMBER)),
    "log": boxes(((0, .25, 0), (.5, .5, 1.8), TIMBER), ((0, .25, .92), (.36, .36, .05), HULL)),
    "plank pile": boxes(*(((0, .1+index*.16, 0), (1.1, .12, 2.2), HULL) for index in range(5))),
    "coil": boxes(((0, .5, 0), (.6, .8, .6), PIPE), ((0, .06, 0), (.8, .12, .8), DARK), ((0, .94, 0), (.8, .12, .8), DARK)),
    "engine block": boxes(((0, .3, 0), (1.6, .6, 1.2), STEEL), ((-.4, .95, 0), (.5, .8, .6), PIPE), ((.45, .9, 0), (.3, .7, .3), BRASS)),
    "signal": boxes(((0, 1.4, 0), (.14, 2.8, .14), STEEL), ((0, 2.7, .1), (.5, .9, .2), DARK), ((0, 2.95, .22), (.26, .26, .06), GREEN),
                    ((0, 2.45, .22), (.26, .26, .06), RED)),
    "guide": boxes(((0, 1.5, 0), (.2, 3., .2), BRASS), ((0, .06, 0), (.6, .12, .6), STEEL)),
    "charger": boxes(((0, .6, 0), (.8, 1.2, .8), TEAL), ((0, 1.3, 0), (.5, .2, .5), BRASS), ((0, .7, .42), (.3, .5, .05), GOLD)),
    "ingots": boxes(((-.25, .3, 0), (.4, .24, .8), BRASS), ((.25, .3, 0), (.4, .24, .8), BRASS), ((0, .54, 0), (.4, .24, .8), BRASS)),
    "crate": boxes(((0, .35, 0), (.66, .66, .66), TIMBER), ((0, .35, .34), (.5, .14, .04), BRASS), ((0, .35, -.34), (.5, .14, .04), BRASS)),
    "metal piece": boxes(((0, .24, 0), (.5, .4, .5), STEEL), ((0, .46, 0), (.3, .1, .3), BRASS)),
    "wood piece": boxes(((0, .24, 0), (.44, .4, .6), HULL)),
    "conveyor": boxes(((0, .32, 0), (.96, .1, 2.94), BELT), ((.54, .36, 0), (.1, .22, 2.94), BRASS), ((-.54, .36, 0), (.1, .22, 2.94), BRASS),
                      ((.4, .14, 1.2), (.12, .28, .12), STEEL), ((-.4, .14, 1.2), (.12, .28, .12), STEEL),
                      ((.4, .14, -1.2), (.12, .28, .12), STEEL), ((-.4, .14, -1.2), (.12, .28, .12), STEEL)),
    "giant part": boxes(((0, .6, 0), (1.9, 1.2, 1.3), KEEL), ((0, 1.3, 0), (1.3, .3, .9), BRASS), ((0, .6, .68), (1., .5, .06), RUST)),
    "drill": boxes(((0, 1.6, 0), (1.4, .3, 1.4), BRASS), ((0, .8, 0), (.3, 1.6, .3), STEEL), ((-.6, .8, -.6), (.14, 1.6, .14), TEAL),
                   ((.6, .8, -.6), (.14, 1.6, .14), TEAL), ((-.6, .8, .6), (.14, 1.6, .14), TEAL), ((.6, .8, .6), (.14, 1.6, .14), TEAL),
                   ((0, 2., 0), (.7, .5, .7), RED)),
    "generator0": boxes(((0, .2, 0), (2.4, .4, 2.4), STEEL), ((0, 1.4, 0), (1.6, 2., 1.6), KEEL), ((0, 1.5, .84), (.8, .8, .1), DARK)),
    "generator1": boxes(((0, .2, 0), (2.4, .4, 2.4), STEEL), ((0, 1.4, 0), (1.6, 2., 1.6), TEAL), ((0, 1.5, .84), (.8, .8, .1), SEAM),
                        ((0, 2.55, 0), (1.9, .3, 1.9), BRASS)),
    "chart table": boxes(((0, .8, 0), (2.4, .14, 1.6), TIMBER), ((0, .4, 0), (.4, .8, .4), BRASS), ((0, .9, 0), (2., .04, 1.2), MOSS)),
    "helm": boxes(((0, .6, 0), (.3, 1.2, .3), BRASS), ((0, 1.4, 0), (1.3, .12, .12), TIMBER), ((0, 1.4, 0), (.12, 1.3, .12), TIMBER),
                  ((0, 1.4, .1), (.3, .3, .1), BRASS)),
    "controller": boxes(((0, .7, 0), (1., 1.4, .8), TEAL), ((0, 1.1, .42), (.7, .4, .04), CLOTHING), ((-.2, .6, .42), (.14, .3, .05), RED),
                        ((.2, .6, .42), (.14, .3, .05), GOLD)),
    "scope": boxes(((0, .6, 0), (.2, 1.2, .2), STEEL), ((0, 1.4, .1), (.36, .36, 1.4), BRASS), ((0, 1.4, .82), (.28, .28, .06), GLASS)),
    "lever": boxes(((0, .3, 0), (.9, .6, .9), STEEL), ((0, 1.2, 0), (.14, 1.6, .14), BRASS), ((0, 2.05, 0), (.34, .34, .34), RED)),
    "locker": boxes(((0, .9, 0), (1., 1.8, .7), TEAL), ((0, .9, .37), (.04, 1.6, .04), DARK), ((.16, .9, .38), (.08, .3, .06), BRASS)),
    "furnace": boxes(((0, .8, 0), (1.8, 1.6, 1.4), BRICK), ((0, .6, .72), (.9, .7, .06), SEAM), ((0, 1.9, 0), (.6, .9, .6), DARK)),
    "claw arm": boxes(((0, .2, 0), (1.2, .4, 1.2), STEEL), ((0, 1.1, 0), (.36, 1.6, .36), RED), ((0, 1.9, .7), (.3, .3, 1.9), RED),
                      ((0, 1.5, 1.6), (.2, .7, .2), BRASS), ((-.2, 1.1, 1.6), (.1, .4, .2), STEEL), ((.2, 1.1, 1.6), (.1, .4, .2), STEEL)),
    "lamp stand": boxes(((0, .1, 0), (.6, .2, .6), STEEL), ((0, 1.1, 0), (.14, 2., .14), BRASS), ((0, 2.2, 0), (.5, .5, .5), GOLD),
                        ((0, 2.5, 0), (.7, .1, .7), BRASS)),
    "rope": boxes(((0, 0, 0), (.006, .006, 1.01), DARK)),
    "scrap": boxes(((0, .2, 0), (.9, .3, .6), RUST), ((.2, .42, .1), (.4, .3, .4), STEEL)),
    "bobbin": boxes(((0, .5, 0), (.9, .9, .3), BRASS), ((0, .5, 0), (.5, .5, .5), STEEL)),
}
