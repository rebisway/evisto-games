"""Houses, dome, sky and trees that close the view."""
import math
from random import Random
from ..render.geometry import ASHLAR, BRASS, BRICK, PLANKS, SKY, SLATE, WINDOW
from ..sim.level import LANDING
from .palette import GOLD, PALE_STONE, NORTH, SOUTH, EAST, UP
from .foliage import foliage
from .lanterns import street_lamp


def town(b):
    """Houses, dome, trees and street furniture that close the view."""
    b.zone = "far"
    b.ball((0, 0, 0), 150., SKY, "#FFFFFF", 24)
    random = Random(7)
    rows = [((x, 44.5 + random.random() * 5), EAST, SOUTH) for x in range(-27, 30, 6)]
    rows += [((-16.5 - random.random() * 2, z), NORTH, EAST) for z in range(-3, 44, 6)]
    rows += [((16.5 + random.random() * 2, z), NORTH, (-1., 0., 0.)) for z in range(-3, 44, 6)]
    rows += [((x, -11.), EAST, NORTH) for x in range(-24, 27, 6)]
    for (x, z), along, out in rows:
        high = 7.5 + random.random() * 5.5
        wide, deep = 5.4, 4.
        dx, dz = (wide, deep) if along[0] else (deep, wide)
        walls = random.choice(("#9A5A42", "#A8906E", "#8A4C3A", "#B09A7C"))
        b.box((x - dx / 2, 0, z - dz / 2), (x + dx / 2, high, z + dz / 2),
              BRICK if walls[1] in "89" else ASHLAR, walls, skip=("bottom",))
        b.box((x - dx / 2 - 0.15, high, z - dz / 2 - 0.15), (x + dx / 2 + 0.15, high + 0.25, z + dz / 2 + 0.15),
              ASHLAR, PALE_STONE)
        inset = 1.1
        low = [(x + i * dx / 2, high + 0.25, z + k * dz / 2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        top = [(x + i * (dx / 2 - inset), high + 1.9, z + k * (dz / 2 - inset)) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b.solid(low + top, SLATE, "#444C5C")
        for side in (-1.4, 1.4):
            cx, cz = x + along[0] * side, z + along[2] * side
            b.box((cx - 0.22, high + 1.2, cz - 0.22), (cx + 0.22, high + 3., cz + 0.22), BRICK, "#8B4A36")
            b.box((cx - 0.28, high + 3., cz - 0.28), (cx + 0.28, high + 3.18, cz + 0.28), ASHLAR, PALE_STONE)
        face = (x + out[0] * dx / 2, z + out[2] * dz / 2)
        for floor in range(int((high - 1.5) // 2.3)):
            for column in (-1.7, 0., 1.7):
                at = (face[0] + along[0] * column + out[0] * 0.02, 1.4 + 2.3 * floor, face[1] + along[2] * column + out[2] * 0.02)
                turn = along if out[0] * along[2] - out[2] * along[0] > 0 else (-along[0], 0., -along[2])
                half = 0.45
                corner = lambda u, v: (at[0] + turn[0] * u, at[1] + v, at[2] + turn[2] * u)
                b.quad((corner(-half, 0), corner(half, 0), corner(half, 1.35), corner(-half, 1.35)), WINDOW, "#FFC46A")
                b.beam(corner(-0.6, -0.06), corner(0.6, -0.06), 0.12, ASHLAR, PALE_STONE)
                b.beam(corner(-0.6, 1.45), corner(0.6, 1.45), 0.14, ASHLAR, PALE_STONE)
    # Domed tower behind the station
    b.cylinder((-14, 0, 38), UP, 13., 3.2, ASHLAR, "#B7A484", 16)
    for i in range(12):
        a = math.tau * i / 12
        b.cylinder((-14 + 3.3 * math.cos(a), 9.5, 38 + 3.3 * math.sin(a)), UP, 3.4, 0.22, ASHLAR, "#CDBB98", 8)
    b.lathe((-14, 13, 38), UP, [(3.6 * math.sin(a * math.pi / 14), 3.5 * math.cos(a * math.pi / 14)) for a in range(8)],
            SLATE, "#5A7280", 20)
    b.lathe((-14, 16.6, 38), UP, ((0, 0.6), (1.2, 0.5), (1.9, 0.08), (3., 0.)), BRASS, GOLD, 12)
    # Trees over the walls
    for x, y, z in ((-10.5, 6.2, 1.5), (-13, 7., -2.), (-12.8, 8.5, 31.), (13.5, 7., 2.), (-6, 8.6, 42.5), (9, 8.8, 43)):
        b.cylinder((x, 0, z), UP, y - 1., 0.22, PLANKS, "#4E3524", 8)
        foliage(b, random, (x, y, z))
    b.zone = ""
    street_lamp(b, 4.6, 6.4)
    street_lamp(b, -3., 38.5, LANDING)
    # Curb stones along the walls
    for x in (-11.95, 11.75):
        b.box((x, 0, -5), (x + 0.2, 0.14, 7.5), ASHLAR, "#B3A48C")
