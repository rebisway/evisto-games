"""Windows with stone surrounds, shutters, balconies and the drain pipe.

Only what shows above the walls of the district is drawn: nothing on the ground floor.
"""
import math

from ...render.geometry import ASHLAR, BRASS, IRON, PLANKS, WINDOW
from ..palette import DARK, GOLD, PALE_STONE

COLUMNS = (1.0, 2.7, 4.4)
HALF, HIGH = 0.42, 1.35
SHUTTERS = ("#2F5560", "#5A3A2A", "#4A5A3A")


def window(b, f, u, v, arched):
    straight = HIGH - (HALF if arched else 0.)
    f.panel(b, ((u - HALF, v), (u + HALF, v), (u + HALF, v + straight), (u - HALF, v + straight)), WINDOW, "#FFC46A", 0.02)
    if arched:
        for i in range(6):
            a, c = math.pi * i / 6, math.pi * (i + 1) / 6
            f.panel(b, ((u, v + straight), (u + HALF * math.cos(a), v + straight + HALF * math.sin(a)),
                        (u + HALF * math.cos(c), v + straight + HALF * math.sin(c)), (u, v + straight)),
                    WINDOW, "#FFC46A", 0.02)
        f.band(b, u, v + straight, HALF, 0.17, ASHLAR, PALE_STONE)
    else:
        f.block(b, u - HALF - 0.14, u + HALF + 0.14, v + HIGH, v + HIGH + 0.17, 0., 0.13, ASHLAR, PALE_STONE, 0)
    f.block(b, u - 0.08, u + 0.08, v + HIGH - 0.02, v + HIGH + 0.24, 0., 0.16, ASHLAR, "#C4B498", 0.03)    # keystone
    for side in (-HALF - 0.05, HALF + 0.05):
        f.block(b, u + side - 0.055, u + side + 0.055, v, v + straight, 0., 0.09, ASHLAR, PALE_STONE, 0)
    f.block(b, u - HALF - 0.17, u + HALF + 0.17, v - 0.13, v, 0., 0.17, ASHLAR, "#C4B498", 0.04)
    f.block(b, u - 0.022, u + 0.022, v, v + HIGH - 0.03, 0.02, 0.05, PLANKS, "#3A2A20", 0)
    for rise in (0.45, 0.9):
        f.block(b, u - HALF, u + HALF, v + rise - 0.018, v + rise + 0.018, 0.02, 0.045, PLANKS, "#3A2A20", 0)


def shutters(b, f, u, v, colour):
    for side in (-1, 1):
        a, c = sorted((u + side * (HALF + 0.12), u + side * (HALF + 0.46)))
        f.block(b, a, c, v + 0.02, v + HIGH - 0.06, 0.02, 0.08, PLANKS, colour, 0)
        for k in range(5):
            f.block(b, a + 0.04, c - 0.04, v + 0.16 + 0.23 * k, v + 0.26 + 0.23 * k, 0.07, 0.1, PLANKS, colour, 0)


def balcony(b, f, v):
    f.block(b, 0.5, 4.9, v - 0.3, v - 0.16, 0., 0.5, ASHLAR, "#C4B498", 0.05)
    for u in (0.8, 2.0, 3.4, 4.6):
        b.curve([f.at(u, v - 0.75, 0.04), f.at(u, v - 0.55, 0.28), f.at(u, v - 0.3, 0.42)], 0.05, ASHLAR, PALE_STONE)
    b.rod(f.at(0.55, v + 0.5, 0.45), f.at(4.85, v + 0.5, 0.45), 0.032, BRASS, GOLD, 8)
    for i in range(15):
        u = 0.55 + 4.3 * i / 14
        b.rod(f.at(u, v - 0.16, 0.45), f.at(u, v + 0.5, 0.45), 0.018, IRON, DARK, 3)
        if i % 3 == 1:
            b.ring(f.at(u + 0.1, v + 0.18, 0.45), (f.out[0], 0, f.out[1]), 0.09, 0.02, IRON, DARK, 10)


def front(b, f, high, random):
    colour = random.choice(SHUTTERS)
    floors = int((high - 1.5) // 2.3)
    with_balcony = random.random() < 0.55
    for floor in range(1, floors):
        v = 1.4 + 2.3 * floor
        for column, u in enumerate(COLUMNS):
            window(b, f, u, v, floor % 2 == 1)
            if floor == 2 and column != 1:
                shutters(b, f, u, v, colour)
        if floor == 1 and with_balcony:
            balcony(b, f, v)
    b.rod(f.at(5.22, 0., 0.12), f.at(5.22, high, 0.12), 0.05, IRON, "#46524E", 6)
    for v in range(4, int(high), 2):
        b.ring(f.at(5.22, v, 0.12), (0, 1, 0), 0.065, 0.025, IRON, DARK, 6)
