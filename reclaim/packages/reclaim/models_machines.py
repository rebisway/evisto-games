"""Models of the vehicles left in the quarry, looking towards +z."""
import math

from .shapes import Shape, turned

ACROSS = (0, 0, math.pi / 2)        # axis of a wheel


def wheel(shape, at, radius, wide, flat=False):
    if flat:
        at = at[0], at[1] - .12 * radius, at[2]
    half, r = wide / 2, radius
    shape.turned(at, ((r * .56, -half * .8), (r * .8, -half), (r * .95, -half * .85), (r, -half * .5), (r, half * .5), (r * .95, half * .85),
                      (r * .8, half), (r * .56, half * .8)), "sole", ACROSS, 26, tone=1.15)
    for side in (-1, 1):
        shape.turned((at[0] + side * half * .55, *at[1:]), ((r * .1, -.05), (r * .57, -.05), (r * .57, .05), (r * .1, .05)), "rust", ACROSS, 22)
        shape.bar((at[0] + side * half * .5, *at[1:]), (at[0] + side * half * .95, *at[1:]), r * .2, "steel", 12, .8)
    for n in range(20):             # tread
        a = n * math.tau / 20
        shape.box((at[0], at[1] + r * .99 * math.cos(a), at[2] + r * .99 * math.sin(a)), (wide * .9, r * .07, r * .12), "sole", (0, a, 0), .9)


def cab(shape, place, turn, size, paint, glass=()):
    """Posts, roof and floor of a cab; the panes which are left are numbered 0 front, 1 back, 2 left, 3 right."""
    x, y, z = (v / 2 for v in size)
    for dx in (-x, x):
        for dz in (-z, z):
            shape.beam(place((dx, -y, dz)), place((dx, y, dz)), .10, paint, .95)
        shape.box(place((dx, -y * .55, 0)), (.05, y * .9, 2 * z), paint, turn)
    shape.box(place((0, y + .04, 0)), (2 * x + .2, .09, 2 * z + .25), paint, turn, 1.05)
    shape.box(place((0, -y * .55, z)), (2 * x, y * .9, .05), paint, turn)
    shape.box(place((0, -y * .55, -z)), (2 * x, y * .9, .05), paint, turn)
    shape.box(place((0, -y * .5, -z * .35)), (.55, .14, .5), "leather", turn)
    shape.box(place((0, -y * .1, -z * .6)), (.52, .6, .12), "leather", turn)
    for n in glass:
        at, pane = (((0, y * .42, z), (2 * x - .1, y * 1.05, .02)), ((0, y * .42, -z), (2 * x - .1, y * 1.05, .02)),
                    ((-x, y * .42, 0), (.02, y * 1.05, 2 * z - .1)), ((x, y * .42, 0), (.02, y * 1.05, 2 * z - .1)))[n]
        shape.box(place(at), pane, "glass", turn)


def bucket(shape, at, size, pitch, paint, teeth):
    """Scoop open towards +z: a curved plate, two cheeks and its teeth."""
    wide, r = size
    place = turned(at, (0, pitch, 0))

    def shell(u, v):
        a = math.pi * (.15 + 1.05 * v)
        return place(((2 * u - 1) * wide / 2, r * math.cos(a), -r * math.sin(a) + .55 * r * (max(0, v - .75) * 4) ** 2))
    shape.sheet(shell, 4, 14, paint, .95, .04, .8)
    for side in (-1, 1):
        rim = [place((side * wide / 2, r * math.cos(a), -r * math.sin(a))) for a in (math.pi * (.15 + .105 * k) for k in range(11))]
        for p, q in zip(rim, rim[1:]):
            for corners in ((place((side * wide / 2, 0, .1)), p, q), (q, p, place((side * wide / 2 - side * .03, 0, .1)))):
                shape.face(corners, paint, .85)
    for n in range(teeth):
        x = -wide / 2 + wide * (n + .5) / teeth
        shape.beam(place((x, -r * .86, r * .1)), place((x, -r * .95, r * .75)), .11, "steel")


def excavator():
    """Shovel on tracks, its bucket down for good."""
    shape = Shape()
    for side in (-1, 1):
        x = side * 1.25
        shape.loft((x, .55, 0), ((-.32, .5, 2.15), (-.28, .55, 2.2), (.28, .55, 2.2), (.32, .5, 2.15)), "sole", ACROSS, 40, 1.1, square=.62)
        for n in range(26):         # shoes of the track, top and bottom
            z = -1.75 + 3.5 * (n % 13) / 12
            shape.box((x, 1.12 if n < 13 else -.02, z), (.72, .06, .2), "rust", tone=.8)
        for n in range(5):
            shape.bar((x + side * .30, .5, -1.6 + .8 * n), (x + side * .37, .5, -1.6 + .8 * n), .3, "rust", 16)
    shape.box((0, .75, 0), (2., .5, 1.8), "rust", tone=.8)
    shape.turned((0, 1., 0), ((.9, 0), (.95, .25), (.8, .3)), "steel", tone=.8, sides=24)
    turn = (.35, 0, 0)          # the upper part has swung aside
    place = turned((0, 1.3, 0), turn)

    def box(at, size, paint, tone=1., narrow=1.):
        shape.box(place(at), size, paint, turn, tone, narrow)

    box((0, .1, -.3), (2.7, .2, 4.), "rust")
    box((.35, .85, -1.1), (1.9, 1.3, 2.2), "yellow_paint", narrow=.95)
    box((0, .7, -2.35), (2.7, 1.1, .6), "yellow_paint", .85, .9)
    for n in range(6):          # grille of the engine
        box((1.32, .55 + .13 * n, -1.1), (.03, .05, 1.5), "soot")
    shape.bar(place((.8, 1.4, -1.6)), place((.8, 2.1, -1.6)), .07, "rust", 10)
    cab(shape, turned(place((-.85, 1.15, .85)), turn), turn, (1., 1.9, 1.6), "yellow_paint", (1, 2))
    foot, elbow, wrist = (.35, .7, 1.3), (.35, 4.6, 4.3), (.35, .5, 6.3)
    knee = (.35, 3.6, 2.)
    for a, b, thick in ((foot, knee, .42), (knee, elbow, .38), ((.35, 5.1, 3.7), wrist, .32)):
        shape.beam(place(a), place(b), thick, "yellow_paint")
    for a, b in (((.05, .6, 1.7), (.05, 2.6, 2.1)), ((.65, .6, 1.7), (.65, 2.6, 2.1)), ((.35, 4., 2.4), (.35, 5.1, 3.7)), ((.35, 4.1, 4.75), (.35, 1.2, 6.5))):
        middle = tuple((p + q) / 2 for p, q in zip(a, b))
        shape.bar(place(a), place(middle), .10, "yellow_paint", 10, .85)
        shape.bar(place(middle), place(b), .05, "steel", 8)
    bucket(shape, place((.35, .0, 6.4)), (1.2, .75), .5, "rust", 5)
    return shape


def loader():
    """Loader on wheels, one tyre flat, its scoop on the ground."""
    shape = Shape()
    for x in (-1.05, 1.05):
        wheel(shape, (x, .8, 1.25), .82, .55, x > 0)
        wheel(shape, (x, .8, -1.45), .82, .55)
        shape.box((x, 1.72, -1.45), (.6, .08, 1.7), "yellow_paint", tone=.9)
    shape.box((0, 1., -.1), (1.3, .5, 4.), "rust", tone=.85)
    shape.box((0, 1.75, -1.75), (1.35, 1.1, 2.), "yellow_paint", narrow=.92)
    shape.box((0, 1.7, -2.77), (1.1, .8, .05), "soot")
    for n in range(5):
        shape.box((0, 1.4 + .15 * n, -2.81), (1.1, .04, .03), "yellow_paint", tone=.85)
    shape.box((.72, 2.0, -1.9), (.05, .75, 1.2), "yellow_paint", (0, 0, -.7), .9)       # open bonnet
    shape.bar((-.45, 2.2, -2.), (-.45, 2.95, -2.), .06, "rust", 10)
    cab(shape, turned((0, 2.25, -.1), (0, 0, 0)), (0, 0, 0), (1.35, 1.75, 1.35), "yellow_paint", (3,))
    for x in (-.62, .62):
        shape.beam((x, 1.75, .8), (x, 1.5, 2.2), .24, "yellow_paint", .95)
        shape.beam((x, 1.5, 2.2), (x, .5, 3.05), .22, "yellow_paint", .95)
        shape.bar((x * .6, 1., 1.), (x * .6, 1.25, 2.3), .07, "steel", 8)
    shape.bar((-.62, 1.5, 2.2), (.62, 1.5, 2.2), .09, "rust", 10)
    bucket(shape, (0, .62, 3.45), (2.7, .62), .1, "rust", 9)
    return shape


def truck():
    """Dump truck with its tray up. The left front wheel is gone: it leans on blocks."""
    shape = Shape()
    lean = (0, .03, .05)
    place = turned((0, 0, 0), lean)
    for x, z in ((1.15, 2.2), (-1.15, -1.1), (1.15, -1.1), (-1.15, -2.7), (1.15, -2.7)):
        wheel(shape, (x, .72, z), .75, .5, z == -2.7 and x < 0)
    for n in range(3):
        shape.box((-1.1, .1 + .22 * n, 2.2), (.75, .2, .4), "old_wood", (.2 * n, 0, 0))
    for x in (-.45, .45):
        shape.beam(place((x, 1.05, -3.6)), place((x, 1.05, 3.1)), .22, "rust", .85)
    for z in (-3.4, -1., 1.):
        shape.beam(place((-.45, 1.05, z)), place((.45, 1.05, z)), .16, "rust")
    shape.bar(place((-1.1, .75, 2.2)), place((1.1, .75, 2.2)), .09, "rust", 10)
    cab(shape, turned(place((0, 2.15, 1.75)), lean), lean, (2.1, 1.8, 1.5), "green_paint", (1, 3))
    shape.box(place((0, 1.55, 3.)), (1.7, .95, 1.2), "green_paint", lean, narrow=.92)
    for n in range(6):
        shape.box(place((0, 1.2 + .13 * n, 3.63)), (1.2, .05, .04), "steel", lean, .8)
    for side in (-1, 1):
        shape.box(place((side * 1.1, 1.6, 2.6)), (.55, .08, 1.7), "green_paint", lean, .9)
        shape.turned(place((side * .72, 1.35, 3.6)), ((.02, .06), (.13, .05), (.13, -.05)), "tin" if side > 0 else "soot", (0, math.pi / 2, 0), 14)
    shape.box(place((0, .85, 3.75)), (2.3, .28, .12), "steel", lean, .8)
    shape.box(place((-1.6, 1.95, 1.35)), (1., 1.2, .05), "green_paint", (.35, 0, .05))     # door left open
    tip = turned(place((0, 1.35, -3.3)), (0, -.6, .05))        # tray, around its hinge
    turn = (0, -.6, .05)
    shape.box(tip((0, .05, 2.)), (2.4, .12, 4.3), "rust", turn)
    for side in (-1, 1):
        shape.box(tip((side * 1.2, .6, 2.)), (.09, 1.05, 4.3), "rust", turn, 1.1)
        for n in range(5):
            shape.box(tip((side * 1.28, .55, .2 + .9 * n)), (.10, 1.1, .12), "rust", turn, .85)
    shape.box(tip((0, .65, 4.15)), (2.4, 1.2, .09), "rust", turn, 1.1)
    shape.bar(place((0, 1.1, -.9)), tip((0, 0, 2.6)), .09, "steel", 10)
    return shape


def wagon():
    """Tipping wagon on what is left of its track."""
    shape = Shape()
    for n in range(14):
        if n != 9:
            shape.box((.03 * (n % 3 - 1), .02, -4.6 + .7 * n), (1.5, .14, .2), "dark_wood", (.05 * (n * 5 % 3 - 1), 0, 0), .9 + .08 * (n % 3))
    for side in (-1, 1):
        shape.beam((side * .38, .14, -4.9), (side * .38, .14, 3.4 if side < 0 else 4.9), .075, "rust")
    shape.beam((-.38, .14, 3.4), (-.75, .32, 5.1), .075, "rust")
    for z in (-.55, .55):
        for side in (-1, 1):
            shape.turned((side * .38, .38, z), ((.05, -.05), (.21, -.05), (.21, .03), (.26, .04), (.26, .06), (.05, .06)), "rust", ACROSS, 18)
        shape.bar((-.4, .38, z), (.4, .38, z), .04, "steel", 8)
        shape.beam((-.35, .55, z * 1.6), (.35, .55, z * 1.6), .10, "rust")
        shape.beam((0, .5, z * 1.6), (0, 1.0, z * 1.6), .12, "rust")
    for side in (-1, 1):
        shape.beam((side * .3, .5, -1.05), (side * .3, .5, 1.05), .10, "rust")
    place = turned((0, 1.05, 0), (0, 0, .22))
    profile = ((-.72, .62), (-.62, .1), (-.2, -.32), (.2, -.32), (.62, .1), (.72, .62))

    def tub(u, v):
        k = min(4, int(u * 5))
        (x0, y0), (x1, y1) = profile[k], profile[k + 1]
        return place((x0 + (x1 - x0) * (5 * u - k), y0 + (y1 - y0) * (5 * u - k), .85 - 1.7 * v))
    shape.sheet(tub, 10, 4, "rust", 1.05, .03, .75)
    for end in (-.85, .85):
        corners = [place((x, y, end)) for x, y in profile]
        shape.face(corners[:4], "rust")
        shape.face([corners[0], *corners[3:]], "rust")
    return shape
