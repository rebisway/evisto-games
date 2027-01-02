"""Tall windows of the front, under brick hoods."""
import math

from ...render.geometry import ASHLAR, IRON
from ..palette import DARK
from ..windows import arched_window
from .sizes import FRONT

OUT, ALONG = (-1., 0., 0.), (0., 0., -1.)
PLACES = (9.5, 24.95, 28.15)
SILL, WIDE, HIGH = 1.0, 1.7, 4.3


def windows(b):
    radius = WIDE / 2
    for z in PLACES:
        arched_window(b, (FRONT - 0.01, SILL, z), ALONG, OUT, WIDE, HIGH)
        x = FRONT - 0.09
        for y in (SILL + 0.9, SILL + 2.1):
            b.rod((x, y, z - radius), (x, y, z + radius), 0.028, IRON, DARK, 8)
        for dz in (-radius / 2, radius / 2):
            b.rod((x, SILL, z + dz), (x, SILL + HIGH - radius, z + dz), 0.024, IRON, DARK, 8)
        b.ring((x, SILL + HIGH - radius, z), (1, 0, 0), radius * 0.5, 0.035, IRON, DARK, 20)
        # Hood of bricks set on end around the head
        for i in range(13):
            a = math.pi * i / 12
            inner, outer = radius * 1.18, radius * 1.42
            base = SILL + HIGH - radius
            b.rod((FRONT - 0.06, base + inner * math.sin(a), z + inner * math.cos(a)),
                  (FRONT - 0.06, base + outer * math.sin(a), z + outer * math.cos(a)), 0.065, ASHLAR, "#B4684C", 8)
