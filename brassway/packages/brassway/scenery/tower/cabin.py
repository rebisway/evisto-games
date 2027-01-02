"""The shaft below the gallery: panelled back wall, lanterns and the striped feet of the gates."""
from ...render.geometry import BRASS, IRON, PAINT, PLANKS
from ..lanterns import lantern
from ..palette import BLUE, DARK, DARK_WOOD, GOLD
from .sizes import BACK, SIDE


def cabin(b):
    inner = SIDE - 0.25
    b.box((-inner, 0, BACK + 0.05), (inner, 4.15, BACK + 0.15), PLANKS, DARK_WOOD)
    for x in (-inner, -0.75, 0.75, inner):
        b.box((x - 0.06, 0, BACK - 0.02), (x + 0.06, 4.15, BACK + 0.06), IRON, DARK)
    for y in (1.2, 2.7, 4.0):
        b.box((-inner, y, BACK - 0.01), (inner, y + 0.1, BACK + 0.06), IRON, BLUE)
    for x in (-1.35, 1.35):
        b.beam((x, 4.2, 31.5), (x, 3.55, 31.5), 0.025, IRON, DARK)
        lantern(b, x, 3.35, 31.5)
    for x in (-SIDE, SIDE):
        lantern(b, x, 2.9, 27.75)
        b.beam((x, 3.2, 27.92), (x, 3.25, 27.75), 0.04, IRON, DARK)
    for x in (-2.07, 2.07):
        for i in range(7):
            b.box((x - 0.06, 0.17 * i, 27.84), (x + 0.06, 0.17 * (i + 1), 27.94), PAINT,
                  ("#E0AC2A", "#23282C")[i % 2])
        b.ball((x, 1.28, 27.89), 0.09, BRASS, GOLD, 10)
