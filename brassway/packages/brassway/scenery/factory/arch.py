"""The great arch over the doorway: wall above the curve, cut stones and iron fanlight."""
import math

from ...render.geometry import ASHLAR, BRASS, BRICK, IRON
from ..palette import DARK, GOLD, PALE_STONE, RED_BRICK
from .sizes import EAVES, FRONT, HALF, MIDDLE, SPRING, arch_point

STEPS, STONES = 24, 17


def wall(b):
    """From the curve up to the eaves."""
    for i in range(STEPS):
        (z0, y0), (z1, y1) = arch_point(math.pi * i / STEPS), arch_point(math.pi * (i + 1) / STEPS)
        b.slab([(z0, y0), (z1, y1), (z1, EAVES), (z0, EAVES)], FRONT, FRONT + 0.4, BRICK, RED_BRICK)


def stones(b):
    for i in range(STONES):
        a0, a1 = math.pi * (i + 0.04) / STONES, math.pi * (i + 0.96) / STONES
        key = i == STONES // 2
        outer = 0.58 if key else 0.46 if i % 2 else 0.38
        outline = [arch_point(a0), arch_point(a1), arch_point(a1, outer), arch_point(a0, outer)]
        b.slab(outline, FRONT - (0.3 if key else 0.2), FRONT, ASHLAR, PALE_STONE if i % 2 else "#C4B498")


def fanlight(b):
    """Brass moulding under the stones and curved ironwork in the head of the arch."""
    for grow, radius, material, color, x in ((-0.06, 0.05, BRASS, GOLD, FRONT - 0.16),
                                             (-0.34, 0.035, IRON, DARK, FRONT + 0.1)):
        points = [(x, *arch_point(math.pi * i / STEPS, grow)[::-1]) for i in range(STEPS + 1)]
        for p, q in zip(points, points[1:]):
            b.rod(p, q, radius, material, color, 8)
    for i in range(1, 12):
        a = math.pi * i / 12
        (z0, y0), (z1, y1) = arch_point(a, -0.34), arch_point(a)
        b.rod((FRONT + 0.1, y0, z0), (FRONT + 0.1, y1, z1), 0.022, IRON, DARK, 6)
    b.rod((FRONT + 0.1, SPRING, MIDDLE - HALF), (FRONT + 0.1, SPRING, MIDDLE + HALF), 0.07, IRON, DARK, 10)


def arch(b):
    wall(b)
    stones(b)
    fanlight(b)
