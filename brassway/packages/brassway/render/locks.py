"""The drum locks: posts, drums which roll to their value, the sign above each and what they hold."""
import math

from ..sim.level import LIFT_BAY
from ..sim.locks import DRUMS, PITCH, POSTS, STOP, TOP
from .geometry import BRASS, IRON, PAINT, Builder

RADIUS, WIDE = 0.095, 0.19
LEAN = 0.4                      # radians the value read leans up, towards the eye of who stands there
SPEED = 1.2                     # turns per second of a drum or of a bolt
INK, SHELL, GOLD, DARK, RED = "#1C1510", "#D9C79A", "#C29A4B", "#2B3034", "#8C2F22"
# Segments of a digit in a cell of 2 by 4, and those of each digit
SEGMENTS = {"a": ((0, 4), (2, 4)), "b": ((2, 4), (2, 2)), "c": ((2, 2), (2, 0)), "d": ((0, 0), (2, 0)),
            "e": ((0, 2), (0, 0)), "f": ((0, 4), (0, 2)), "g": ((0, 2), (2, 2))}
DIGITS = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcfgd")
SYMBOLS = {"wagon": (((-3, -1), (3, -1), (3, 1), (-3, 1), (-3, -1)), ((-2, -1), (-2, -2.4)), ((2, -1), (2, -2.4))),
           "works": (((-3, -2), (-3, 2), (-1, 0.5), (-1, 2), (1, 0.5), (1, 2), (3, 0.5), (3, -2), (-3, -2)),),
           "lift": (((0, -2.5), (0, 2.5)), ((-2, 0.5), (0, 2.5), (2, 0.5))),
           # a rail head against the level of the other: under it, on it, above it
           "low": (((-3, 2), (3, 2)), ((-2, -1), (2, -1), (2, -2), (-2, -2), (-2, -1))),
           "level": (((-3, 0.5), (3, 0.5)), ((-2, 0.5), (2, 0.5), (2, -0.5), (-2, -0.5), (-2, 0.5))),
           "high": (((-3, -2), (3, -2)), ((-2, 2), (2, 2), (2, 1), (-2, 1), (-2, 2))),
           # the parts of the winch, as on its plan
           "coupling": (((-3, 0), (-1, 0)), ((-1, -2), (-1, 2)), ((1, -2), (1, 2)), ((1, 0), (3, 0))),
           "reducer": (((-3, 0), (-2, 1.4), (-0.6, 1.4), (0.4, 0), (-0.6, -1.4), (-2, -1.4), (-3, 0)),
                       ((0.4, 0), (1.2, 2), (2.6, 2), (3.4, 0), (2.6, -2), (1.2, -2), (0.4, 0))),
           "cable": (((-2.5, -2), (2.5, -2), (2.5, 2), (-2.5, 2), (-2.5, -2)), ((-1.5, -2), (-0.5, 2)),
                     ((0, -2), (1, 2)), ((1.5, -2), (2.5, 2)))}


def _strokes(value):
    """(strokes, size of their unit) of what is written at one place of a drum."""
    if isinstance(value, str):
        return SYMBOLS[value], 0.022
    text = str(value)
    start = -(len(text) * 3 - 1) / 2
    return [tuple((start + 3 * i + x, y - 2) for x, y in SEGMENTS[s]) for i, c in enumerate(text)
            for s in DIGITS[int(c)]], 0.016 if len(text) < 3 else 0.015


def _line(b, points, place, outward, thick, color):
    """A flat stroke through (u, v), laid by `place` on a surface which faces `outward(v)`."""
    for (u0, v0), (u1, v1) in zip(points, points[1:]):
        long = math.hypot(u1 - u0, v1 - v0)
        du, dv = (v1 - v0) / long * thick / 2, -(u1 - u0) / long * thick / 2
        b.face((place(u0 + du, v0 + dv), place(u1 + du, v1 + dv), place(u1 - du, v1 - dv), place(u0 - du, v0 - dv)),
               outward((v0 + v1) / 2), PAINT, color)


def _bent(points, step=0.012):
    """The stroke cut in short pieces, each of which lies on the curve of the drum."""
    out = [points[0]]
    for (u0, v0), (u1, v1) in zip(points, points[1:]):
        pieces = max(1, math.ceil(abs(v1 - v0) / step))
        out += [(u0 + (u1 - u0) * k / pieces, v0 + (v1 - v0) * k / pieces) for k in range(1, pieces + 1)]
    return out


def _drum(values):
    """A cylinder about x, its values around it: the first one faces -z."""
    shell, ink = Builder(), Builder()
    shell.disc((0., 0., 0.), (1., 0., 0.), RADIUS, WIDE, 0, "", 24)
    for i, value in enumerate(values):
        turn = math.tau * i / len(values) + LEAN

        def angle(v, turn=turn):
            return turn + v / (RADIUS + 0.002)

        def place(u, v):
            a = angle(v)
            return u, (RADIUS + 0.002) * math.sin(a), -(RADIUS + 0.002) * math.cos(a)

        def outward(v):
            return 0., math.sin(angle(v)), -math.cos(angle(v))

        strokes, unit = _strokes(value)
        for stroke in strokes:
            _line(ink, _bent([(x * unit, y * unit) for x, y in stroke]), place, outward, 0.014 if isinstance(value, str) else 0.009,
                  "")
    return shell, ink


def _sign(b, x, z, name, drum):
    """Above a drum: which of the sizes of the gauge it wants, or its turn in the road."""
    y = TOP + 0.31

    def place(u, v):
        return x + u, y + v, z - 0.012

    def line(*points):
        _line(b, [(u * 0.02, v * 0.02) for u, v in points], place, lambda v: (0., 0., -1.), 0.009, "")

    if name == "joint":         # the rail of that side
        side = -1 if drum == 0 else 1
        line((-3, -2), (3, -2))
        line((side * 1.5, -2), (side * 1.5, 1.5))
        line((side * 0.5, 1.5), (side * 2.5, 1.5))
    elif name in ("stop", "winch"):
        for i in range(drum + 1):
            u = 2.4 * i - 1.2 * drum
            line((u - 0.7, 0), (u, 0.7), (u + 0.7, 0), (u, -0.7), (u - 0.7, 0))
    elif drum == 0:             # between the rails: the width of the track
        line((-4, -2), (-4, 2))
        line((4, -2), (4, 2))
        line((-4, 0), (4, 0))
        line((-2.5, 1), (-4, 0), (-2.5, -1))
        line((2.5, 1), (4, 0), (2.5, -1))
    elif drum == 1:             # upwards: the height
        line((-2, -3), (2, -3))
        line((-2, 3), (2, 3))
        line((0, -3), (0, 3))
        line((-1, 1.5), (0, 3), (1, 1.5))
        line((-1, -1.5), (0, -3), (1, -1.5))
    else:                       # between the two rods
        line((-4, -2.5), (4, -2.5))
        line((-3, -2.5), (-3, 2.5))
        line((3, -2.5), (3, 2.5))
        line((-3, 2), (3, 2))


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


class LocksView:
    def __init__(self, ui):
        iron, plate, signs, bolt, block = Builder(), Builder(), Builder(), Builder(), Builder()
        coupon, guard = Builder(), Builder()
        for name, drums in DRUMS.items():
            x, z = POSTS[name]
            half = PITCH * len(drums) / 2
            iron.rod((x, 0., z + 0.05), (x, TOP - 0.12, z + 0.05), 0.045, 0, "", 8)
            iron.box((x - half - 0.02, TOP - 0.14, z - 0.02), (x + half + 0.02, TOP - 0.11, z + 0.1), 0, "")
            for i in range(len(drums) + 1):             # the cheeks between the drums
                edge = x - half + PITCH * i
                iron.box((edge - 0.02, TOP - 0.12, z - 0.03), (edge + 0.02, TOP + 0.08, z + 0.1), 0, "")
            plate.box((x - half - 0.02, TOP + 0.21, z - 0.01), (x + half + 0.02, TOP + 0.41, z + 0.02), 0, "")
            iron.rod((x - half, TOP, z + 0.09), (x - half, TOP + 0.23, z + 0.01), 0.015, 0, "", 6)
            iron.rod((x + half, TOP, z + 0.09), (x + half, TOP + 0.23, z + 0.01), 0.015, 0, "", 6)
            for i in range(len(drums)):
                _sign(signs, x + PITCH * (i - (len(drums) - 1) / 2), z, name, i)
        # The bolt across the lever, and the block across the rails
        bolt.rod((-0.4, 0., 0.), (0.4, 0., 0.), 0.035, 0, "", 8)
        bolt.ball((-0.4, 0., 0.), 0.06, 0, "", 8)
        block.box((-0.75, 0., -0.09), (0.75, 0.16, 0.09), 0, "")
        # The two lengths of rail before the sill, and the bar in front of the winch
        coupon.box((-0.05, -0.05, -0.35), (0.05, 0.05, 0.35), 0, "")
        guard.rod((-1.1, 0., 0.), (1.1, 0., 0.), 0.04, 0, "", 8)
        for x in (-1.1, 1.1):
            guard.ball((x, 0., 0.), 0.065, 0, "", 8)
        self.coupon, self.guard = _mesh(ui, coupon), _mesh(ui, guard)
        self.iron, self.plate, self.signs = _mesh(ui, iron), _mesh(ui, plate), _mesh(ui, signs)
        self.bolt, self.block = _mesh(ui, bolt), _mesh(ui, block)
        self.drums = {}
        for name, drums in DRUMS.items():
            for i, values in enumerate(drums):
                shell, ink = _drum(values)
                self.drums[name, i] = _mesh(ui, shell), _mesh(ui, ink)
        self.turns, self.slid, self.time = {}, {"lever": None, "stop": None, "winch": None}, None
        self.raised = [None, None]

    def draws(self, rail, time):
        dt = 0. if self.time is None else max(0., time - self.time)
        self.time = time
        yield {"mesh": self.iron, "color": DARK, "params": (IRON, 0, 0, 0)}
        yield {"mesh": self.plate, "color": SHELL, "params": (PAINT, 0, 0, 0)}
        yield {"mesh": self.signs, "color": INK, "params": (PAINT, 0, 0, 0), "shadow": False}
        for (name, i), (shell, ink) in self.drums.items():
            x, z = POSTS[name]
            at = x + PITCH * (i - (len(DRUMS[name]) - 1) / 2), TOP, z
            # Always onwards to the next notch, never back round
            wanted = rail.locks.places[name][i] / len(DRUMS[name][i])
            shown = self.turns.get((name, i), wanted)
            shown = (shown + min((wanted - shown) % 1., SPEED * dt)) % 1.
            self.turns[name, i] = shown
            yield {"mesh": shell, "at": at, "turn": (0., -shown, 0.), "color": SHELL, "params": (PAINT, 0, 0, 0)}
            yield {"mesh": ink, "at": at, "turn": (0., -shown, 0.), "color": INK, "params": (PAINT, 0, 0, 0),
                   "shadow": False}
        # Both slide aside once their lock is open, and shake when something runs against them
        shake = 0.015 * math.sin(time * 60.) if rail.notice == "latched" else 0.
        for name in self.slid:
            wanted = 1. if rail.locks.open(name) else 0.
            shown = wanted if self.slid[name] is None else self.slid[name]
            self.slid[name] = shown + max(-SPEED * dt, min(SPEED * dt, wanted - shown))
        aside = self.slid["lever"]
        yield {"mesh": self.bolt, "at": (-1.3 - 0.85 * aside + (shake if not aside else 0.), 0.62, 7.72),
               "color": RED, "params": (PAINT, 0, 0, 0)}
        aside = self.slid["winch"]
        yield {"mesh": self.guard, "at": (-4.5 - 2.3 * aside + (shake if not aside else 0.), 0.75, 26.7),
               "color": RED, "params": (PAINT, 0, 0, 0)}
        # Each rail length rises or sinks with its drum
        for side, place in enumerate(rail.locks.places["joint"]):
            wanted = (-0.08, 0.06, 0.2)[place]
            shown = wanted if self.raised[side] is None else self.raised[side]
            self.raised[side] = shown + max(-0.25 * dt, min(0.25 * dt, wanted - shown))
            yield {"mesh": self.coupon, "at": (-0.4 + 0.8 * side, self.raised[side], LIFT_BAY[2] - 0.4),
                   "color": GOLD, "params": (BRASS, 0, 0, 0)}
        aside = self.slid["stop"]
        yield {"mesh": self.block, "at": (1.75 * aside + (shake if not aside else 0.), 0.02, STOP + 0.65),
               "color": RED, "params": (PAINT, 0, 0, 0)}
