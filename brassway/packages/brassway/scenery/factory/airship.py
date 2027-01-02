"""The envelope: smooth hull with its gores and frames, brass nose and curved tail fins."""
import math

from ...render.geometry import BRASS, CANVAS, IRON, PLANKS
from ..palette import DARK, GOLD
from .sizes import AXIS, LENGTH, RADIUS

ALONG = (0., 0., 1.)
GORES, FRAMES = 14, 6
SEAM = "#8A5A2A"


def radius(t):
    """Radius of the hull `t` metres behind the nose, fuller towards the front."""
    u = 2 * (t / LENGTH) ** 0.85 - 1
    return RADIUS * max(0., 1 - abs(u) ** 2.2) ** 0.62


def at(t, angle, off=0.):
    x, y, z = AXIS
    r = radius(t) + off
    return x + r * math.cos(angle), y + r * math.sin(angle), z + t


def skin(b):
    b.lathe(AXIS, ALONG, [(LENGTH * i / 32, radius(LENGTH * i / 32)) for i in range(33)], CANVAS, "#E8D9B4", 40)
    for k in range(GORES):
        points = [at(LENGTH * i / 20, math.tau * k / GORES, 0.012) for i in range(21)]
        for p, q in zip(points, points[1:]):
            b.rod(p, q, 0.022, PLANKS, SEAM, 6)
    for i in range(1, FRAMES + 1):
        t = LENGTH * i / (FRAMES + 1)
        b.ring((AXIS[0], AXIS[1], AXIS[2] + t), ALONG, radius(t) + 0.015, 0.06, PLANKS, SEAM, 40)


def nose(b):
    x, y, z = AXIS
    b.lathe((x, y, z - 0.12), ALONG, ((0, 0.), (0.1, 0.2), (0.3, radius(0.18) + 0.03), (0.52, radius(0.4) + 0.03)),
            BRASS, GOLD, 24)
    b.rod((x, y, z - 0.5), (x, y, z - 0.08), 0.035, BRASS, GOLD, 8)
    b.ball((x, y, z - 0.52), 0.07, BRASS, GOLD, 10)


def fin(b, angle):
    """A thin curved sail near the tail."""
    way = math.cos(angle), math.sin(angle)
    x, y, z = AXIS
    place = lambda t, reach: (x + reach * way[0], y + reach * way[1], z + t)
    start, end = LENGTH - 2.7, LENGTH - 0.25
    root = [place(start + (end - start) * i / 8, radius(start + (end - start) * i / 8) * 0.95) for i in range(9)]
    rim = [place(start + (end - start + 0.35) * i / 8,
                 radius(start) + 1.0 * math.sin(math.pi / 2 * min(1., i / 5)) - 0.5 * max(0, i - 5) / 3)
           for i in range(9)]
    side = (-way[1], way[0], 0.)
    for a, c, d, e in zip(root, root[1:], rim[1:], rim):
        for normal in (side, tuple(-s for s in side)):
            b.face((a, c, d, e), normal, CANVAS, "#C9AE7C")
    for p, q in zip(rim, rim[1:]):
        b.rod(p, q, 0.035, PLANKS, SEAM, 6)


def airship(b):
    skin(b)
    nose(b)
    for angle in (math.pi / 2, math.pi, 0.):
        fin(b, angle)
    for t in (3.2, 5.4, 7.6):                       # rigging down to the stocks
        for side in (-0.75, 0.75):
            b.rod(at(t, -math.pi / 2 + side * 0.8), (AXIS[0] + side, 1.9, AXIS[2] + t), 0.012, IRON, DARK, 5)
