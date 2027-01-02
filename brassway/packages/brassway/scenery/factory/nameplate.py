"""The sign of the factory: a dark plate with notched ends, framed in brass."""
from ...render.geometry import BRASS, IRON
from ..lettering import write
from ..palette import GOLD
from .sizes import FRONT, MIDDLE

LOW, HIGH, HALF = 6.5, 7.45, 4.4


def nameplate(b, text):
    middle = (LOW + HIGH) / 2
    z0, z1 = MIDDLE - HALF, MIDDLE + HALF
    outline = [(z0 + 0.35, LOW), (z1 - 0.35, LOW), (z1 - 0.28, LOW + 0.2), (z1, middle - 0.12), (z1, middle + 0.12),
               (z1 - 0.28, HIGH - 0.2), (z1 - 0.35, HIGH), (z0 + 0.35, HIGH), (z0 + 0.28, HIGH - 0.2),
               (z0, middle + 0.12), (z0, middle - 0.12), (z0 + 0.28, LOW + 0.2)]
    b.slab(outline, FRONT - 0.34, FRONT - 0.02, IRON, "#1E3038")
    points = [(FRONT - 0.36, y, z) for z, y in outline]
    for p, q in zip(points, points[1:] + points[:1]):
        b.rod(p, q, 0.05, BRASS, GOLD, 10)
    for p in points:
        b.ball(p, 0.065, BRASS, GOLD, 8)
    write(b, text, (FRONT - 0.38, middle, MIDDLE), (0., 0., -1.), 0.39, BRASS, "#EFCB77", 0.13)
