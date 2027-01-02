"""Name boards of the station."""
from ...render.geometry import BRASS, IRON
from ..palette import DARK, GOLD
from ..signs import sign

NORTH, EAST, SOUTH = (0., 0., 1.), (1., 0., 0.), (0., 0., -1.)
NAME = "GARE DU CANAL"


def signboards(b):
    sign(b, NAME, (-4.38, 3.35, 9.), NORTH, EAST, 3.9, 0.56)
    sign(b, NAME, (-6.3, 3.3, 5.9), EAST, SOUTH, 3.4, 0.5)
    sign(b, NAME, (-6.2, 3.22, 13.4), EAST, SOUTH, 2.9, 0.44)        # faces the yard entrance
    for x in (-7.5, -4.9):
        b.rod((x, 3.44, 13.4), (x, 3.85, 13.4), 0.014, IRON, DARK, 6)
        b.ball((x, 3.46, 13.4), 0.05, BRASS, GOLD, 8)
