"""Framed signs with their lettering."""
from ..render.geometry import BRASS, IRON
from .palette import GOLD
from .lettering import write


def sign(b, text, centre, along, out, width, height):
    """A dark plate framed in brass, with its lettering."""
    push = lambda d: (centre[0] + out[0] * d, centre[1], centre[2] + out[2] * d)
    u = lambda a, v, d: (push(d)[0] + along[0] * a, centre[1] + v, push(d)[2] + along[2] * a)
    w, h = width / 2, height / 2
    b.quad((u(-w, -h, 0), u(w, -h, 0), u(w, h, 0), u(-w, h, 0)), IRON, "#1E3038")
    for a, c in (((-w, -h), (w, -h)), ((w, -h), (w, h)), ((w, h), (-w, h)), ((-w, h), (-w, -h))):
        b.beam(u(*a, 0.03), u(*c, 0.03), 0.09, BRASS, GOLD)
    write(b, text, push(0.07), along, height * 0.52, BRASS, "#E3BC68", 0.11)
