"""Slender iron columns with their scrolled brackets and hanging lanterns."""
import math

from ...render.geometry import BRASS, IRON
from ..lanterns import lantern
from ..palette import DARK, GOLD
from .sizes import POSTS, POSTS_X, UP

SHAFT = ((0, 0.2), (0.14, 0.2), (0.2, 0.15), (0.42, 0.14), (0.52, 0.085), (3.1, 0.062), (3.22, 0.11),
         (3.34, 0.07), (3.75, 0.09), (3.88, 0.15), (3.96, 0.08), (4.6, 0.06))


def scroll(b, z, way):
    """A bracket curling in on itself, beside the column at `z`, towards `way`."""
    points = [(POSTS_X, 2.75, z), (POSTS_X, 3.2, z + way * 0.15), (POSTS_X, 3.55, z + way * 0.5),
              (POSTS_X, 3.74, z + way * 1.0), (POSTS_X, 3.82, z + way * 1.35)]
    b.curve(points, 0.035, IRON, DARK)
    centre_y, centre_z = 3.45, z + way * 0.28
    spiral = []
    for i in range(22):
        angle, radius = 0.45 * i, 0.22 * (1 - i / 28)
        spiral.append((POSTS_X, centre_y + radius * math.cos(angle), centre_z + way * radius * math.sin(angle)))
    b.curve(spiral, 0.022, IRON, DARK, 6)
    b.ball(spiral[-1], 0.045, BRASS, GOLD, 8)


def columns(b):
    for z in POSTS:
        b.lathe((POSTS_X, 0.25, z), UP, SHAFT, IRON, DARK, 16)
        for y in (0.72, 3.33):
            b.ring((POSTS_X, y, z), UP, 0.1, 0.04, BRASS, GOLD, 16)
        for way in (-1, 1):
            scroll(b, z, way)
    for z in (8.4, 11.4, 17.2, 21.6):
        b.rod((-5.6, 3.85, z), (-5.6, 3.1, z), 0.012, IRON, DARK, 6)
        lantern(b, -5.6, 2.9, z)
