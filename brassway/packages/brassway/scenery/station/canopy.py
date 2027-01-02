"""Glass canopy: curved ribs, glazing bars, pierced valance and finials."""
import math

from ...render.geometry import BRASS, GLASS, IRON, PLANKS
from ..palette import DARK, GOLD
from .sizes import EDGE, RIBS, WALL

FOOT, CROWN, SPRING = 3.9, 5.15, 4.55


def height(t):
    """Height of the roof, from the wall (0) to the front edge (1)."""
    return SPRING + (FOOT - SPRING) * t + (CROWN - SPRING) * 1.25 * math.sin(math.pi * t) ** 0.85


PROFILE = [(WALL + (EDGE - WALL) * i / 10, height(i / 10)) for i in range(11)]


def rib(b, z):
    b.curve([(x, y, z) for x, y in PROFILE], 0.05, IRON, DARK)
    b.rod((WALL, 3.85, z), (EDGE, 3.85, z), 0.035, IRON, DARK, 8)
    for x, y in PROFILE[1:-1:2]:
        b.rod((x, 3.85, z), (x, y, z), 0.018, IRON, DARK, 6)
    for (x, y), (x2, y2) in zip(PROFILE[1:-1:2], PROFILE[3::2]):
        b.ring(((x + x2) / 2, (3.85 + min(y, y2)) / 2, z), (0, 0, 1), 0.15, 0.022, IRON, DARK, 14)


def valance(b):
    """The scalloped boards hanging from the front edge."""
    z = RIBS[0]
    while z < RIBS[-1] - 0.1:
        b.chamfered((EDGE - 0.02, 3.62, z + 0.02), (EDGE + 0.04, 3.86, z + 0.2), PLANKS, "#2F5560", 0.015)
        b.cylinder((EDGE - 0.02, 3.62, z + 0.11), (1, 0, 0), 0.06, 0.09, PLANKS, "#2F5560", 12)
        b.ball((EDGE + 0.05, 3.57, z + 0.11), 0.028, BRASS, GOLD, 6)
        z += 0.22


def canopy(b):
    for z in RIBS:
        rib(b, z)
        b.lathe((EDGE, 3.95, z), (0, 1, 0), ((0, 0.07), (0.08, 0.04), (0.2, 0.06), (0.42, 0.)), BRASS, GOLD, 10)
    first, last = RIBS[0], RIBS[-1]
    for x, y in PROFILE[::2]:
        b.rod((x, y, first), (x, y, last), 0.028, IRON, DARK, 6)
    for z0, z1 in zip(RIBS, RIBS[1:]):              # two glazing bars in every bay
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            b.curve([(x, y + 0.02, z) for x, y in PROFILE], 0.014, IRON, DARK, 5)
    for (x0, y0), (x1, y1) in zip(PROFILE, PROFILE[1:]):
        b.quad(((x0, y0 + 0.04, first), (x0, y0 + 0.04, last), (x1, y1 + 0.04, last), (x1, y1 + 0.04, first)),
               GLASS, "#9DBBC280")
    b.chamfered((EDGE - 0.08, 3.84, first), (EDGE + 0.06, 3.98, last), IRON, DARK, 0.04)
    b.rod((EDGE + 0.07, 3.91, first), (EDGE + 0.07, 3.91, last), 0.022, BRASS, GOLD, 8)
    valance(b)
