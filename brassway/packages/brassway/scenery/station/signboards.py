"""Name boards of the station."""
from ...render.geometry import BRASS, IRON
from ..palette import DARK, GOLD
from ..signs import sign

NORTH, EAST, SOUTH = (0., 0., 1.), (1., 0., 0.), (0., 0., -1.)
NAME = "GARE DU CANAL"


def signboards(b):
    sign(b, NAME, (-4.38, 3.35, 9.), NORTH, EAST, 3.9, 0.56)
    sign(b, NAME, (-6.3, 3.3, 5.9), EAST, SOUTH, 3.4, 0.5)
    # Faces the reference view, hung from the tie rod of a rib and a bar which carries it past the edge
    sign(b, NAME, (-3.9, 3.2, 21.45), EAST, SOUTH, 2.8, 0.4)
    b.rod((-4.45, 3.85, 21.45), (-2.7, 3.85, 21.45), 0.03, IRON, DARK, 8)
    b.curve([(-4.45, 3.62, 21.45), (-4.1, 3.72, 21.45), (-3.85, 3.85, 21.45)], 0.022, IRON, DARK, 6)
    for x in (-5.1, -2.7):
        b.rod((x, 3.44, 21.45), (x, 3.85, 21.45), 0.014, IRON, DARK, 6)
        b.ball((x, 3.47, 21.45), 0.05, BRASS, GOLD, 8)
