"""Barrels and crates."""
import math
from ..render.geometry import IRON, PLANKS
from .palette import DARK, DARK_WOOD, UP


def barrel(b, x, z, base=0.):
    b.lathe((x, base, z), UP, ((0, 0.), (0, 0.3), (0.25, 0.37), (0.5, 0.39), (0.75, 0.37), (1., 0.3), (1., 0.)),
            PLANKS, "#7A4E2C", 14)
    for y, r in ((0.1, 0.33), (0.33, 0.385), (0.68, 0.385), (0.91, 0.33)):
        b.ring((x, base + y, z), UP, r, 0.035, IRON, DARK, 14)


def crate(b, x, z, side, yaw=0., base=0.):
    centre = (x, base + side / 2, z)
    b.block(centre, (side * 0.94,) * 3, PLANKS, "#9C7446", yaw)
    sin, cos = math.sin(yaw), math.cos(yaw)
    h = side / 2
    at = lambda i, j, k: (x + h * (i * cos + k * sin), base + h + h * j, z + h * (k * cos - i * sin))
    corners = (-1, 1)
    for i in corners:
        for j in corners:
            for a, c in ((at(i, j, -1), at(i, j, 1)), (at(-1, i, j), at(1, i, j)), (at(i, -1, j), at(i, 1, j))):
                b.beam(a, c, side * 0.09, PLANKS, DARK_WOOD)
