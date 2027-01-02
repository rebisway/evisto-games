"""Hanging lanterns and street lamps."""
from ..render.geometry import BRASS, IRON, LAMP
from .palette import DARK, GOLD, UP
from .fine import fine


@fine
def lantern_frame(b, x, y, z, s):
    for dx in (-s * 0.8, s * 0.8):
        for dz in (-s * 0.8, s * 0.8):
            b.beam((x + dx, y - s * 1.2, z + dz), (x + dx, y + s * 1.2, z + dz), s * 0.16, IRON, DARK)


def lantern(b, x, y, z, size=1.):
    s = 0.13 * size
    b.block((x, y, z), (s * 1.5, s * 2.2, s * 1.5), LAMP, "#FFC766")
    lantern_frame(b, x, y, z, s)
    b.lathe((x, y + s * 1.1, z), UP, ((0, s * 1.5), (s * 0.8, s * 0.5), (s * 1.3, 0.)), BRASS, GOLD, 8)
    b.block((x, y - s * 1.3, z), (s * 1.9, s * 0.25, s * 1.9), BRASS, GOLD)


def street_lamp(b, x, z, base=0.):
    b.lathe((x, base, z), UP, ((0, 0.24), (0.15, 0.22), (0.3, 0.12), (0.8, 0.09), (3.15, 0.055), (3.25, 0.1),
                              (3.3, 0.)), IRON, DARK, 10)
    for y in (0.75, 3.05):
        b.ring((x, base + y, z), UP, 0.1, 0.035, BRASS, GOLD, 10)
    lantern(b, x, base + 3.55, z, 1.5)
