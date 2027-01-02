"""The frame of a wall: `u` runs along it, `v` up from its foot, `d` out of it."""
import math


class Facing:
    def __init__(self, origin, along, out):
        self.origin, self.along, self.out = origin, along, out       # origin (x, y, z); the others (x, z)

    def at(self, u, v, d=0.):
        x, y, z = self.origin
        return (x + self.along[0] * u + self.out[0] * d, y + v, z + self.along[1] * u + self.out[1] * d)

    def block(self, b, u0, u1, v0, v1, d0, d1, material, color, bevel=0.03):
        """A worn block, `d0` to `d1` out of the wall; a plain one when `bevel` is 0."""
        corners = self.at(u0, v0, d0), self.at(u1, v1, d1)
        low, high = tuple(map(min, *corners)), tuple(map(max, *corners))
        if bevel:
            b.chamfered(low, high, material, color, bevel)
        else:
            b.box(low, high, material, color)

    def panel(self, b, points, material, color, d=0.01):
        """A flat piece seen from the front, through four (u, v)."""
        b.face(tuple(self.at(u, v, d) for u, v in points), (self.out[0], 0., self.out[1]), material, color)

    def band(self, b, u, v, radius, thick, material, color, d=0.08, pieces=8):
        """A flat arch with its outer edge, much lighter than stones set one by one: for what is seen from afar."""
        out = (self.out[0], 0., self.out[1])
        for i in range(pieces):
            turns = [math.pi * k / pieces for k in (i, i + 1)]
            (a0, b0), (a1, b1) = [(u - (radius + thick) * math.cos(a), v + (radius + thick) * math.sin(a)) for a in turns]
            inner = [(u - radius * math.cos(a), v + radius * math.sin(a)) for a in turns]
            self.panel(b, (inner[0], inner[1], (a1, b1), (a0, b0)), material, color if i % 2 else "#C4B498", d)
            middle = (a0 + a1) / 2 - u, (b0 + b1) / 2 - v
            up = (self.along[0] * middle[0], middle[1], self.along[1] * middle[0])
            b.face((self.at(a0, b0, d), self.at(a1, b1, d), self.at(a1, b1, 0.), self.at(a0, b0, 0.)), up,
                   material, color)

    def arch(self, b, u, v, radius, thick, material, color, d=0.04, stones=13):
        """Stones set on end around a half circle centred on (u, v)."""
        for i in range(stones):
            a = math.pi * (i + 0.5) / stones
            c, s = math.cos(a), math.sin(a)
            b.rod(self.at(u - radius * c, v + radius * s, d), self.at(u - (radius + thick) * c, v + (radius + thick) * s, d),
                  math.pi * radius / stones * 0.44, material, color, 8)
