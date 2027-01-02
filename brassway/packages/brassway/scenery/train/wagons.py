"""Open goods wagons: planked sides with iron straps, buffers, sacks and barrels."""
import math

from ...render.geometry import BRASS, CANVAS, IRON, PLANKS
from ..goods import barrel
from ..palette import DARK, GOLD
from .sizes import EAST, X

WOODS = ("#7C472B", "#8A5233")


def sides(b, start):
    end = start + 2.4
    for i in range(4):
        low = 0.6 + 0.16 * i
        for side in (-0.56, 0.56):
            b.chamfered((X + side - 0.035, low, start + 0.06), (X + side + 0.035, low + 0.15, end - 0.06),
                        PLANKS, WOODS[i % 2], 0.014)
        for z in (start + 0.08, end - 0.08):
            b.chamfered((X - 0.54, low, z - 0.035), (X + 0.54, low + 0.15, z + 0.035), PLANKS, WOODS[i % 2], 0.014)
    for side in (-0.61, 0.61):
        for z in (start + 0.15, start + 1.2, end - 0.15):
            b.rod((X + side, 0.52, z), (X + side, 1.28, z), 0.03, IRON, DARK, 8)
            for y in (0.68, 1.16):
                b.ball((X + side * 1.04, y, z), 0.022, BRASS, GOLD, 6)
        b.rod((X + side, 1.26, start + 0.06), (X + side, 1.26, end - 0.06), 0.028, IRON, DARK, 8)


def sack(b, x, z, turn):
    way = math.sin(turn), 0., math.cos(turn)
    b.lathe((x - way[0] * 0.26, 1.24, z - way[2] * 0.26), way,
            ((0, 0.), (0.06, 0.14), (0.2, 0.19), (0.38, 0.17), (0.48, 0.07), (0.52, 0.09), (0.55, 0.)),
            CANVAS, "#BFA778", 14)


def wagon(b, start):
    b.chamfered((X - 0.57, 0.46, start), (X + 0.57, 0.6, start + 2.4), IRON, DARK, 0.035)
    sides(b, start)
    for side in (-0.45, 0.45):
        for z in (start + 0.5, start + 1.9):
            b.wheel((X + side, 0.32, z), EAST, 0.2, IRON, DARK, 8)
            b.ring((X + side, 0.32, z), EAST, 0.23, 0.045, IRON, "#3B3F42", 24)
    b.rod((X, 0.52, start - 0.4), (X, 0.52, start), 0.035, IRON, DARK, 8)


def wagons(b):
    wagon(b, 20.1)
    for x, z, turn in ((-0.22, 20.6, 0.2), (0.24, 20.75, -0.3), (0., 21.15, 1.4), (-0.15, 21.75, -0.1)):
        sack(b, X + x, z, turn)
    wagon(b, 22.9)
    for z in (23.45, 24.2, 24.9):
        barrel(b, X, z, 0.6)
