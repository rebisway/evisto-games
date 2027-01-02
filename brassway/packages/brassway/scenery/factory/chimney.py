"""Cap and bands of the chimney."""
from ...render.geometry import BRASS, IRON
from ..palette import COPPER, DARK, GOLD

UP = (0, 1, 0)


def chimney(b):
    b.lathe((10.6, 6.3, 24.6), UP, ((4.6, 0.55), (4.75, 0.82), (4.95, 0.62), (5.6, 0.55), (5.75, 0.72), (5.9, 0.68),
                                    (5.9, 0.4)), BRASS, COPPER, 24)
    for y in (7.6, 9.0, 10.4):
        b.ring((10.6, y, 24.6), UP, 0.86, 0.09, IRON, DARK, 24)
        b.ring((10.6, y + 0.08, 24.6), UP, 0.88, 0.025, BRASS, GOLD, 24)
