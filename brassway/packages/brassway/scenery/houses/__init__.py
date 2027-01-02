"""The houses behind the walls: framed windows, cornices, curved roofs with dormers and chimney pots."""
import math
from random import Random

from .body import body
from .front import front
from .roof import roof

NORTH, SOUTH, EAST, WEST = (0., 1.), (0., -1.), (1., 0.), (-1., 0.)
WIDE, DEEP = 5.4, 4.


def rows(random):
    """(x, z), along and out of every house."""
    for x in range(-27, 30, 6):
        yield (x, 44.5 + random.random() * 5), EAST, SOUTH
    for z in range(-3, 44, 6):
        yield (-16.5 - random.random() * 2, z), NORTH, EAST
        yield (16.5 + random.random() * 2, z), NORTH, WEST
    for x in range(-24, 27, 6):
        yield (x, -11.), EAST, NORTH


def houses(b):
    random = Random(7)
    for middle, along, out in rows(random):
        high = 7.5 + random.random() * 5.5
        colour = random.choice(("#9A5A42", "#A8906E", "#8A4C3A", "#B09A7C"))
        facing = body(b, middle, along, out, high, colour)
        front(b, facing, high, random)
        roof(b, middle, along, out, high, facing, random)
