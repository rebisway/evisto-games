"""Models of what keeps and catches the water: the sheets for the rain, their gutter and the water tower."""
import math

from .models_yard import FEET, stakes
from .rainwater import INLET, LIP, OUTLET, SHEET
from .shapes import Shape, wavy

RISE = .75              # metres from the low edge of a sheet to the high one


def stakes_rain_sheet():
    return stakes(1.5, 1.2)


def stakes_water_tower():
    return stakes(1.2, 1.2)


def half_pipe(shape, a, b, radius, paint, tone=1.):
    """Gutter from a point to another one, along x or z."""
    along = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    x, z = (0, 1) if abs(along[0]) > abs(along[2]) else (1, 0)

    def surface(u, v):
        angle = math.pi * u
        across = radius * math.cos(angle)
        return a[0] + along[0] * v + x * across, a[1] + along[1] * v - radius * math.sin(angle), a[2] + along[2] * v + z * across
    shape.sheet(surface, 10, 1, paint, tone)


def rain_sheet():
    """Three corrugated sheets on old posts, which lean towards a gutter (+z)."""
    shape, (wide, deep) = Shape(), SHEET
    for x in (-1.32, 1.32):
        shape.bar((x, FEET, 1.0), (x, LIP + .02, 1.0), .055, "wood", 10, end=.048)
        shape.bar((x, FEET, -1.0), (x, LIP + .62, -1.0), .055, "wood", 10, .92, end=.048)
        shape.beam((x, LIP - .06, 1.24), (x, LIP + RISE - .06, -1.24), .07, "dark_wood", 1.1)
        shape.bar((x, .25, 1.0), (x, 1.62, -1.0), .026, "wood", 8, 1.05)
    for z, y in ((1.0, LIP + .045), (0, LIP + .345), (-1.0, LIP + .645)):
        shape.beam((-1.5, y, z), (1.5, y, z), .055, "dark_wood")
    for n in range(3):
        x = -wide / 2 + wide / 3 * (n + 1) + .03
        shape.sheet(wavy((x, LIP + .07 + .012 * (n % 2), deep / 2 + .02), (0, RISE, -deep - .04), (-wide / 3 - .06, 0, 0), (0, .95, .3), 9, .016), 36, 2, ("tin", "rust", "tin")[n], (.95, 1.05, 1.08)[n])
    half_pipe(shape, (-wide / 2, LIP + .03, deep / 2 + .06), (wide / 2, LIP + .03, deep / 2 + .06), .07, "tin", .9)
    for x in (-1.2, 1.2):
        shape.bar((x, LIP + .06, 1.05), (x, LIP - .05, deep / 2 + .06), .008, "steel", 5)
    for n, (x, z) in enumerate(((-1.0, -.7), (.15, -.95), (1.1, -.6))):     # stones against the wind
        y = LIP + .10 + RISE * (deep / 2 - z) / deep
        shape.loft((x, y, z), ((-.05, .10, .08), (.03, .14, .11), (.10, .05, .04)), "stone", (n, .25, 0), 9, 1., rough=.2, seed=n)
    return shape


def gutter():
    """A metre of the gutter which leads to the water, along +z."""
    shape = Shape()
    half_pipe(shape, (0, .03, -.03), (0, .03, 1.03), .065, "tin", 1.)
    return shape.bar((-.065, .035, 0), (.065, .035, 0), .008, "steel", 5)


def water_tower():
    """An old drum on four posts, with its ladder in front (+z) and the pipe which goes down in the middle."""
    shape = Shape()
    foot, head, floor = 1.02, .70, OUTLET - .10

    def post(a, b, y):
        part = foot + (head - foot) * y / floor
        return a * part, y, b * part
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        shape.loft((a * foot, 0, b * foot), ((-.3, .24, .22), (.04, .22, .20), (.10, .12, .11)), "stone", (a + 2 * b, 0, 0), 9, rough=.15, seed=a + 2 * b + 4)
        x, y, z = post(a, b, floor - .16)
        shape.beam((a * foot * 1.08, FEET, b * foot * 1.08), (x, y, z), .15, "dark_wood", 1.12)
    corners = (-1, -1), (1, -1), (1, 1), (-1, 1)
    for n, one in enumerate(corners):
        other = corners[(n + 1) % 4]
        shape.beam(post(*one, 1.25), post(*other, 1.25), .08, "wood", .95)
        if n != 2:              # the ladder is on this side
            shape.beam(post(*one, .25), post(*other, 1.2), .055, "wood", 1.05)
            shape.beam(post(*other, 1.3), post(*one, 2.4), .055, "wood")
    for x in (-.72, .72):
        shape.box((x, floor - .11, 0), (.14, .16, 1.95), "dark_wood", tone=1.05)
    for n in range(9):
        shape.box((0, floor, -.88 + .22 * n), (1.95 + .04 * (n * 5 % 3), .05, .205), "old_wood", tone=.86 + .05 * (n * 7 % 6))
    high = INLET - OUTLET
    profile = ((.76, 0), (.84, .2 * high), (.88, .5 * high), (.84, .8 * high), (.76, high), (.71, high), (.72, high - .06))
    shape.turned((0, OUTLET - .06, 0), profile, "wood", sides=36, tone=1.02, ends=False)
    for part, radius in ((.06, .785), (.28, .858), (.72, .858), (.94, .785)):
        shape.turned((0, OUTLET - .06 + part * high - .03, 0), ((radius, 0), (radius + .012, .03), (radius, .06)), "rust" if part < .5 else "steel", sides=36, ends=False)
    shape.turned((0, INLET - .12, 0), ((.72, 0), (.70, .03), (.02, .04)), "old_wood", sides=30, tone=1.1)
    shape.box((.25, INLET - .06, .2), (.40, .04, .40), "wood", (.3, 0, 0), 1.15)        # hatch
    # the pipe, its valve and its foot
    shape.bar((0, .05, 0), (0, floor, 0), .055, "blue", 14, .95)
    shape.bar((0, 1.18, 0), (0, 1.30, 0), .085, "steel", 14, 1.1)
    shape.bar((0, 1.24, 0), (0, 1.24, .16), .018, "steel", 8)
    shape.turned((0, 1.24, .15), ((.075, 0), (.085, .012), (.075, .025)), "can", (0, math.pi / 2, 0), 16)
    shape.turned((0, 0, 0), ((.13, 0), (.12, .05), (.06, .09)), "steel", sides=14)
    # ladder
    for x in (-.20, .20):
        shape.bar((x, -.1, 1.55), (x, OUTLET + .5, .98), .026, "wood", 8, 1.12)
    for n in range(9):
        part = (.32 + .32 * n) / (OUTLET + .6)
        y, z = -.1 + part * (OUTLET + .6), 1.55 - .57 * part
        shape.bar((-.23, y, z), (.23, y, z), .018, "wood", 8, 1.2)
    return shape


def better_water_tower():
    """What an improved tower gets: a second drum on a stand over the first one."""
    shape, floor, high = Shape(), INLET + .16, 1.25
    for a in (-1, 1):
        for b in (-1, 1):
            shape.beam((a * .92, OUTLET - .1, b * .92), (a * .74, floor, b * .74), .11, "dark_wood", 1.1)
        shape.box((a * .60, floor + .02, 0), (.12, .10, 1.75), "dark_wood")
        shape.beam((a * .90, OUTLET, -.90), (a * .76, floor - .05, .76), .05, "wood")
    for n in range(8):
        shape.box((0, floor + .09, -.77 + .22 * n), (1.70, .045, .205), "old_wood", tone=.88 + .05 * (n * 7 % 5))
    profile = ((.66, 0), (.73, .2 * high), (.76, .5 * high), (.73, .8 * high), (.66, high), (.61, high), (.62, high - .06))
    shape.turned((0, floor + .11, 0), profile, "wood", sides=32, tone=.96, ends=False)
    for part, radius in ((.07, .685), (.30, .745), (.70, .745), (.93, .685)):
        shape.turned((0, floor + .08 + part * high, 0), ((radius, 0), (radius + .012, .03), (radius, .06)), "steel" if part < .5 else "rust", sides=32, ends=False)
    shape.turned((0, floor + high, 0), ((.62, 0), (.60, .03), (.02, .04)), "old_wood", sides=28, tone=1.1)
    shape.bar((.72, floor + .22, -.35), (.98, floor + .22, -.45), .035, "blue", 10)
    return shape.bar((.98, floor + .24, -.45), (.98, OUTLET + .25, -.45), .035, "blue", 10)
