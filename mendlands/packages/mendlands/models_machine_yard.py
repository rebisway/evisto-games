"""Models of the repaired loader, of its garage, of the gantry and of the old tank with its counterweight."""
import math

from .models_machines import ACROSS, bucket, cab, wheel as tyred
from .models_yard import FEET, stakes
from .shapes import Shape, wavy

AXLES = 1.25, -1.45         # z of the wheels
SIDE, WHEEL = 1.05, .82     # x of the wheels, and their radius
ARM = 1.85, .75             # height and z of the hinge of the arms
SCOOP = -1.30, 2.35         # the same of the scoop, from this hinge
SEAT = 1.32, -.22           # height and z of who drives


def loader_body():
    """The loader once it is repaired, looking towards +z, without its wheels nor its arms."""
    shape = Shape()
    for x in (-1.05, 1.05):
        for z in AXLES:
            shape.box((x, 1.74, z), (.62, .07, 1.75), "yellow_paint", tone=1.05)
            shape.box((x, 1.60, z + .86), (.60, .30, .05), "yellow_paint", (0, -.5, 0), .95)
        shape.bar((x * .5, .8, 1.25), (x, .8, 1.25), .10, "steel", 10, .8)
        shape.bar((x * .5, .8, -1.45), (x, .8, -1.45), .10, "steel", 10, .8)
    shape.box((0, 1., -.1), (1.3, .5, 4.), "soot", tone=1.35)
    shape.box((0, 1.75, -1.75), (1.35, 1.1, 2.), "yellow_paint", tone=1.12, narrow=.92)
    shape.box((0, 1.7, -2.77), (1.1, .8, .05), "soot")
    for n in range(6):
        shape.box((0, 1.36 + .13 * n, -2.81), (1.1, .04, .03), "yellow_paint", tone=1.05)
    shape.box((0, 1.05, -2.78), (1.7, .30, .12), "soot", tone=1.2)
    shape.bar((-.45, 2.2, -2.), (-.45, 3.05, -2.), .06, "steel", 12)
    shape.bar((-.45, 3.02, -2.), (-.45, 3.16, -2.09), .06, "steel", 12)
    for x in (-.52, .52):
        shape.turned((x, 1.98, -2.80), ((.02, .03), (.09, .03), (.09, -.03)), "can", (0, math.pi / 2, 0), 14, tone=1.2)
        shape.turned((x, 3.17, .60), ((.10, -.04), (.10, .04), (.02, .05)), "tin", (0, math.pi / 2, 0), 14, tone=1.3)
        shape.bar((x, 1.60, .95), (x, 2.0, .60), .14, "yellow_paint", 10)
    cab(shape, lambda p: (p[0], p[1] + 2.25, p[2] - .1), (0, 0, 0), (1.35, 1.75, 1.35), "yellow_paint", (1,))
    shape.bar((0, 1.75, .40), (0, 2.02, .28), .03, "soot", 8)
    shape.turned((0, 2.03, .26), ((.17, -.012), (.19, 0), (.17, .012)), "soot", (0, .5, 0), 20, ends=False)
    for n in range(3):              # steps of the cab
        shape.box((.78, .75 + .32 * n, .15), (.22, .04, .42), "steel")
    return shape


def loader_wheel():
    """A wheel around its axis, along x."""
    shape = Shape()
    tyred(shape, (0, 0, 0), WHEEL, .55)
    for side in (-1, 1):
        shape.turned((side * .20, 0, 0), ((.02, .02), (.36, .02), (.42, 0), (.36, -.02)), "yellow_paint", ACROSS, 24, tone=1.1)
    return shape


def loader_arms():
    """Both arms, from their hinge."""
    shape = Shape()
    for x in (-.62, .62):
        shape.beam((x, 0, 0), (x, -.20, 1.45), .24, "yellow_paint", 1.1)
        shape.beam((x, -.20, 1.45), (x, SCOOP[0] + .05, SCOOP[1]), .22, "yellow_paint", 1.1)
        shape.bar((x * .6, -.55, .15), (x * .6, -.40, 1.35), .075, "steel", 10, 1.2)
    return shape.bar((-.62, -.20, 1.45), (.62, -.20, 1.45), .09, "steel", 12)


def loader_scoop():
    """The scoop, from its hinge."""
    shape = Shape()
    bucket(shape, (0, .12, .40), (2.7, .62), .1, "steel", 9)
    return shape


def rubble_load():
    """What the scoop holds."""
    shape = Shape()
    for n in range(26):
        x, z = 2.3 * (n * .618 % 1 - .5), .62 + .55 * (n * .7549 % 1 - .5)
        size = .13 + .10 * (n * 5 % 7) / 7
        shape.loft((x, .06 + .16 * (1 - abs(x)), z), ((0, size, .9 * size), (.7 * size, 1.05 * size, .9 * size), (1.4 * size, .4 * size, .4 * size)), "gravel" if n % 3 else "stone", (n, .3, .2), 8, .9 + .05 * (n % 5), .8, .2, seed=n)
    return shape


def stakes_garage():
    return stakes(2.9, 2.9)


def garage():
    """High open shed: a roof on six posts, a back wall, a rack of drums, a chain hoist and a pit cover."""
    shape = Shape()
    for x in (-2.6, 2.6):
        for z in (-2.5, 0, 2.5):
            shape.box((x, 1.55, z), (.18, 4.5, .18), "dark_wood", tone=1.1)
        shape.beam((x, 3.72, -2.9), (x, 4.05, 2.9), .16, "dark_wood")
        for a, b in ((-2.5, -1.4), (2.5, 1.4)):
            shape.beam((x, 2.8, a), (x, 3.75, b), .10, "wood")
    for z in (-2.5, 0, 2.5):
        shape.beam((-2.7, 3.84 + .057 * z, z), (2.7, 3.84 + .057 * z, z), .16, "dark_wood", 1.05)
    for n in range(5):
        shape.sheet(wavy((-3.05 + 1.22 * n, 3.93 + .012 * (n % 2), -3.1), (0, .60, 6.2), (1.30, 0, 0), (0, .99, -.10), 9, .017), 36, 2, "rust" if n in (1, 4) else "tin", (1., .95, 1.05, .92, 1.)[n])
    for n in range(17):             # back wall
        shape.box((.01 * (n % 3 - 1), .14 + .20 * n, -2.62), (5.3, .19, .035), "old_wood", (0, 0, .002 * (n % 3 - 1)), .84 + .05 * (n * 5 % 6))
    for x, paint in ((-2.0, "blue"), (-1.35, "can"), (1.9, "blue")):       # drums
        shape.turned((x, .02, -2.1), ((.28, 0), (.29, .02), (.29, .28), (.305, .30), (.29, .32), (.29, .58), (.305, .60), (.29, .62), (.29, .88), (.02, .86)), paint, sides=24, tone=1.05)
    shape.box((.4, .85, -2.25), (1.7, .07, .55), "wood", tone=1.05)
    for x in (-.35, 1.15):
        shape.box((x, .2, -2.25), (.09, 1.3, .45), "wood")
    for n in range(6):              # tools on the wall
        shape.box((-.4 + .32 * n, 1.75, -2.58), (.05 + .05 * (n % 2), .34 - .04 * (n % 3), .03), "steel", (0, 0, .1 * (n % 3 - 1)), 1.05)
    shape.bar((0, 3.78, .4), (0, 2.75, .4), .018, "steel", 6)       # chain hoist
    shape.box((0, 3.62, .4), (.22, .28, .20), "can")
    shape.turned((0, 2.66, .4), ((.05, -.03), (.085, 0), (.05, .03)), "steel", (0, math.pi / 2, 0), 14, ends=False)
    for n in range(5):              # planks where the wheels go
        for x in (-1.05, 1.05):
            shape.box((x, .02, -1.7 + .95 * n), (.75, .05, .90), "old_wood", tone=.85 + .05 * (n % 3))
    for x in (2.05, 2.3):
        shape.turned((x, .33, -1.2), ((.18, -.10), (.32, -.12), (.33, .12), (.18, .10)), "sole", (0, 0, math.pi / 2 + .15), 20, ends=False)
    return shape


def stakes_gantry():
    return stakes(2.2, 2.0)


def gantry():
    """Two trestles, a long beam over the edge, its stay and its ballast. The beam goes towards -z."""
    shape = Shape()
    top = 5.75
    for z in (-1.7, 1.5):
        for side in (-1, 1):
            shape.beam((side * 1.7, FEET, z), (side * .16, top, z), .20, "dark_wood", 1.1)
        shape.beam((-1.05, 2.3, z), (1.05, 2.3, z), .13, "wood")
    for side in (-1, 1):
        shape.beam((side * 1.05, 2.3, -1.7), (side * .55, 4.3, 1.5), .10, "wood", .95)
    shape.beam((0, top + .1, 2.6), (0, top + .1, -8.2), .30, "dark_wood", 1.15)
    shape.beam((-.3, top + .38, -7.9), (4.9, top + .38, -7.9), .20, "dark_wood", 1.05)
    shape.bar((0, top + 1.6, 0), (0, top, 0), .10, "wood", 10)
    shape.bar((0, top + 1.55, 0), (0, top + .28, -7.6), .025, "steel", 6)
    shape.bar((0, top + 1.55, 0), (0, FEET + .4, 3.2), .025, "steel", 6)
    for x in (0, 4.4):              # sheaves
        shape.turned((x, top + .08, -7.9), ((.05, -.06), (.22, -.06), (.17, 0), (.22, .06), (.05, .06)), "rust", ACROSS, 22)
        shape.bar((x - .12, top + .08, -7.9), (x + .12, top + .08, -7.9), .035, "steel", 8)
    for n in range(9):              # ballast on the back
        size = .28 + .06 * (n * 5 % 4)
        shape.loft((.45 * (n % 3 - 1), .08 + .26 * (n // 5), 2.5 + .5 * (n % 2)), ((0, size, .9 * size), (.6 * size, 1.05 * size, .9 * size), (1.3 * size, .5 * size, .5 * size)), "stone", (n, .1, .1), 9, .95 + .05 * (n % 4), .8, .15, seed=n + 5)
    # winch drum with its crank
    shape.turned((0, 1.05, .9), ((.05, -.42), (.30, -.42), (.30, -.36), (.17, -.35), (.17, .35), (.30, .36), (.30, .42), (.05, .42)), "rope", ACROSS, 22)
    for side in (-1, 1):
        shape.beam((side * .50, FEET + .3, .9), (side * .50, 1.1, .9), .12, "wood")
    shape.bar((.50, 1.05, .9), (.78, 1.05, .9), .025, "steel", 8)
    shape.bar((.78, 1.05, .9), (.78, 1.40, .98), .025, "steel", 8)
    return shape.bar((0, 1.22, .9), (0, top - .05, 0), .015, "steel", 5)


def old_tank():
    """The tank around its middle, its axis along y: that of the physics. Once it lies, its eye is at the top."""
    shape = Shape()
    r, half = .95, 1.30
    profile = ((.02, -half - .16), (.50, -half - .13), (.84, -half - .03), (r, -half + .12), (r, -half * .5), (r + .02, -half * .5 + .02), (r + .02, -half * .5 + .07), (r, -half * .5 + .09), (r, half * .5 - .09),
               (r + .02, half * .5 - .07), (r + .02, half * .5 - .02), (r, half * .5), (r, half - .12), (.84, half + .03), (.50, half + .13), (.02, half + .16))
    shape.turned((0, 0, 0), profile, "rust", sides=40, tone=1.15)
    for side in (-1, 1):            # what is left of its paint
        shape.turned((0, side * .32, 0), ((r + .004, -.16), (r + .008, 0), (r + .004, .16)), "green_paint", sides=40, tone=1.05, ends=False)
    # lying, what was towards +x is above, by the turn of hoist_view.py
    shape.turned((r - .02, 0, 0), ((.27, 0), (.27, .12), (.31, .12), (.31, .16), (.02, .18)), "rust", (0, 0, -math.pi / 2), 20, tone=.9)
    shape.bar((r + .10, -.42, 0), (r + .28, -.42, 0), .03, "steel", 8)
    shape.bar((r + .10, .42, 0), (r + .28, .42, 0), .03, "steel", 8)
    shape.bar((r + .28, -.42, 0), (r + .28, .42, 0), .03, "steel", 8)
    shape.bar((-.55, half + .05, .4), (-.55, half + .42, .4), .07, "steel", 12)
    return shape


def big_tank():
    """The same on its cradle, near the lake, with its tap and its ladder."""
    from .turns import moved
    shape, tank = Shape(), old_tank().vertices
    turn, high = (0., 0., math.sin(math.pi / 4), math.cos(math.pi / 4)), 1.42
    for n in range(0, len(tank), 8):
        x, y, z = moved(turn, tank[n:n + 3])
        shape.vertices.extend((x, y + high, z, *moved(turn, tank[n + 3:n + 6]), *tank[n + 6:n + 8]))
    for x in (-.85, .85):
        shape.box((x, .28, 0), (.22, .5, 1.9), "dark_wood", tone=1.05)
        for side in (-1, 1):
            shape.beam((x, .50, side * .92), (x, .98, side * .72), .18, "dark_wood")
    shape.bar((-1.52, .72, 0), (-1.72, .72, 0), .05, "steel", 10)
    shape.bar((-1.66, .72, 0), (-1.66, .56, 0), .04, "steel", 10)
    for z in (.75, 1.15):
        shape.bar((.35, 0, 1.45), (.35, 2.35, .62), .025, "wood", 8) if z < 1 else shape.bar((.75, 0, 1.45), (.75, 2.35, .62), .025, "wood", 8)
    for n in range(7):
        part = (n + .6) / 7.4
        shape.bar((.33, 2.35 * part, 1.45 - .83 * part), (.77, 2.35 * part, 1.45 - .83 * part), .018, "wood", 7, 1.1)
    return shape


def stakes_big_tank():
    return stakes(1.6, 1.2)


def tub(heaps):
    """The tub of the wagon around its middle, with so many heaps of rubble in it."""
    shape = Shape()
    profile = ((-.60, .42), (-.52, 0), (-.20, -.40), (.20, -.40), (.52, 0), (.60, .42))

    def side(u, v):
        k = min(4, int(u * 5))
        (x0, y0), (x1, y1) = profile[k], profile[k + 1]
        return x0 + (x1 - x0) * (5 * u - k), y0 + (y1 - y0) * (5 * u - k), .75 - 1.5 * v
    shape.sheet(side, 10, 4, "rust", 1.05, .03, .75)
    for end in (-.75, .75):
        corners = [(x, y, end) for x, y in profile]
        for face in (corners[:4], [corners[0], *corners[3:]]):
            shape.face(face, "rust")
            shape.face(face[::-1], "rust", .8)
        shape.bar((-.55, .42, end), (0, .62, end * .1), .022, "steel", 6)
        shape.bar((.55, .42, end), (0, .62, end * .1), .022, "steel", 6)
    for n in range(4 * heaps):
        size, high = .16 + .05 * (n * 5 % 4), -.28 + .075 * (n / 4)
        shape.loft((.75 * (n * .618 % 1 - .5), high, 1.1 * (n * .7549 % 1 - .5)), ((0, size, .9 * size), (.7 * size, size, .9 * size), (1.3 * size, .4 * size, .4 * size)), "stone" if n % 3 else "gravel", (n, .3, .2), 8, .9 + .05 * (n % 5), .8, .2, seed=n)
    return shape


def lorry():
    """The old lorry which brings the founders, looking towards +z, without its wheels: a round bonnet, a wooden bed, its load under a cover."""
    shape = Shape()
    for x in (-.42, .42):
        shape.box((x, .82, -.6), (.14, .20, 6.0), "soot", tone=1.2)
    cab(shape, lambda p: (p[0], p[1] + 1.95, p[2] + 1.15), (0, 0, 0), (1.95, 1.75, 1.35), "sky", (0, 1, 2, 3))
    shape.box((0, 1.05, 1.15), (1.98, .35, 1.4), "blue", tone=1.1)
    shape.loft((0, .85, 2.55), ((0, .82, .85), (.45, .80, .82), (.70, .68, .70), (.80, .45, .50)), "blue", sides=24, tone=1.1, square=.6)
    for side in (-1, 1):
        shape.loft((side * .95, .72, 2.62), ((0, .30, .72), (.28, .30, .68), (.40, .24, .50), (.44, .10, .25)), "blue", sides=18, tone=.95, square=.7)
        shape.turned((side * .62, 1.25, 3.38), ((.02, .06), (.15, .05), (.17, -.04), (.10, -.10)), "tin", (0, math.pi / 2, 0), 18, tone=1.3)
        shape.box((side * 1.22, .95, .55), (.45, .06, .75), "steel")
    for n in range(7):              # radiator
        shape.box((0, .92 + .09 * n, 3.40), (.72, .035, .04), "steel", tone=1.2)
    shape.box((0, .72, 3.52), (1.95, .16, .10), "steel", tone=1.1)
    for n in range(8):              # bed
        shape.box((-.98 + .28 * n, 1.08, -1.75), (.27, .07, 3.9), "old_wood", tone=.9 + .05 * (n % 4))
    for side in (-1, 1):
        for k in range(3):
            shape.box((side * 1.12, 1.24 + .20 * k, -1.75), (.05, .17, 3.9), "wood", tone=.9 + .06 * k)
        for z in (-3.6, -2.3, -1.1, .1):
            shape.box((side * 1.16, 1.42, z), (.07, .75, .09), "dark_wood")
    shape.box((0, 1.42, -3.70), (2.25, .62, .06), "wood")

    def cover(u, v):
        x, z = -1.05 + 2.1 * u, -3.55 + 3.6 * v
        return x, 1.62 + .62 * math.sin(math.pi * min(1., max(0., .04 + .92 * u))) ** .6 + .10 * math.sin(3.1 * z) * math.sin(math.pi * u) + .05 * math.sin(7 * x + 2 * z), z
    shape.sheet(cover, 22, 26, "canvas", 1.05, .03)
    for z in (-2.9, -1.7, -.5):     # its ropes
        points = [(x, cover((x + 1.05) / 2.1, (z + 3.55) / 3.6)[1] + .03, z) for x in (-1.04 + .16 * k for k in range(14))]
        for a, b in zip(points, points[1:]):
            shape.bar(a, b, .018, "rope", 5)
    for x, y in ((-.5, 2.95), (.15, 2.98), (.6, 2.92)):     # on the roof
        shape.bar((x, y, .7), (x + .1, y, 1.7), .13, "blanket" if x < 0 else "canvas" if x < .5 else "burlap", 12)
    return shape


def lorry_wheel():
    shape = Shape()
    tyred(shape, (0, 0, 0), .52, .30)
    return shape.turned((0, 0, 0), ((.02, .17), (.20, .16), (.22, .12)), "sky", ACROSS, 18, tone=1.1)


LORRY_AXLES = (2.62, .98), (-1.6, 1.0), (-2.75, 1.0)       # z, then x of the wheels


def cable():
    """A metre of steel cable, along y."""
    return Shape().bar((0, 0, 0), (0, 1.02, 0), .022, "steel", 6, .8)
