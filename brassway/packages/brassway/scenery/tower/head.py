"""Lattice, top frame, the great winding wheel and its chains."""
from ...render.geometry import BRASS, IRON
from ..fine import fine
from ..palette import BLUE, DARK, GOLD
from .sizes import BACK, FRONT, SIDE, TOP

WHEEL = (0., TOP + 1.05, FRONT - 0.05)


def cross(b, a, c, d, e):
    """An X of flat bars between two columns, with its plate in the middle."""
    b.beam(a, e, 0.11, IRON, BLUE)
    b.beam(c, d, 0.11, IRON, BLUE)
    middle = tuple((p + q) / 2 for p, q in zip(a, e))
    b.ball(middle, 0.12, BRASS, "#8D7440", 8)


@fine
def chain(b, x, z, low, high):
    y, turned = high, False
    while y > low:
        axis = (1, 0, 0) if turned else (0, 0, 1)
        b.ring((x, y, z), axis, 0.05, 0.016, IRON, "#1B1E21", 8)
        y, turned = y - 0.08, not turned


def wheel(b):
    x, y, z = WHEEL
    b.ring(WHEEL, (0, 0, 1), 1.15, 0.17, BRASS, GOLD, 40)
    b.ring((x, y, z - 0.06), (0, 0, 1), 0.98, 0.07, BRASS, "#8D7440", 40)
    b.wheel(WHEEL, (0, 0, 1), 0.95, BRASS, GOLD, 8)
    b.cylinder((x, y, z - 0.28), (0, 0, 1), 0.5, 0.2, BRASS, GOLD, 16)
    b.cylinder((x, y, z - 0.34), (0, 0, 1), 0.1, 0.09, IRON, DARK, 12)
    for side in (-1, 1):                    # cheeks carrying the axle
        b.path([(side * 0.9, TOP, z + 0.18), (side * 0.18, y, z + 0.18)], 0.18, IRON, BLUE)


def head(b):
    for y in (6.8, 8.15, TOP - 0.08):
        for z in (FRONT, BACK):
            b.chamfered((-SIDE, y - 0.12, z - 0.12), (SIDE, y + 0.12, z + 0.12), IRON, DARK, 0.06)
            b.rod((-SIDE, y + 0.15, z - 0.12), (SIDE, y + 0.15, z - 0.12), 0.025, BRASS, GOLD, 8)
        for x in (-SIDE, SIDE):
            b.chamfered((x - 0.1, y - 0.1, FRONT), (x + 0.1, y + 0.1, BACK), IRON, DARK, 0.05)
    for low, high in ((6.92, 8.03), (8.27, TOP - 0.2)):
        for x0, x1 in ((-SIDE, -0.8), (0.8, SIDE)):         # the middle of the front shows the chains
            cross(b, (x0, low, FRONT), (x0, high, FRONT), (x1, low, FRONT), (x1, high, FRONT))
            b.beam((x1 if x0 < 0 else x0, low, FRONT), (x1 if x0 < 0 else x0, high, FRONT), 0.13, IRON, DARK)
        cross(b, (-SIDE, low, BACK), (-SIDE, high, BACK), (SIDE, low, BACK), (SIDE, high, BACK))
    for x in (-SIDE, SIDE):
        for low, high in ((2.0, 3.8), (4.85, 6.7), (6.92, 8.03), (8.27, TOP - 0.2)):
            cross(b, (x, low, FRONT), (x, high, FRONT), (x, low, BACK), (x, high, BACK))
    for z in (FRONT - 0.2, BACK + 0.2):                     # rail around the top
        b.rod((-SIDE - 0.2, TOP + 0.75, z), (SIDE + 0.2, TOP + 0.75, z), 0.035, BRASS, GOLD, 8)
        for i in range(17):
            x = -SIDE - 0.2 + i * (2 * SIDE + 0.4) / 16
            b.rod((x, TOP, z), (x, TOP + 0.75, z), 0.018, BRASS, GOLD, 6)
    wheel(b)
    for x in (-1.15, -0.95, 0.95, 1.15):
        chain(b, x, FRONT - 0.05, 4.6, TOP + 1.0)
