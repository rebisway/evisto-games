"""Vertices of the relief: position, normal and light (sun, sky), 8 float32 each.
The length of the normal tells the ground: 1 alive, 2 desert, 3 dug ground."""
from array import array
from functools import lru_cache
import math

from .light import corner_light
from .terrain import CHUNK, slopes, weights

HORIZON = 5200. # metres drawn around the map
ROUGH = 4       # cells along the side of a square of a rough chunk
FLAP = 1.5      # metres hanging below the edges: they hide the gaps between fine and coarse chunks


@lru_cache(maxsize=None)
def steps(fine):
    """Places along the side of a chunk: cell and part of the cell, with the weights of each part."""
    places = [(n // fine, n % fine / fine) for n in range(CHUNK * fine + 1)]
    return places, [weights(k / fine) for k in range(fine)], [slopes(k / fine) for k in range(fine)]


@lru_cache(maxsize=None)
def grid(fine):
    """Indices of the squares of a chunk."""
    side = CHUNK * fine + 1
    out = array("H")
    for j in range(side - 1):
        for i in range(side - 1):
            a = j * side + i
            out.extend((a, a + side, a + 1, a + 1, a + side, a + side + 1))
    return out


def surface(terrain, cx, cz, fine):
    """Vertices of the smooth surface of a chunk, row by row."""
    left, near, size = cx * CHUNK, cz * CHUNK, terrain.cell_m
    corner = terrain.corner
    places, across, climbs = steps(fine)
    rows = [[corner(left + i, near + j) for i in range(-1, CHUNK + 3)] for j in range(-1, CHUNK + 3)]
    light = [[(*corner_light(terrain, min(terrain.cells, left + i), min(terrain.cells, near + j)), terrain.soil(left + i, near + j))
              for i in range(CHUNK + 2)] for j in range(CHUNK + 2)]
    vertices, canopy = array("f"), None if terrain.cast else terrain.canopy
    for j, v in places:
        four = list(zip(*rows[j:j + 4]))
        a, b, c, d = weights(v)
        level = [p * a + q * b + r * c + s * d for p, q, r, s in four]
        a, b, c, d = slopes(v)
        climb = [p * a + q * b + r * c + s * d for p, q, r, s in four]
        shade = [(p[0] * (1 - v) + q[0] * v, p[1] * (1 - v) + q[1] * v, p[2] * (1 - v) + q[2] * v) for p, q in zip(light[j], light[j + 1])]
        z = (near + j + v) * size
        for n, (i, u) in enumerate(places):
            k = n % fine
            a, b, c, d = across[k]
            p, q, r, s = level[i:i + 4]
            y = p * a + q * b + r * c + s * d
            nz = -(climb[i] * a + climb[i + 1] * b + climb[i + 2] * c + climb[i + 3] * d) / size
            a, b, c, d = climbs[k]
            nx = -(p * a + q * b + r * c + s * d) / size
            (sun, sky, bare), (sun1, sky1, bare1) = shade[i], shade[i + 1]
            up = (2 + bare + (bare1 - bare) * u) / math.sqrt(nx * nx + 1 + nz * nz)
            x, lit = (left + i + u) * size, sun + (sun1 - sun) * u
            if canopy and canopy.over(x, z):
                lit *= canopy.light(x, y, z)
            vertices.extend((x, y, z, nx * up, up, nz * up, lit, sky + (sky1 - sky) * u))
    return vertices


def chunk(terrain, cx, cz, fine):
    """Vertices and 16-bit indices of a chunk, with its flaps.
    `fine` is the number of drawn squares along the side of a cell."""
    vertices, indices = surface(terrain, cx, cz, fine), array("H", grid(fine))
    side = CHUNK * fine + 1
    for corners in (range(0, side * side, side), range(side - 1, side * side, side), range(side),
                    range(side * (side - 1), side * side)):
        first = len(vertices) // 8
        for n in corners:
            x, y, z, *rest = vertices[8 * n:8 * n + 8]
            vertices.extend((x, y, z, *rest, x, y - FLAP, z, *rest))
        for a in range(first, first + 2 * (side - 1), 2):
            indices.extend((a, a + 1, a + 2, a + 2, a + 1, a + 3))
    return vertices, indices


def rough_chunk(terrain, cx, cz):
    """Quick stand-in for a chunk not made yet: large squares, without shadows."""
    vertices, indices = array("f"), array("H")
    size, side = terrain.cell_m, CHUNK // ROUGH + 1
    for j in range(cz * CHUNK, (cz + 1) * CHUNK + 1, ROUGH):
        for i in range(cx * CHUNK, (cx + 1) * CHUNK + 1, ROUGH):
            nx = (terrain.corner(i - 2, j) - terrain.corner(i + 2, j)) / (4 * size)
            nz = (terrain.corner(i, j - 2) - terrain.corner(i, j + 2)) / (4 * size)
            up = (2 + terrain.soil(i, j)) / math.sqrt(nx * nx + 1 + nz * nz)
            vertices.extend((i * size, terrain.corner(i, j), j * size, nx * up, up, nz * up, 1, .85))
    for j in range(side - 1):
        for i in range(side - 1):
            a = j * side + i
            indices.extend((a, a + side, a + 1, a + 1, a + side, a + side + 1))
    return vertices, indices


def around(terrain):
    """Country around the map, to the horizon. Generator: it yields between two rows, then the vertices and indices.
    The squares grow with the distance."""
    lines, step = [], 8.
    far = 0.
    while far < HORIZON:
        far += step
        step *= 1.17
        lines.append(far)
    size = terrain.size_m
    lines = [-far for far in reversed(lines)] + [8. * n for n in range(int(size / 8) + 1)] + [size + far for far in lines]
    side = len(lines)
    rows = []
    for z in lines:
        rows.append([terrain.ground(x, z) if not (0 < x < size and 0 < z < size) else 0. for x in lines])
        yield None
    vertices, indices = array("f"), array("H")
    for j, z in enumerate(lines):
        up, down = max(0, j - 1), min(side - 1, j + 1)
        for i, x in enumerate(lines):
            left, right = max(0, i - 1), min(side - 1, i + 1)
            nx = nz = 0.
            if not (0 <= x <= size and 0 <= z <= size):
                nx = (rows[j][left] - rows[j][right]) / (lines[right] - lines[left])
                nz = (rows[up][i] - rows[down][i]) / (lines[down] - lines[up])
            length = math.sqrt(nx * nx + 1 + nz * nz)
            vertices.extend((x, rows[j][i], z, 2 * nx / length, 2 / length, 2 * nz / length, 1, .95))
        if j % 8 == 0:
            yield None
    for j in range(side - 1):
        for i in range(side - 1):
            if 0 <= lines[i] < size and 0 <= lines[j] < size:
                continue
            a = j * side + i
            indices.extend((a, a + side, a + 1, a + 1, a + side, a + side + 1))
    yield vertices, indices


def dome():
    """Inside of a ball of radius 1, for the sky."""
    vertices, indices = array("f"), array("H")
    for j in range(13):
        tall = -.3 + (math.pi / 2 + .3) * j / 12
        for i in range(33):
            angle = i * math.tau / 32
            p = math.cos(tall) * math.cos(angle), math.sin(tall), math.cos(tall) * math.sin(angle)
            vertices.extend((*p, *p, 0, 0))
    for j in range(12):
        for i in range(32):
            a = j * 33 + i
            indices.extend((a, a + 33, a + 1, a + 1, a + 33, a + 34))
    return vertices, indices
