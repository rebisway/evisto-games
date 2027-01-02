"""The two-faced station clock on its bracket, over the platform edge."""
import math

from ...render.geometry import BRASS, IRON, PAINT
from ..palette import DARK, GOLD

X, Y, Z = -4.05, 3.05, 14.6
INK = "#1C1A18"


def face(b, way):
    """One dial, looking south (way = -1) or north."""
    z = Z + way * 0.115
    b.cylinder((X, Y, z - 0.006), (0, 0, 1), 0.012, 0.36, PAINT, "#F3E8CE", 40)
    z += way * 0.012
    for i in range(60):
        a = math.tau * i / 60
        long = i % 5 == 0
        inner = 0.27 if long else 0.31
        b.rod((X + inner * math.sin(a), Y + inner * math.cos(a), z), (X + 0.33 * math.sin(a), Y + 0.33 * math.cos(a), z),
              0.01 if long else 0.004, PAINT, INK, 5)
    b.rod((X, Y, z), (X - way * 0.14, Y + 0.12, z), 0.016, PAINT, INK, 6)       # ten past ten
    b.rod((X, Y, z), (X + way * 0.24, Y + 0.14, z), 0.01, PAINT, INK, 6)
    b.ball((X, Y, z), 0.03, BRASS, GOLD, 8)
    b.ring((X, Y, Z + way * 0.13), (0, 0, 1), 0.39, 0.06, BRASS, GOLD, 40)


def clock(b):
    b.cylinder((X, Y, Z - 0.11), (0, 0, 1), 0.22, 0.4, IRON, DARK, 40)
    for way in (-1, 1):
        face(b, way)
    b.lathe((X, Y + 0.4, Z), (0, 1, 0), ((0, 0.14), (0.08, 0.07), (0.14, 0.1), (0.3, 0.)), BRASS, GOLD, 14)
    b.ball((X, Y - 0.48, Z), 0.07, BRASS, GOLD, 10)
    # Arm coming out from the edge of the canopy
    b.curve([(-4.45, 3.82, Z), (X, 3.72, Z), (X, Y + 0.4, Z)], 0.035, IRON, DARK)
    b.curve([(-4.45, 3.3, Z), (-4.3, 3.5, Z), (-4.18, 3.72, Z)], 0.025, IRON, DARK)
