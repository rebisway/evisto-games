"""Stones and tufts of dry grass scattered on the relief. They are only drawn: the game does not count them."""
from array import array
import math
from random import Random

from .light import corner_light
from .terrain import CHUNK

STONE, TUFT = range(2)
PART = 60               # places drawn at random in a part
LIGHTS = 4              # shades of an object: the light of its place, rounded


def stone(simple=False):
    """Octahedron cut twice, dented, with flat faces; not cut when it is simple, for the eye far away."""
    rng = Random(5)
    faces = [((sx, 0, 0), (0, sy, 0), (0, 0, sz)) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]
    dents = {}

    def dented(p):
        length = math.sqrt(sum(v * v for v in p))
        key = tuple(round(v / length, 3) for v in p)
        if key not in dents:
            dents[key] = rng.uniform(.72, 1.05)
        return tuple(v * dents[key] * s for v, s in zip(key, (1, .62, .8)))

    vertices = array("f")
    for a, b, c in faces:
        ab, bc, ca = (tuple((u + v) / 2 for u, v in zip(p, q)) for p, q in ((a, b), (b, c), (c, a)))
        for face in ((a, b, c),) if simple else ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
            p, q, r = map(dented, face)
            u, v = [q[k] - p[k] for k in range(3)], [r[k] - p[k] for k in range(3)]
            n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            length = math.sqrt(sum(w * w for w in n)) or 1.
            if sum(n[k] * p[k] for k in range(3)) < 0:
                length = -length
            for point in (p, q, r):
                vertices.extend((*point, *(w / length for w in n), .5, .5))
    return vertices


def tuft(blades=13, wide=.035):
    """Thin blades bent outwards; uv.y goes from the root to the tip."""
    rng = Random(8)
    vertices = array("f")
    for k in range(blades):
        angle = k * 2.4 + rng.uniform(-.4, .4)
        out, side = (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))
        root, tall, bend = rng.uniform(.02, .16), rng.uniform(.6, 1.1), rng.uniform(.1, .5)

        def at(t, s):
            far = root + bend * t * t
            half = wide * s * (1 - t)
            return (out[0] * far + side[0] * half, tall * t, out[1] * far + side[1] * half,
                    .35 * out[0], .94, .35 * out[1], k / blades, t)
        low, middle, tip = (at(0, -1), at(0, 1)), (at(.55, -1), at(.55, 1)), at(1, 0)
        for corner in (low[0], low[1], middle[0], middle[0], low[1], middle[1], middle[0], middle[1], tip):
            vertices.extend(corner)
    return vertices


def scatter(terrain, cx, cz, part):
    """Some objects of a chunk: {(kind, light): transforms}. The places never move, only what grows or lies there.
    Each part adds objects to those of the others."""
    rng = Random(cx * 7919 + cz * 104729 + part * 15485863 + 1)
    found = {}
    size = terrain.cell_m
    for _ in range(PART):
        x, z = ((c * CHUNK + rng.random() * CHUNK) * size for c in (cx, cz))
        pick, big, turn, lean = rng.random(), rng.random(), rng.random() * math.pi, rng.uniform(-.25, .25)
        i, j = terrain.cell(x, z)
        y, steep = terrain.height(x, z), terrain.slope((i, j))
        if terrain.soil(i, j) < .4:
            if steep > .5 or pick > .26 or terrain.soil(i, j) < -.4 * big:      # living grass is drawn by nature_view.py
                continue
            kind, scale = (TUFT, .25 + .4 * big) if pick < .06 else (STONE, .06 + .34 * big ** 4)
        elif steep < .45 and pick < .55:
            # rubble gathers at the foot of the walls
            foot = max(terrain.slope((min(terrain.cells - 1, max(0, i + a)), min(terrain.cells - 1, max(0, j + b))))
                       for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)))
            if foot < .5 and pick > .12:
                continue
            kind, scale = STONE, .10 + (.85 if foot >= .5 else .25) * big ** 4
        else:
            continue
        sun, sky = corner_light(terrain, round(x / size), round(z / size))
        light = min(LIGHTS - 1, int((.8 * sun + .2 * sky) * LIGHTS))
        found.setdefault((kind, light), array("f")).extend(
            (x, y - .12 * scale * (kind == STONE), z, scale,
             math.sin(lean / 2), math.cos(lean / 2) * math.sin(turn), 0, math.cos(lean / 2) * math.cos(turn)))
    return found
