"""Boiler, bench tools, lanterns of the door, barrels and crates."""
from ...render.geometry import BRASS, IRON
from ..goods import barrel, crate
from ..lanterns import lantern
from ..palette import COPPER, DARK, GOLD

UP = (0, 1, 0)


def boiler(b):
    b.lathe((10.5, 0, 24), UP, ((0, 0.9), (0.15, 0.97), (1.75, 0.97), (1.9, 0.92), (2.2, 0.7), (2.34, 0.35),
                                (2.36, 0.)), BRASS, COPPER, 28)
    for y in (0.25, 0.95, 1.65):
        b.ring((10.5, y, 24), UP, 0.99, 0.07, IRON, DARK, 28)
    b.rod((10.5, 2.3, 24), (10.5, 6.2, 24), 0.14, BRASS, COPPER, 14)
    b.wheel((9.46, 1.1, 24), (1, 0, 0), 0.22, BRASS, "#A8362A", 6)


def lanterns(b):
    for z in (12.4, 21.6):
        b.path([(5.98, 4.75, z), (5.85, 5.0, z), (5.6, 4.9, z), (5.55, 4.6, z)], 0.045, IRON, DARK)
        lantern(b, 5.55, 4.3, z, 1.2)


def workshop(b):
    boiler(b)
    lanterns(b)
    for z in (11.6, 12.4, 13.6):
        b.chamfered((11, 0.9, z), (11.35, 1.15, z + 0.4), IRON, "#48535A", 0.06)
    for x, z in ((5.4, 9.1), (5.35, 9.95), (4.7, 9.4), (11.2, 28.9)):
        barrel(b, x, z)
    for x, z, side, yaw in ((5.45, 22.6, 0.8, 0.1), (5.45, 23.5, 0.8, -0.2), (5.45, 23.05, 0.6, 0.3)):
        crate(b, x, z, side, yaw, 0.8 if side < 0.7 else 0.)
