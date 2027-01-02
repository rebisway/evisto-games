"""The gable with its sign, round windows and gear medallion."""
import math

from ...render.geometry import ASHLAR, BRASS, BRICK, IRON, WINDOW
from ..palette import DARK, GOLD, PALE_STONE, RED_BRICK
from .nameplate import nameplate
from .sizes import EAVES, FRONT, MIDDLE

Z0, Z1, SHOULDER, PEAK = 11.0, 23.0, 7.7, 10.4


def coping(b):
    for z in (Z0, Z1):
        start, end = (FRONT - 0.05, SHOULDER, z), (FRONT - 0.05, PEAK, MIDDLE)
        b.rod(start, end, 0.17, ASHLAR, PALE_STONE, 10)
        b.rod((FRONT - 0.22, SHOULDER - 0.16, z), (FRONT - 0.22, PEAK - 0.2, MIDDLE), 0.045, BRASS, GOLD, 8)
        b.chamfered((FRONT - 0.28, EAVES, z - 0.34), (FRONT + 0.1, SHOULDER + 0.2, z + 0.34), ASHLAR, PALE_STONE, 0.08)
        b.ball((FRONT - 0.1, SHOULDER + 0.48, z), 0.25, ASHLAR, "#C4B498", 12)


def oculus(b, z, y, radius):
    turn = [math.tau * i / 24 for i in range(25)]
    for a, c in zip(turn, turn[1:]):
        rim = [(FRONT - 0.03, y + radius * math.sin(t), z + radius * math.cos(t)) for t in (a, c)]
        b.face(((FRONT - 0.03, y, z), rim[0], rim[1], rim[1]), (-1, 0, 0), WINDOW, "#FFC46A")
    b.ring((FRONT - 0.08, y, z), (1, 0, 0), radius * 1.08, 0.14, ASHLAR, PALE_STONE, 28)
    for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4):
        d = radius * math.sin(a), radius * math.cos(a)
        b.rod((FRONT - 0.07, y - d[0], z - d[1]), (FRONT - 0.07, y + d[0], z + d[1]), 0.022, IRON, DARK, 6)


def medallion(b, y):
    x = FRONT - 0.16
    b.cylinder((x, y, MIDDLE), (1, 0, 0), 0.14, 0.82, IRON, "#1E3038", 32)
    b.ring((x - 0.02, y, MIDDLE), (1, 0, 0), 0.82, 0.09, BRASS, GOLD, 32)
    b.wheel((x - 0.06, y, MIDDLE), (1, 0, 0), 0.46, BRASS, GOLD, 6)
    for i in range(14):                             # teeth
        a = math.tau * i / 14
        d = math.sin(a), math.cos(a)
        b.rod((x - 0.06, y + 0.46 * d[0], MIDDLE + 0.46 * d[1]), (x - 0.06, y + 0.64 * d[0], MIDDLE + 0.64 * d[1]),
              0.055, BRASS, GOLD, 8)


def gable(b):
    b.slab([(Z0, EAVES), (Z1, EAVES), (Z1, SHOULDER), (MIDDLE, PEAK), (Z0, SHOULDER)], FRONT, FRONT + 0.4,
           BRICK, RED_BRICK)
    coping(b)
    nameplate(b, "FABRIQUE DE DIRIGEABLES")
    medallion(b, 8.75)
    for z in (13.9, 20.1):
        oculus(b, z, 8.0, 0.5)
