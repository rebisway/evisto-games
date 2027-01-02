"""Platform edge, benches, luggage, bollards and their chain."""
import math

from ...render.geometry import ASHLAR, BRASS, IRON, PLANKS
from ..lanterns import street_lamp
from ..palette import DARK, GOLD, WOOD
from .sizes import UP


def bench(b, z):
    for i in range(4):
        b.rod((-7.7 + 0.13 * i, 0.72, z - 0.9), (-7.7 + 0.13 * i, 0.72, z + 0.9), 0.045, PLANKS, WOOD, 8)
    for i in range(3):
        x = -7.8 - 0.03 * i
        b.rod((x, 0.94 + 0.14 * i, z - 0.9), (x, 0.94 + 0.14 * i, z + 0.9), 0.04, PLANKS, WOOD, 8)
    for end in (-0.85, 0.85):
        b.curve([(-7.86, 0.25, z + end), (-7.76, 0.7, z + end), (-7.85, 1.3, z + end)], 0.035, IRON, DARK)
        b.curve([(-7.25, 0.25, z + end), (-7.35, 0.7, z + end), (-7.25, 0.92, z + end), (-7.5, 0.98, z + end),
                 (-7.76, 0.9, z + end)], 0.03, IRON, DARK)


def trunk(b, x, y, z, w, h):
    b.chamfered((x - w / 2, y, z - w / 3), (x + w / 2, y + h, z + w / 3), PLANKS, "#6E4226", 0.07)
    for side in (-w / 3, w / 3):
        b.chamfered((x + side - 0.03, y, z - w / 3 - 0.012), (x + side + 0.03, y + h + 0.012, z + w / 3 + 0.012),
                    BRASS, "#8C6A34", 0.01)


def furniture(b):
    b.chamfered((-5.08, 0.16, 4), (-4.94, 0.28, 26), ASHLAR, "#C3B59B", 0.035)
    for z in (11.5, 20.5):
        bench(b, z)
    for spot in ((-7.5, 0.25, 5., 0.8, 0.45), (-7.45, 0.7, 5.05, 0.6, 0.35), (-6.5, 0.25, 4.6, 0.55, 0.4)):
        trunk(b, *spot)
    for z in (1.2, 3., 4.8):
        b.lathe((-4.7, 0, z), UP, ((0, 0.13), (0.1, 0.09), (0.85, 0.075), (0.9, 0.1), (0.94, 0.)), IRON, DARK, 14)
        b.ball((-4.7, 1.01, z), 0.1, BRASS, GOLD, 12)
        if z < 4.8:
            b.curve([(-4.7, 0.82 - 0.22 * math.sin(math.pi * i / 8), z + 0.225 * i) for i in range(9)],
                    0.022, IRON, DARK, 6)
    street_lamp(b, -4.55, 3.6)
