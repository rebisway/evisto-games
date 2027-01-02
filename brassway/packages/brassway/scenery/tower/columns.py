"""Four built-up iron columns on stone plinths, with brass collars and rows of bolts."""
from ...render.geometry import ASHLAR, BRASS, IRON
from ..fine import fine
from ..palette import BLUE, DARK, GOLD
from .sizes import BACK, DECK, FRONT, SIDE, TOP, WIDE

COLLARS = (0.75, 3.9, DECK + 0.05, 6.75, TOP - 0.25)


@fine
def bolts(b, x, z):
    """Bolt heads along the edges of the faces seen from the yard."""
    half = WIDE / 2 + 0.005
    y = 0.95
    while y < TOP - 0.3:
        for u in (-0.17, 0.17):
            b.ball((x + u * 0.6, y, z - half + 0.05), 0.022, BRASS, "#8D7440", 8)
            b.ball((x - half + 0.05 if x > 0 else x + half - 0.05, y, z + u * 0.6), 0.022, BRASS, "#8D7440", 8)
        y += 0.3


def square(x, z, half, low, high):
    return (x - half, low, z - half), (x + half, high, z + half)


def column(b, x, z):
    half = WIDE / 2
    b.chamfered(*square(x, z, half + 0.13, 0., 0.42), ASHLAR, "#8E8270", 0.07)
    b.lathe((x, 0.42, z), (0, 1, 0), ((0, half + 0.1), (0.07, half + 0.11), (0.14, half + 0.02), (0.2, half - 0.02)),
            IRON, DARK, 16)
    # A fluted core between four round corner shafts
    b.chamfered(*square(x, z, half - 0.05, 0.6, TOP), IRON, DARK, 0.09)
    for i in (-1, 1):
        for k in (-1, 1):
            cx, cz = x + i * (half - 0.055), z + k * (half - 0.055)
            b.rod((cx, 0.6, cz), (cx, TOP, cz), 0.055, IRON, BLUE)
    for y in COLLARS:
        b.chamfered(*square(x, z, half + 0.05, y, y + 0.2), IRON, BLUE, 0.06)
        for edge in (y - 0.01, y + 0.21):
            for i in (-1, 1):
                b.rod((x - half - 0.04, edge, z + i * (half + 0.01)), (x + half + 0.04, edge, z + i * (half + 0.01)),
                      0.022, BRASS, GOLD, 8)
                b.rod((x + i * (half + 0.01), edge, z - half - 0.04), (x + i * (half + 0.01), edge, z + half + 0.04),
                      0.022, BRASS, GOLD, 8)
    # Moulded capital and its ball
    b.lathe((x, TOP, z), (0, 1, 0), ((0, half), (0.05, half + 0.12), (0.12, half + 0.12), (0.18, half - 0.08),
                                    (0.26, 0.1), (0.3, 0.)), BRASS, GOLD, 16)
    b.ball((x, TOP + 0.38, z), 0.1, BRASS, GOLD, 10)
    bolts(b, x, z)


def columns(b):
    for x in (-SIDE, SIDE):
        for z in (FRONT, BACK):
            column(b, x, z)
