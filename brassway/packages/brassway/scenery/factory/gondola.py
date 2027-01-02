"""The wooden hull of the gondola under construction, on its trestles, with a ladder."""
import math

from ...render.geometry import BRASS, PLANKS
from ..palette import DARK_WOOD, GOLD

X, START, END = 8.9, 9.9, 15.9     # south of the track that enters the hall
WOOD = "#B07F44"
RIBS = 14


def point(t, u):
    """`t` from bow to stern, `u` from the port gunwale (-1) to the starboard one (1)."""
    half = 0.78 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.6
    top = 1.75 + 0.35 * (2 * t - 1) ** 4
    keel = 0.95 + 0.55 * (2 * t - 1) ** 4
    a = u * math.pi / 2
    return X + half * math.sin(a), top - (top - keel) * math.cos(a), START + (END - START) * t


def line(b, points, radius, color=WOOD):
    for p, q in zip(points, points[1:]):
        b.rod(p, q, radius, PLANKS, color, 6)


def gondola(b):
    for i in range(RIBS + 1):
        line(b, [point(i / RIBS, -1 + k / 5) for k in range(11)], 0.032)
    for u, radius, color in ((-1, 0.07, DARK_WOOD), (1, 0.07, DARK_WOOD), (-0.62, 0.03, WOOD), (0.62, 0.03, WOOD),
                             (-0.3, 0.025, WOOD), (0.3, 0.025, WOOD), (0, 0.075, DARK_WOOD)):
        line(b, [point(i / 20, u) for i in range(21)], radius, color)
    for t in (0, 1):
        b.ball(point(t, 0), 0.11, BRASS, GOLD, 10)
    for t in (0.22, 0.78):
        x, y, z = point(t, 0)
        b.chamfered((X - 0.75, y - 0.18, z - 0.1), (X + 0.75, y - 0.04, z + 0.1), PLANKS, DARK_WOOD, 0.04)
        for side in (-1, 1):
            b.rod((X + side * 0.85, 0, z), (X + side * 0.45, y - 0.12, z), 0.065, PLANKS, DARK_WOOD, 8)
    for dz in (-0.22, 0.22):                        # ladder against the hull
        b.rod((6.85, 0, 12.6 + dz), (8.05, 2.35, 12.6 + dz), 0.035, PLANKS, WOOD, 8)
    for i in range(1, 9):
        s = i / 9
        b.rod((6.85 + 1.2 * s, 2.35 * s, 12.38), (6.85 + 1.2 * s, 2.35 * s, 12.82), 0.022, PLANKS, WOOD, 6)
