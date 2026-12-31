"""Models of the repaired excavator, in the pieces which turn on each other, and of the motor pump before and after its repair."""
import math

from .models_machines import ACROSS, bucket, cab, wheel
from .shapes import Shape

SWING = 1.0                 # height of the axis of the upper part, which is in its middle
FOOT = .35, .95, 1.2        # hinge of the boom, from this axis
ELBOW = 3.7, 3.1            # height and z of the hinge of the stick, from that of the boom
WRIST = -2.9                # height of the hinge of the bucket, from that of the stick
SEAT = -.85, .42, .62       # feet of who drives, from the axis


def digger_tracks():
    """Both tracks and what joins them, on the ground."""
    shape = Shape()
    for side in (-1, 1):
        x = side * 1.25
        shape.loft((x, .55, 0), ((-.30, .42, 2.05), (-.27, .47, 2.1), (.27, .47, 2.1), (.30, .42, 2.05)), "soot", ACROSS, 40, 1.2, square=.62)
        for n in range(30):         # shoes, top and bottom
            z = -1.85 + 3.7 * (n % 15) / 14
            shape.box((x, 1.06 if n < 15 else .03, z), (.70, .06, .19), "steel", tone=.62)
        for n in range(9):          # and around both ends
            for end in (-1, 1):
                a = math.pi * (n + .5) / 9
                shape.box((x, .55 + .50 * math.cos(a), end * (1.86 + .30 * math.sin(a))), (.70, .06, .19), "steel", (0, end * a, 0), .62)
        for n in range(6):
            z = -1.6 + .64 * n
            shape.bar((x + side * .28, .42, z), (x + side * .36, .42, z), .21, "steel", 18, .8)
    shape.box((0, .72, 0), (1.9, .42, 1.7), "soot", tone=1.4)
    return shape.turned((0, .90, 0), ((.9, 0), (.92, .06), (.80, .10)), "steel", sides=28, tone=.9)


def digger_house():
    """What swings: engine, cab and counterweight, from the axis."""
    shape = Shape()
    shape.box((0, .12, -.35), (2.6, .20, 3.7), "soot", tone=1.4)
    shape.box((.40, .85, -1.0), (1.75, 1.25, 2.1), "yellow_paint", tone=1.12, narrow=.95)
    shape.loft((0, .20, -2.05), ((0, 1.25, .42), (.12, 1.32, .48), (.95, 1.32, .48), (1.08, 1.22, .40)), "soot", sides=36, tone=1.6, square=.45)
    for n in range(6):              # grille of the engine
        shape.box((1.27, .45 + .13 * n, -1.0), (.03, .05, 1.4), "soot")
    shape.bar((.85, 1.4, -1.5), (.85, 2.05, -1.5), .065, "steel", 14)
    shape.bar((.85, 2.03, -1.5), (.85, 2.16, -1.58), .065, "steel", 14)
    cab(shape, lambda p: (p[0] - .82, p[1] + 1.15, p[2] + .65), (0, 0, 0), (.98, 1.85, 1.5), "yellow_paint", (1, 2))
    for x in (-1.1, -.55):
        shape.turned((x, 2.18, 1.42), ((.02, .03), (.09, .03), (.09, -.03)), "tin", (0, math.pi / 2, 0), 14, tone=1.3)
    for side in (-1, 1):            # ears of the boom
        shape.box((FOOT[0] + side * .27, .62, FOOT[2] - .1), (.07, .85, .6), "yellow_paint", tone=.95)
    return shape.bar((FOOT[0] - .33, *FOOT[1:]), (FOOT[0] + .33, *FOOT[1:]), .07, "steel", 12)


def digger_boom():
    """From its hinge."""
    shape, knee, end = Shape(), (0, 2.7, .85), (0, *ELBOW)
    shape.beam((0, 0, 0), knee, .40, "yellow_paint", 1.1)
    shape.beam((0, 2.62, .78), end, .36, "yellow_paint", 1.1)
    for x in (-.27, .27):
        shape.bar((x, -.25, .55), (x, 1.0, .75), .085, "yellow_paint", 12)
        shape.bar((x, 1.0, .75), (x, 2.1, .95), .045, "steel", 10, 1.3)
    shape.bar((0, 3.05, 1.2), (0, 3.7, 1.9), .08, "yellow_paint", 12)
    shape.bar((0, 3.7, 1.9), (0, 4.25, 2.7), .042, "steel", 10, 1.3)
    return shape.bar((-.24, *ELBOW), (.24, *ELBOW), .075, "steel", 12)


def digger_stick():
    """The arm which holds the bucket, from its hinge, hanging down."""
    shape = Shape()
    shape.beam((0, .62, -.34), (0, WRIST, 0), .29, "yellow_paint", 1.1)
    shape.bar((0, .35, .28), (0, -1.0, .30), .07, "yellow_paint", 12)
    shape.bar((0, -1.0, .30), (0, -2.35, .22), .038, "steel", 10, 1.3)
    return shape.bar((-.30, WRIST, 0), (.30, WRIST, 0), .06, "steel", 12)


def digger_bucket():
    """From its hinge, open towards +z."""
    shape = Shape()
    bucket(shape, (0, -.40, .12), (1.15, .50), .1, "steel", 5)
    for x in (-.16, .16):
        shape.box((x, -.02, 0), (.06, .34, .30), "steel", tone=.8)
    return shape


def digger_load():
    """The earth in the bucket."""
    shape = Shape()
    for n in range(14):
        x, z = .9 * (n * .618 % 1 - .5), .08 + .55 * (n * .7549 % 1)
        size = .12 + .08 * (n * 5 % 7) / 7
        shape.loft((x, -.50, z), ((0, size, size), (.7 * size, 1.1 * size, size), (1.4 * size, .4 * size, .4 * size)), "soil" if n % 4 else "gravel", (n, .3, .2), 8, 1. + .06 * (n % 4), .8, .2, seed=n)
    return shape


def motor(shape, paint, worn):
    """A motor and its pump on a frame with two wheels, the pipes towards +z."""
    for x in (-.30, .30):
        shape.bar((x, .22, -.60), (x, .22, .62), .028, "rust" if worn else "steel", 10)
        shape.bar((x, .22, -.60), (x, .50, -1.0), .026, "rust" if worn else "steel", 10)
    shape.box((0, .25, -.05), (.62, .03, 1.05), "rust" if worn else "steel", tone=.8)
    for side in (-1, 1):
        wheel(shape, (side * .42, .20, -.32), .20, .10, worn and side > 0)
    shape.box((0, .50, -.25), (.40, .44, .52), paint, tone=1. if worn else 1.1, narrow=.9)
    for n in range(5):              # fins of the cylinder
        shape.box((0, .40 + .06 * n, -.25), (.44, .02, .56), "rust" if worn else "steel", tone=.8)
    shape.loft((0, .76, -.27), ((0, .17, .24), (.03, .20, .27), (.17, .20, .27), (.21, .15, .22)), "rust" if worn else "can", sides=24, tone=1.05)
    shape.bar((0, .96, -.27), (0, 1.0, -.27), .045, "steel", 12, .8)
    shape.bar((.22, .55, -.42), (.34, .62, -.42), .035, "rust", 10)
    shape.bar((.34, .62, -.42), (.34, .86, -.42), .035, "rust", 10)
    shape.turned((0, .50, .24), ((.02, -.12), (.23, -.10), (.25, 0), (.23, .10), (.02, .12)), paint, (0, math.pi / 2, 0), 26)
    shape.bar((0, .50, .34), (0, .50, .58), .065, "rust" if worn else "steel", 14)
    shape.bar((0, .72, .24), (0, .92, .24), .06, "rust" if worn else "steel", 14)
    return shape


def old_pump():
    """The motor pump left by the lake, a hose burst at its feet."""
    shape = motor(Shape(), "rust", True)
    around = [(.10 + .34 * math.cos(.5 * n) + .03 * n, .04, .95 + .30 * math.sin(.5 * n)) for n in range(12)]
    for a, b in zip(around, around[1:]):
        shape.bar(a, b, .045, "sole", 10, 1.3)
    return shape


def motor_pump():
    """The same once it runs again."""
    return motor(Shape(), "green_paint", False)
