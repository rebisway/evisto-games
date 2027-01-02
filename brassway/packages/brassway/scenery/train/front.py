"""Buffer beam, buffers, cowcatcher, lamps and footplate."""
from ...render.geometry import BRASS, IRON
from ..lanterns import lantern
from ..palette import DARK, GOLD
from .sizes import NORTH, RED, TAIL, X


def front(b):
    b.chamfered((X - 0.58, 0.52, 16.), (X + 0.58, 0.68, TAIL), IRON, DARK, 0.04)
    b.chamfered((X - 0.64, 0.44, 15.84), (X + 0.64, 0.72, 16.04), IRON, RED, 0.05)
    for side in (-0.44, 0.44):
        b.lathe((X + side, 0.58, 15.62), NORTH, ((0, 0.), (0.02, 0.12), (0.06, 0.12), (0.07, 0.05), (0.24, 0.05),
                                                (0.24, 0.08)), IRON, DARK, 18)
        lantern(b, X + side, 0.94, 15.94, 0.6)
    for i in range(9):
        u = -0.52 + 1.04 * i / 8
        b.curve([(X + u, 0.44, 15.86), (X + u * 1.08, 0.24, 15.62), (X + u * 1.16, 0.09, 15.52)], 0.018, IRON, DARK, 6)
    b.rod((X - 0.62, 0.09, 15.52), (X + 0.62, 0.09, 15.52), 0.03, BRASS, GOLD, 8)
