"""Copper pipes climbing the left column, with flanges and elbows."""
from ...render.geometry import BRASS, IRON
from ..palette import COPPER, DARK, GOLD

UP = (0., 1., 0.)


def flange(b, x, y, z, radius):
    b.cylinder((x, y - 0.05, z), UP, 0.1, radius * 1.45, BRASS, GOLD, 14)


def pipe(b, points, radius):
    """Round pipe through `points`, a ball at every bend."""
    for a, c in zip(points, points[1:]):
        way = tuple(q - p for p, q in zip(a, c))
        length = sum(w * w for w in way) ** 0.5
        b.cylinder(a, way, length, radius, BRASS, COPPER, 14)
    for x, y, z in points[1:-1]:
        b.ball((x, y, z), radius * 1.25, BRASS, COPPER, 12)


def pipes(b):
    z = 27.9
    pipe(b, [(-2.85, 0, z), (-2.85, 3.5, z), (-3.25, 3.9, z), (-3.25, 8.5, z), (-2.75, 9.0, z), (-2.75, 10.1, z)],
         0.17)
    for x, y in ((-2.85, 0.3), (-2.85, 1.8), (-2.85, 3.3), (-3.25, 4.3), (-3.25, 6.2), (-3.25, 8.1), (-2.75, 9.9)):
        flange(b, x, y, z, 0.17)
        b.beam((x, y, z), (-2.4, y, 28.15), 0.06, IRON, DARK)
    pipe(b, [(-3.1, 0, 28.5), (-3.1, 5.6, 28.5), (-2.6, 6.1, 28.5)], 0.09)
    for y in (0.4, 2.6, 4.8):
        flange(b, -3.1, y, 28.5, 0.09)
