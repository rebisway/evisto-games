"""Side tanks, cab with round windows and curved roof."""
import math

from ...render.geometry import BRASS, IRON, PLANKS, WINDOW
from ..palette import DARK_WOOD, GOLD
from .sizes import BLACK, CAB, GREEN, TAIL, X

HALF = 0.62


def tanks(b):
    for side in (-1, 1):
        x0, x1 = sorted((X + side * 0.4, X + side * HALF))
        b.chamfered((x0, 0.68, 17.0), (x1, 1.2, CAB), IRON, GREEN, 0.08)
        edge = X + side * (HALF + 0.005)
        corners = [(edge, 0.76, 17.08), (edge, 0.76, CAB - 0.08), (edge, 1.12, CAB - 0.08), (edge, 1.12, 17.08)]
        b.curve(corners + corners[:1], 0.016, BRASS, GOLD, 6)


def walls(b):
    b.chamfered((X - HALF, 0.68, CAB), (X + HALF, 1.55, TAIL), IRON, GREEN, 0.1)
    for side in (-1, 1):
        x = X + side * (HALF - 0.03)
        for z in (CAB + 0.05, TAIL - 0.05):
            b.rod((x, 1.5, z), (x, 2.28, z), 0.045, IRON, GREEN, 10)
        b.rod((x, 1.56, CAB), (x, 1.56, TAIL), 0.03, BRASS, GOLD, 8)
    # Front plate with its two round windows
    b.chamfered((X - HALF, 1.5, CAB), (X + HALF, 2.28, CAB + 0.08), IRON, GREEN, 0.02)
    for side in (-0.4, 0.4):
        b.cylinder((X + side, 1.98, CAB - 0.012), (0, 0, 1), 0.012, 0.13, WINDOW, "#FFC46A", 24)
        b.ring((X + side, 1.98, CAB - 0.02), (0, 0, 1), 0.14, 0.035, BRASS, GOLD, 24)


def roof(b):
    points = [(X - (HALF + 0.08) * math.cos(math.pi * i / 10), 2.28 + 0.2 * math.sin(math.pi * i / 10))
              for i in range(11)]
    z0, z1 = CAB - 0.14, TAIL + 0.1
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        b.face(((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)), (0, 1, 0), IRON, BLACK)
        b.face(((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)), (0, -1, 0), PLANKS, DARK_WOOD)
    for z in (z0, z1):
        b.curve([(x, y, z) for x, y in points], 0.03, BRASS, GOLD, 8)
    for x, y in (points[0], points[-1]):
        b.rod((x, y, z0), (x, y, z1), 0.035, BRASS, GOLD, 8)


def cab(b):
    tanks(b)
    walls(b)
    roof(b)
