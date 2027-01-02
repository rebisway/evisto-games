"""Riveted boiler with brass bands, smokebox door, chimney, domes and handrails."""
import math

from ...render.geometry import BRASS, IRON
from ..palette import GOLD
from .sizes import AXIS, BLACK, CAB, GREEN, NORTH, UP, X

R = 0.52
BANDS = (16.75, 17.45, 18.15)


def rivets(b, z, radius):
    for i in range(28):
        a = math.tau * i / 28
        b.ball((X + radius * math.cos(a), AXIS + radius * math.sin(a), z), 0.018, BRASS, GOLD, 6)


def smokebox(b):
    b.cylinder((X, AXIS, 16.2), NORTH, 0.5, R + 0.02, IRON, BLACK, 32)
    b.lathe((X, AXIS, 16.08), NORTH, ((0, 0.), (0.015, 0.22), (0.05, 0.4), (0.12, 0.45), (0.12, 0.)), IRON, BLACK, 32)
    b.ring((X, AXIS, 16.19), NORTH, R - 0.02, 0.07, IRON, BLACK, 32)
    b.ring((X, AXIS, 16.09), NORTH, 0.34, 0.025, BRASS, GOLD, 32)
    for y in (AXIS - 0.15, AXIS + 0.15):            # hinge straps
        b.rod((X - 0.42, y, 16.08), (X + 0.18, y, 16.08), 0.018, BRASS, GOLD, 6)
    b.ring((X, AXIS, 16.05), NORTH, 0.09, 0.018, BRASS, GOLD, 16)
    b.ball((X, AXIS, 16.06), 0.04, BRASS, GOLD, 8)
    rivets(b, 16.62, R + 0.02)


def domes(b):
    b.lathe((X, AXIS + R - 0.06, 16.48), UP, ((0, 0.19), (0.1, 0.12), (0.5, 0.11), (0.62, 0.2), (0.74, 0.21),
                                             (0.74, 0.15), (0.7, 0.)), IRON, BLACK, 24)
    b.ring((X, AXIS + R + 0.66, 16.48), UP, 0.2, 0.03, BRASS, GOLD, 24)
    b.lathe((X, AXIS + R - 0.07, 17.4), UP, ((0, 0.24), (0.09, 0.19), (0.24, 0.18), (0.34, 0.12), (0.4, 0.)),
            BRASS, GOLD, 24)
    b.lathe((X, AXIS + R - 0.05, 17.95), UP, ((0, 0.11), (0.08, 0.06), (0.16, 0.07), (0.22, 0.)), BRASS, GOLD, 16)


def boiler(b):
    b.cylinder((X, AXIS, 16.7), NORTH, CAB - 16.7, R, IRON, GREEN, 32)
    for z in BANDS:
        b.ring((X, AXIS, z), NORTH, R + 0.01, 0.06, BRASS, GOLD, 32)
        rivets(b, z + 0.09, R)
    smokebox(b)
    domes(b)
    for side in (-1, 1):                            # handrails on their knobs
        x, y = X + side * (R + 0.08), AXIS + 0.2
        b.rod((x, y, 16.35), (x, y, CAB), 0.018, BRASS, GOLD, 8)
        for z in (16.4, 17.1, 17.8):
            b.rod((x, y, z), (X + side * R * 0.9, y - 0.04, z), 0.016, BRASS, GOLD, 6)
