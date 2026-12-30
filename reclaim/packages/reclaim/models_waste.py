"""Models of the waste on the ground."""
import math

from .shapes import Shape, turned, wavy


def sack():
    """Tied refuse bag, with some of its content beside."""
    shape = Shape()
    shape.loft((0, .0, 0), ((0, .13, .12), (.03, .25, .23), (.11, .31, .28, .01), (.21, .30, .27, .02), (.31, .22, .20, .01),
                            (.38, .11, .10), (.42, .05, .045)), "bag", sides=26, rough=.045, pleats=.07, seed=4)
    shape.turned((0, .41, 0), ((.05, 0), (.058, .012), (.05, .025)), "tape", sides=10)
    shape.loft((0, .43, 0), ((0, .045, .04), (.05, .10, .07, .01), (.10, .13, .05, .03), (.12, .11, .03, .04)), "bag", sides=16, pleats=.5, tone=1.1)
    shape.box((.38, .03, .14), (.26, .012, .20), "carton", (.5, .08, 0))
    shape.turned((-.30, .035, .26), ((.03, 0), (.034, .01), (.034, .15), (.012, .19), (.012, .215)), "bottle", (1.1, 1.52, 0), 12)
    return shape.turned((-.14, .035, .38), ((.031, 0), (.033, .005), (.033, .11), (.028, .118)), "can", (.2, 1.55, 0), 12)


def carton(shape, at, size, turn, tone, opened):
    """Cardboard box with its flaps, taped when it is closed."""
    x, y, z = size
    shape.box(at, size, "carton", turn, tone)
    place = turned(at, turn)
    if opened:
        shape.box(place((0, y / 2 + .001, 0)), (x * .94, .004, z * .94), "carton", turn, tone * .62)
        for side in (-1, 1):
            shape.box(place((0, y / 2 + .05, side * (z / 2 + .055))), (x, .006, .15), "carton", (turn[0], side * .75 + turn[1], turn[2]), tone * 1.06)
            shape.box(place((side * (x / 2 + .06), y / 2 + .03, 0)), (.14, .006, z), "carton", (turn[0], turn[1], turn[2] - side * .45), tone * 1.03)
    else:
        shape.box(place((0, y / 2 + .001, 0)), (x * 1.002, .003, .05), "tape", turn)
        shape.box(place((x / 2 + .001, y / 4, 0)), (.003, y / 2, .05), "tape", turn)


def cartons():
    shape = Shape()
    carton(shape, (0, .15, 0), (.50, .30, .38), (.3, .04, .07), 1., True)
    carton(shape, (-.40, .09, .20), (.30, .19, .24), (1.2, .06, 0), .92, False)
    shape.turned((.42, .036, -.16), ((.036, 0), (.04, .012), (.04, .19), (.015, .25), (.015, .285), (.019, .287), (.019, .30)), "bottle", (.6, 1.53, 0), 14)
    shape.turned((.10, .034, .40), ((.031, 0), (.033, .005), (.033, .11), (.028, .118)), "can", (2, 1.55, 0), 14)
    return shape.sheet(lambda u, v: (.22 + .32 * u, .012 + .03 * (u * 2 - 1) ** 2 * v, .26 + .24 * v), 6, 4, "shirt", 1.1)


def pallet():
    shape = Shape()
    for x in (-.42, 0, .42):
        for z in (-.43, 0, .43):
            shape.box((x, .075, z), (.10, .08, .13), "dark_wood", tone=1.1)
        shape.box((x, .025, 0), (.10, .02, 1.), "old_wood", tone=.85)
    for z in (-.43, 0, .43):
        shape.box((0, .124, z), (1., .018, .10), "old_wood", tone=.8)
    for n in range(7):
        if n != 4:          # a board is missing
            shape.box((0, .145, -.45 + .15 * n), (1.2 if n % 3 else 1.17, .022, .115), "old_wood", (.012 * (n % 3 - 1), 0, 0), .86 + .07 * (n * 5 % 4))
    return shape


def planks():
    shape = Shape()
    boards = ((0, .03, 0, .1, 1.7, 0), (.20, .035, .05, .55, 1.4, .02), (-.14, .07, .1, -.35, 1.5, .03), (.05, .11, -.05, .22, 1.15, .04), (-.05, .14, .16, 1.3, .8, .02))
    for n, (x, y, z, yaw, long, lean) in enumerate(boards):
        shape.box((x, y, z), (.15, .028, long), "wood" if n % 2 else "old_wood", (yaw, lean, .03), .85 + .08 * n)
    shape.box((.42, .045, -.4), (.085, .085, .75), "dark_wood", (1.2, 0, .2), 1.2)
    for x, z in ((.62, -.43), (.25, -.37)):
        shape.bar((x, .08, z), (x + .01, .15, z), .004, "rust", 5)
    return shape


def sheets():
    """Bent corrugated iron."""
    shape = Shape()
    shape.sheet(wavy((-.62, .06, -.5), (.08, 0, 1.), (1.25, 0, -.08), (0, 1, 0), 9, .018, lambda u, v: .26 * max(0., u - .55) ** 1.5 + .03 * v), 54, 3, "tin")
    shape.sheet(wavy((-.30, .115, -.15), (-.45, .04, .75), (.85, .05, .45), (0, 1, 0), 7, .018, lambda u, v: .10 * (v - .5) ** 2), 42, 3, "rust", 1.05)
    return shape.bar((-.55, .05, .55), (.30, .06, .77), .022, "steel", 10)


def iron():
    """Wheel rim, pipe with its flange and angle bar."""
    shape = Shape()
    shape.turned((-.2, .03, 0), ((.10, .09), (.13, .06), (.24, .05), (.26, .02), (.30, .0), (.315, .015), (.29, .045), (.265, .06), (.265, .13),
                                 (.29, .145), (.315, .175), (.30, .19), (.26, .17), (.24, .14), (.13, .115), (.10, .10)), "rust", (0, .10, 0), 28)
    for n in range(5):
        a = n * 1.257
        shape.turned((-.2 + .17 * math.sin(a), .155, .17 * math.cos(a)), ((.018, 0), (.018, .02), (.006, .024)), "steel", sides=6)
    shape.bar((-.5, .05, .4), (.7, .07, .15), .042, "steel", 14)
    shape.turned((.68, .07, .154), ((.042, 0), (.085, 0), (.085, .022), (.042, .022)), "steel", (1.77, 1.55, 0), 16, tone=.85)
    place = turned((.33, .07, -.2), (.7, 0, .1))
    shape.box(place((0, 0, 0)), (.07, .008, 1.1), "rust", (.7, 0, .1), 1.15)
    return shape.box(place((-.035, .031, 0)), (.008, .07, 1.1), "rust", (.7, 0, .1), 1.05)
