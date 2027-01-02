"""Spoked wheels with steel tyres, cylinders and side rods."""
from ...render.geometry import BRASS, IRON, RUST
from ..palette import DARK, GOLD
from .sizes import EAST, NORTH, RED, STEEL, X

WHEELS = ((16.6, 0.25), (17.45, 0.36), (18.3, 0.36), (19.2, 0.27))


def wheel(b, x, y, z, radius, side):
    b.wheel((x, y, z), EAST, radius - 0.03, IRON, RED, 12)
    b.ring((x, y, z), EAST, radius, 0.05, IRON, STEEL, 32)
    b.cylinder((x - 0.06, y, z), EAST, 0.12, 0.07, BRASS, GOLD, 16)
    b.ball((x + side * 0.08, y - radius * 0.4, z), 0.035, BRASS, GOLD, 8)


def gear(b):
    for side in (-1, 1):
        x = X + side * 0.49
        for z, r in WHEELS:
            wheel(b, x, r + 0.09, z, r, side)
        out = x + side * 0.09
        b.rod((out, 0.31, 17.45), (out, 0.31, 18.3), 0.028, RUST, STEEL, 8)      # coupling rod
        b.rod((out, 0.36, 16.65), (out, 0.31, 17.45), 0.022, RUST, STEEL, 8)     # connecting rod
        b.cylinder((out, 0.38, 16.1), NORTH, 0.48, 0.14, IRON, DARK, 24)
        for z in (16.1, 16.58):
            b.ring((out, 0.38, z), NORTH, 0.14, 0.03, BRASS, GOLD, 24)
