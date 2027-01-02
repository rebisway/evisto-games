"""Curved slate roof with its ridge, dormers and chimneys."""
import math

from ...render.geometry import ASHLAR, BRASS, BRICK, SLATE, WINDOW
from ..palette import GOLD, PALE_STONE

# (inset from the walls, rise) of the successive courses: a swelling mansard
PROFILE = ((-0.08, 0.12), (0.12, 0.65), (0.36, 1.1), (0.7, 1.45), (1.15, 1.7), (1.7, 1.85))
SLATES = "#444C5C"


def dormer(b, f, u, v):
    f.panel(b, ((u - 0.3, v), (u + 0.3, v), (u + 0.3, v + 0.65), (u - 0.3, v + 0.65)), WINDOW, "#FFC46A", 0.0)
    for side in (-0.36, 0.36):
        f.block(b, u + side - 0.08, u + side + 0.08, v - 0.05, v + 0.68, -0.6, 0.06, ASHLAR, PALE_STONE, 0)
    f.band(b, u, v + 0.66, 0.24, 0.24, ASHLAR, "#C4B498", 0.06, 6)
    f.block(b, u - 0.52, u + 0.52, v - 0.16, v - 0.04, -0.4, 0.12, ASHLAR, PALE_STONE, 0)
    b.rod(f.at(u, v + 1.12, 0.05), f.at(u, v + 1.12, -0.9), 0.1, SLATE, SLATES, 5)
    b.ball(f.at(u, v + 1.24, 0.06), 0.07, BRASS, GOLD, 6)


def chimney(b, x, y, z, pots):
    b.chamfered((x - 0.3, y, z - 0.2), (x + 0.3, y + 1.7, z + 0.2), BRICK, "#8B4A36", 0.04)
    b.chamfered((x - 0.38, y + 1.7, z - 0.27), (x + 0.38, y + 1.86, z + 0.27), ASHLAR, PALE_STONE, 0.05)
    for i in range(pots):
        b.lathe((x - 0.2 + 0.4 * i / max(1, pots - 1), y + 1.86, z), (0, 1, 0),
                ((0, 0.09), (0.28, 0.07), (0.3, 0.1), (0.36, 0.085), (0.36, 0.)), BRICK, "#B4684C", 6)


def roof(b, middle, along, out, high, facing, random):
    x, z = middle
    dx, dz = (5.4, 4.) if along[0] else (4., 5.4)

    def ring(inset, rise):
        w, d = dx / 2 - inset, dz / 2 - inset
        return [(x + i * w, high + rise, z + k * d) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    rings = [ring(*step) for step in PROFILE]
    for low, upper in zip(rings, rings[1:]):
        b.solid(low + upper, SLATE, SLATES)
        for corner, above in zip(low, upper):       # rolled lead on the hips
            b.rod(corner, above, 0.06, SLATE, "#6A727C", 4)
    crest = rings[-1]
    for a, c in zip(crest, crest[1:] + crest[:1]):
        b.rod(a, c, 0.05, BRASS, "#8D7440", 4)
    for corner in crest:
        b.lathe(corner, (0, 1, 0), ((0, 0.08), (0.18, 0.03), (0.3, 0.07), (0.55, 0.)), BRASS, GOLD, 5)
    for u in (1.5, 3.9):
        dormer(b, facing, u, high + 0.35)
    for side in (-1.5, 1.5):
        chimney(b, x + along[0] * side, high + 1.3, z + along[1] * side, random.choice((2, 3)))
