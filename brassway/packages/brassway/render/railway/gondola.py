"""The wooden frame of an airship gondola carried by the wagon; the rider sits inside it."""
import math

from ..geometry import Builder

LONG, HALF = 1.8, 0.56          # no longer than the deck: it must clear what closes the ends of the way
KEEL, RAIL = 0.56, 0.98         # heights above the track, amidships
RIBS = 11


def point(t, u):
    """(side, up, ahead): `t` from stern to bow, `u` from one gunwale (-1) to the other (1)."""
    half = HALF * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.6
    end = (2 * t - 1) ** 4
    top, keel = RAIL + 0.22 * end, KEEL + 0.24 * end
    a = u * math.pi / 2
    return half * math.sin(a), top - (top - keel) * math.cos(a) ** 0.7, LONG * (t - 0.5)


def _mesh(ui, builder):
    return ui.mesh_upload(builder.batches[0, "", ""])


def wood(ui):
    b = Builder()
    for i in range(RIBS):
        t = i / (RIBS - 1)
        b.curve([point(t, -1 + k / 6) for k in range(13)], 0.022, 0, "", 6)
    for u, radius in ((-1, 0.042), (1, 0.042), (-0.68, 0.018), (0.68, 0.018), (-0.35, 0.016), (0.35, 0.016), (0, 0.045)):
        b.curve([point(i / 20, u) for i in range(21)], radius, 0, "", 8)
    for t in (0.08, 0.92):                          # cradles on the deck
        b.chamfered((-0.34, 0.53, LONG * (t - 0.5) - 0.07), (0.34, 0.68, LONG * (t - 0.5) + 0.07), 0, "", 0.03)
    return _mesh(ui, b)


def fittings(ui):
    """Brass caps at the ends and bolts along the gunwales."""
    b = Builder()
    for t in (0, 1):
        b.ball(point(t, -1), 0.05, 0, "", 8)
        b.ball(point(t, 1), 0.05, 0, "", 8)
        b.ball(point(t, 0), 0.07, 0, "", 10)
    for i in range(1, RIBS - 1):
        for u in (-1, 1):
            b.ball(point(i / (RIBS - 1), u * 1.0), 0.05, 0, "", 6)
    return _mesh(ui, b)
