"""Builds triangle meshes with metric texture coordinates, batched by material and colour.

A vertex is 8 floats: position, normal, uv in metres along the face.
"""
from array import array
import math

# Materials of the shader, given to a draw as params[0]
(PAINT, COBBLES, BRICK, ASHLAR, PLANKS, IRON, BRASS, SLATE, WINDOW, LAMP, CANVAS, SKY, LEAVES, RUST,
 PAVING, GLASS, STEAM) = range(17)
SECTOR = 10.            # metres, side of the sectors of the fine parts


def sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def add(a, b, k=1.):
    return a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2]


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def unit(a):
    length = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) or 1.
    return a[0] / length, a[1] / length, a[2] / length


def frame(axis):
    """Two unit vectors square to `axis`."""
    axis = unit(axis)
    u = unit(cross((0., 0., 1.) if abs(axis[1]) > 0.9 else (0., 1., 0.), axis))
    return u, cross(axis, u)


class Builder:
    def __init__(self, coarse=False):
        self.coarse = coarse    # a lighter twin, lying within the detailed shapes: it casts their shadows
        self.batches = {}       # (material, colour, zone) -> vertices
        self.zone = ""          # "": near structure; "far": backdrop; "fine": small parts, hidden from afar

    def _batch(self, material, color, at):
        zone = self.zone
        if zone == "fine":          # grouped by sector, so that each can be dropped when far
            zone = int(at[0] // SECTOR), int(at[2] // SECTOR)
        return self.batches.setdefault((material, color, zone), array("f"))

    def quad(self, points, material, color, normals=None, uvs=None):
        """Four corners counterclockwise seen from the front."""
        a, b, c, d = points
        normal = unit(cross(sub(d, b), sub(c, a)))       # Y is up and +X is right of +Z
        if uvs is None:
            # Horizontal faces are mapped from above, the others keep v upwards
            if abs(normal[1]) > 0.7:
                uvs = [(p[0], p[2]) for p in points]
            else:
                side = unit((normal[2], 0., -normal[0]))
                uvs = [(p[0] * side[0] + p[2] * side[2], p[1]) for p in points]
        normals = normals or [normal] * 4
        out = self._batch(material, color, a)
        for i in (0, 1, 2, 0, 2, 3):
            out.extend((*points[i], *normals[i], *uvs[i]))

    def triangle(self, points, material, color):
        a, b, c = points
        self.quad((a, b, c, c), material, color)

    def solid(self, corners, material, color, skip=()):
        """A hexahedron: corners of the bottom then of the top, each counterclockwise seen from above."""
        a, b, c, d, e, f, g, h = corners
        faces = {"bottom": (a, d, c, b), "top": (e, f, g, h), "south": (a, b, f, e), "east": (b, c, g, f),
                 "north": (c, d, h, g), "west": (d, a, e, h)}
        for name, points in faces.items():
            if name not in skip:
                self.quad(points, material, color)

    def box(self, low, high, material, color, skip=()):
        (x0, y0, z0), (x1, y1, z1) = low, high
        self.solid(((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
                    (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), material, color, skip)

    def chamfered(self, low, high, material, color, bevel):
        """An upright block whose edges are all cut at 45 degrees."""
        (x0, y0, z0), (x1, y1, z1) = low, high
        bevel = min(bevel, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
        if self.coarse:         # a plain block, drawn in so as not to shade the cut edges
            inset = 0.6 * bevel
            self.box(tuple(v + inset for v in low), tuple(v - inset for v in high), material, color)
            return

        def ring(y, inset):
            a, b, c, d = x0 + inset, x1 - inset, z0 + inset, z1 - inset
            cut = bevel
            return [(a + cut, y, c), (b - cut, y, c), (b, y, c + cut), (b, y, d - cut),
                    (b - cut, y, d), (a + cut, y, d), (a, y, d - cut), (a, y, c + cut)]

        rings = [ring(y0, bevel), ring(y0 + bevel, 0.), ring(y1 - bevel, 0.), ring(y1, bevel)]
        for low_ring, high_ring in zip(rings, rings[1:]):
            for i in range(8):
                j = (i + 1) % 8
                self.quad((low_ring[i], low_ring[j], high_ring[j], high_ring[i]), material, color)
        top, bottom = rings[-1], rings[0]
        for points in (top, bottom[::-1]):
            for i in (1, 3, 5):
                self.quad((points[0], points[i], points[i + 1], points[i + 2]), material, color)

    def face(self, points, outward, material, color):
        """A quad wound so that it is seen from the side `outward` points to."""
        a, b, c, d = points
        normal = cross(sub(d, b), sub(c, a))
        if sum(n * o for n, o in zip(normal, outward)) < 0:
            points = d, c, b, a
        self.quad(points, material, color)

    def slab(self, outline, near, far, material, color):
        """A plate facing the x axis: `outline` is (z, y) around a shape seen whole from its first point."""
        area = sum(z0 * y1 - z1 * y0 for (z0, y0), (z1, y1) in zip(outline, outline[1:] + outline[:1]))
        turn = 1 if area > 0 else -1
        for x, way in ((near, -1), (far, 1)):
            z0, y0 = outline[0]
            for (z1, y1), (z2, y2) in zip(outline[1:], outline[2:]):
                self.face(((x, y0, z0), (x, y1, z1), (x, y2, z2), (x, y2, z2)), (way, 0, 0), material, color)
        for (z0, y0), (z1, y1) in zip(outline, outline[1:] + outline[:1]):
            out = 0, -(z1 - z0) * turn, (y1 - y0) * turn
            self.face(((near, y0, z0), (near, y1, z1), (far, y1, z1), (far, y0, z0)), out, material, color)

    def rod(self, start, end, radius, material, color, sides=10):
        """A round bar between two points."""
        way = sub(end, start)
        self.cylinder(start, way, math.sqrt(sum(w * w for w in way)), radius, material, color, sides)

    def curve(self, points, radius, material, color, sides=8):
        """Round bars through `points`."""
        for a, c in zip(points, points[1:]):
            self.rod(a, c, radius, material, color, sides)

    def block(self, centre, size, material, color, yaw=0.):
        """A box around `centre`, turned by `yaw` radians about the vertical."""
        x, y, z = centre
        w, h, d = (s / 2 for s in size)
        sin, cos = math.sin(yaw), math.cos(yaw)
        at = lambda i, j, k: (x + i * w * cos + k * d * sin, y + j * h, z - i * w * sin + k * d * cos)
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        self.solid([at(i, j, k) for j in (-1, 1) for i, k in ring], material, color)

    def beam(self, start, end, thick, material, color):
        """A square bar between two points."""
        u, v = frame(sub(end, start))
        half = thick / 2
        ring = [add(add((0, 0, 0), u, i * half), v, j * half) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        low, high = [add(start, o) for o in ring], [add(end, o) for o in ring]
        for i in range(4):
            j = (i + 1) % 4
            self.quad((low[i], low[j], high[j], high[i]), material, color)
        self.quad(low[::-1], material, color)
        self.quad(high, material, color)

    def path(self, points, thick, material, color):
        for a, b in zip(points, points[1:]):
            self.beam(a, b, thick, material, color)

    def lathe(self, base, axis, profile, material, color, sides=12):
        """Solid of revolution: `profile` is (distance along the axis, radius), from one end to the other."""
        if self.coarse:
            sides = max(4, sides // 2)
        axis = unit(axis)
        u, v = frame(axis)
        around = [(math.cos(math.tau * i / sides), math.sin(math.tau * i / sides)) for i in range(sides + 1)]
        for (t0, r0), (t1, r1) in zip(profile, profile[1:]):
            slope = (r0 - r1) / (math.hypot(t1 - t0, r1 - r0) or 1.)
            reach = (t1 - t0) / (math.hypot(t1 - t0, r1 - r0) or 1.)
            normals = [unit(add(add((0, 0, 0), add(add((0, 0, 0), u, c), v, s), reach), axis, slope))
                       for c, s in around]
            rings = [[add(add(add(base, axis, t), u, r * c), v, r * s) for c, s in around] for t, r in ((t0, r0), (t1, r1))]
            girth = math.tau * max(r0, r1) / sides
            for i in range(sides):
                self.quad((rings[0][i], rings[0][i + 1], rings[1][i + 1], rings[1][i]), material, color,
                          (normals[i], normals[i + 1], normals[i + 1], normals[i]),
                          ((i * girth, t0), ((i + 1) * girth, t0), ((i + 1) * girth, t1), (i * girth, t1)))

    def cylinder(self, base, axis, length, radius, material, color, sides=12):
        self.lathe(base, axis, ((0., 0.), (0., radius), (length, radius), (length, 0.)), material, color, sides)

    def disc(self, centre, axis, radius, width, material, color, sides=12):
        """A cylinder about its centre, `axis` of unit length."""
        base = tuple(c - a * width / 2 for c, a in zip(centre, axis))
        self.cylinder(base, axis, width, radius, material, color, sides)

    def ball(self, centre, radius, material, color, sides=10):
        steps = max(3, sides // 4) if self.coarse else max(4, sides // 2)
        profile = [(-radius * math.cos(math.pi * i / steps), radius * math.sin(math.pi * i / steps))
                   for i in range(steps + 1)]
        self.lathe(centre, (0., 1., 0.), profile, material, color, sides)

    def ring(self, centre, axis, radius, thick, material, color, sides=20):
        if self.coarse:
            sides = max(6, sides // 2)
        u, v = frame(axis)
        points = [add(add(centre, u, radius * math.cos(math.tau * i / sides)), v, radius * math.sin(math.tau * i / sides))
                  for i in range(sides + 1)]
        self.path(points, thick, material, color)

    def wheel(self, centre, axis, radius, material, color, spokes=8):
        u, v = frame(axis)
        self.ring(centre, axis, radius, radius * 0.16, material, color)
        for i in range(spokes):
            a = math.tau * i / spokes
            self.beam(centre, add(add(centre, u, radius * math.cos(a)), v, radius * math.sin(a)),
                      radius * 0.09, material, color)
        self.cylinder(add(centre, unit(axis), -radius * 0.15), axis, radius * 0.3, radius * 0.18, material, color)

    def upload(self, ui):
        """One draw per batch, with the sector of the fine ones."""
        draws = []
        for (material, color, zone), vertices in self.batches.items():
            draw = {"mesh": ui.mesh_upload(vertices), "color": color, "params": (material, 0, 0, 0)}
            # The sky surrounds the sun; backdrop and fine parts are left out of the shadow pass
            if zone or material == SKY:
                draw["shadow"] = False
            sector = ((zone[0] + 0.5) * SECTOR, (zone[1] + 0.5) * SECTOR) if isinstance(zone, tuple) else None
            draws.append((draw, sector))
        return draws
