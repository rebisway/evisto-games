"""Brick piers with stone base, bands and capital."""
from ...render.geometry import ASHLAR, BRICK
from ..palette import PALE_STONE


def pier(b, facing, u, height):
    facing.block(b, u - 0.34, u + 0.34, 0., 0.62, 0., 0.24, ASHLAR, "#877B6A", 0.06)
    facing.block(b, u - 0.24, u + 0.24, 0.62, height - 0.1, 0., 0.16, BRICK, "#99503B", 0.04)
    v = 1.5
    while v < height - 0.8:
        facing.block(b, u - 0.28, u + 0.28, v, v + 0.14, 0., 0.2, ASHLAR, PALE_STONE)
        v += 1.15
    facing.block(b, u - 0.3, u + 0.3, height - 0.45, height - 0.3, 0., 0.22, ASHLAR, PALE_STONE, 0.05)
    facing.block(b, u - 0.36, u + 0.36, height - 0.1, height + 0.08, -0.1, 0.24, ASHLAR, "#C4B498", 0.06)
    b.lathe(facing.at(u, height + 0.08, 0.05), (0, 1, 0), ((0, 0.16), (0.05, 0.07), (0.1, 0.1), (0.18, 0.14),
                                                         (0.26, 0.1), (0.32, 0.)), ASHLAR, PALE_STONE, 14)
