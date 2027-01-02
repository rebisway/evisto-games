"""Lit windows with a round head."""
import math
from ..render.geometry import ASHLAR, IRON, WINDOW
from .palette import DARK, PALE_STONE


def arched_window(b, at, along, out, width, height, frame_color=PALE_STONE):
    """A lit window with a round head on a wall: `at` is the middle of its sill, `out` points away from the wall."""
    radius = width / 2
    straight = height - radius
    place = lambda u, v, d=0.02: (at[0] + along[0] * u + out[0] * d, at[1] + v, at[2] + along[2] * u + out[2] * d)
    b.quad((place(-radius, 0), place(radius, 0), place(radius, straight), place(-radius, straight)), WINDOW, "#FFC46A")
    steps = 10
    arc = [(radius * math.cos(math.pi * i / steps), straight + radius * math.sin(math.pi * i / steps))
           for i in range(steps + 1)]
    for p, q in zip(arc, arc[1:]):
        b.triangle((place(0, straight), place(*p), place(*q)), WINDOW, "#FFC46A")
        b.beam(place(p[0] * 1.08, straight + (p[1] - straight) * 1.08, 0.07),
               place(q[0] * 1.08, straight + (q[1] - straight) * 1.08, 0.07), 0.14, ASHLAR, frame_color)
    for side in (-radius * 1.08, radius * 1.08):
        b.beam(place(side, 0, 0.07), place(side, straight, 0.07), 0.13, ASHLAR, frame_color)
    b.beam(place(-radius * 1.25, -0.06, 0.1), place(radius * 1.25, -0.06, 0.1), 0.14, ASHLAR, frame_color)
    b.beam(place(0, 0, 0.05), place(0, height, 0.05), 0.05, IRON, DARK)
    b.beam(place(-radius, straight, 0.05), place(radius, straight, 0.05), 0.05, IRON, DARK)
