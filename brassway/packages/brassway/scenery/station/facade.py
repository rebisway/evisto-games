"""Pilasters, cornices and arched windows of the front wall."""
from ...render.geometry import ASHLAR, BRASS
from ..palette import GOLD, PALE_STONE
from ..windows import arched_window
from .sizes import WALL

NORTH, EAST = (0., 0., 1.), (1., 0., 0.)
LIGHT = "#C4B498"


def pilaster(b, z):
    b.chamfered((WALL, 0.25, z - 0.26), (WALL + 0.2, 0.75, z + 0.26), ASHLAR, "#8E8270", 0.05)
    b.chamfered((WALL, 0.75, z - 0.18), (WALL + 0.13, 5.1, z + 0.18), ASHLAR, PALE_STONE, 0.05)
    for y, out in ((3.15, 0.2), (5.0, 0.24)):
        b.chamfered((WALL, y, z - out - 0.04), (WALL + out, y + 0.18, z + out + 0.04), ASHLAR, LIGHT, 0.05)
        b.ball((WALL + out, y + 0.09, z), 0.06, BRASS, GOLD, 8)


def facade(b):
    for i in range(8):
        pilaster(b, 6.15 + 2.55 * i)
    for y, deep in ((3.35, 0.12), (5.25, 0.26)):
        b.chamfered((WALL - 0.05, y, 6), (WALL + deep, y + 0.22, 24), ASHLAR, PALE_STONE, 0.07)
    for i in range(50):                             # dentils under the roof
        z = 6.1 + 0.36 * i
        b.chamfered((WALL, 5.1, z), (WALL + 0.14, 5.25, z + 0.17), ASHLAR, LIGHT, 0.03)
    for z in (7.4, 10, 12.6, 17.7, 20.3, 22.8):
        arched_window(b, (WALL + 0.02, 0.95, z), NORTH, EAST, 1.3, 2.2)
        arched_window(b, (WALL + 0.02, 3.75, z), NORTH, EAST, 0.85, 1.35)
    arched_window(b, (WALL + 0.06, 0.27, 15.), NORTH, EAST, 1.7, 2.9)
    b.ring((WALL + 0.14, 4.6, 15.), EAST, 0.5, 0.1, BRASS, GOLD, 24)
