"""Lattice, top frame and the bearings of the moving wheels."""
from ...render.geometry import BRASS, IRON
from ..palette import BLUE, DARK, GOLD
from .sizes import BACK, FRONT, SIDE, TOP

def cross(b, a, c, d, e):
    """An X of flat bars between two columns, with its plate in the middle."""
    b.beam(a, e, 0.11, IRON, BLUE)
    b.beam(c, d, 0.11, IRON, BLUE)
    middle = tuple((p + q) / 2 for p, q in zip(a, e))
    b.ball(middle, 0.12, BRASS, "#8D7440", 8)


def bearings(b):
    """The cheeks carrying the axle of the winding wheel, and the beam of the cable sheaves."""
    x, y = 0., TOP + 1.05
    for side in (-1, 1):
        b.path([(x + side * 0.9, TOP, 27.96), (side * 0.18, y, 27.96)], 0.14, IRON, BLUE)
        b.path([(side * 0.9, TOP, 27.96), (side * 0.9, TOP - 0.1, FRONT)], 0.14, IRON, BLUE)
    b.chamfered((-SIDE, TOP - 0.16, 30.9), (SIDE, TOP, 31.14), IRON, DARK, 0.05)
    for x in (-1.95, 1.95):
        b.beam((x, TOP - 0.1, 30.88), (x, TOP - 0.4, 30.76), 0.07, IRON, DARK)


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
    bearings(b)
