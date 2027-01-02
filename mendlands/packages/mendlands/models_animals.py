"""Models of the butterflies, looking towards +z. The other animals come from tools/make_animals.py."""
import math

from .shapes import Shape

FLUTTER = .004                  # height of the shoulder of a wing


def lie(shape, at, rings, paint, tone=1., **more):
    """A body along z: `rings` are (place along it, half width, half height, rise)."""
    return shape.loft(at, [(along, wide, high, 0, -rise) for along, wide, high, rise in rings], paint, (0, math.pi / 2, 0), tone=tone, **more)


def butterfly():
    shape = Shape()
    lie(shape, (0, 0, 0), ((-.018, .001, .001, 0), (-.004, .0028, .0028, 0), (.008, .0034, .0034, 0), (.016, .001, .001, 0)), "soot", sides=7)
    for side in (-1, 1):
        shape.bar((0, .001, .014), (side * .008, .007, .028), .0005, "soot", 4)
    return shape


def flutter(side, paint):
    """Both wings of a side, with their dark edge."""
    shape = Shape()
    for z, long, deep, turn in ((.007, .040, .030, .35), (-.006, .030, .030, -.45)):
        for size, color, lift in ((1., "soot", 0.), (.84, paint, .0006)):
            def surface(u, v, size=size, lift=lift):
                a, away = math.tau * u, size * math.sqrt(v)
                x, y = .5 * long * (1 + away * math.cos(a)), .5 * deep * away * math.sin(a) * (.55 + .45 * (1 + away * math.cos(a)) / 2)
                return side * (x * math.cos(turn) + FLUTTER * .2), lift, z + y + x * math.sin(turn)
            shape.sheet(surface, 14, 3, color, 1.15, .0004, 1.)
    return shape


def yellow_left():
    return flutter(-1, "butter")


def yellow_right():
    return flutter(1, "butter")


def orange_left():
    return flutter(-1, "carrot")


def orange_right():
    return flutter(1, "carrot")


def white_left():
    return flutter(-1, "white_fur")


def white_right():
    return flutter(1, "white_fur")
