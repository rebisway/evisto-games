"""The two iron leaves, folded back against the wall, their heads following the arch."""
import math

from ...render.geometry import BRASS, IRON
from ..palette import BLUE, DARK, GOLD
from .sizes import FRONT, HALF, MIDDLE, RISE, SPRING

FACE = FRONT - 0.15


def head(u):
    """Height of a leaf at `u` from its hinge: the quarter of the arch it closes."""
    return SPRING + RISE * math.sin(math.acos(max(0., 1. - u / HALF)))


def leaf(b, hinge, way):
    at = lambda u, y, x=FACE: (x, y, hinge + way * u)
    curve = [(hinge + way * HALF * i / 10, head(HALF * i / 10)) for i in range(11)]
    for (z0, y0), (z1, y1) in zip(curve, curve[1:]):
        b.slab([(z0, 0.06), (z1, 0.06), (z1, y1), (z0, y0)], FACE, FRONT - 0.01, IRON, BLUE)
    frame = [at(0.06, 0.12)] + [at(max(0.06, z), y - 0.08) for z, y in ((way * (p - hinge), q) for p, q in curve)]
    frame += [at(HALF - 0.06, head(HALF) - 0.08), at(HALF - 0.06, 0.12), at(0.06, 0.12)]
    for p, q in zip(frame, frame[1:]):
        b.rod(p, q, 0.075, IRON, DARK, 8)
    for y in (1.35, 2.7):
        b.rod(at(0.06, y), at(HALF - 0.06, y), 0.065, IRON, DARK, 8)
    for low, high in ((0.12, 1.35), (1.35, 2.7), (2.7, 3.75)):
        b.rod(at(0.1, low), at(HALF - 0.1, high), 0.045, IRON, DARK, 8)
        for u, y in ((0.15, low + 0.1), (HALF - 0.15, low + 0.1), (0.15, high - 0.1), (HALF - 0.15, high - 0.1)):
            b.ball(at(u, y, FACE - 0.05), 0.07, BRASS, GOLD, 8)
    for y in (0.6, 2.0, 3.3):                       # hinges and their straps
        b.cylinder((FACE - 0.04, y - 0.18, hinge), (0, 1, 0), 0.36, 0.08, BRASS, GOLD, 12)
        b.rod(at(0.05, y), at(0.9, y), 0.04, BRASS, GOLD, 8)
    b.ring(at(HALF - 0.4, 1.9, FACE - 0.08), (1, 0, 0), 0.14, 0.04, BRASS, GOLD, 16)


def doors(b):
    leaf(b, MIDDLE - HALF, -1)
    leaf(b, MIDDLE + HALF, 1)
