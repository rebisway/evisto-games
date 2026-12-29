"""Vertices of the relief: position, normal and light (sun, sky), 8 float32 each."""
from array import array
from functools import lru_cache
import math

from .light import corner_light
from .terrain import CHUNK, slopes, weights

BASE = -7.      # bottom of the cut around the map
FLAP = 1.5      # metres hanging below the other edges: they hide the gaps between fine and coarse chunks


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
    light = [[corner_light(terrain, min(terrain.cells, left + i), min(terrain.cells, near + j))
              for i in range(CHUNK + 2)] for j in range(CHUNK + 2)]
    vertices = array("f")
    for j, v in places:
        four = list(zip(*rows[j:j + 4]))
        a, b, c, d = weights(v)
        level = [p * a + q * b + r * c + s * d for p, q, r, s in four]
        a, b, c, d = slopes(v)
        climb = [p * a + q * b + r * c + s * d for p, q, r, s in four]
        shade = [(p[0] * (1 - v) + q[0] * v, p[1] * (1 - v) + q[1] * v) for p, q in zip(light[j], light[j + 1])]
        z = (near + j + v) * size
        for n, (i, u) in enumerate(places):
            k = n % fine
            a, b, c, d = across[k]
            p, q, r, s = level[i:i + 4]
            y = p * a + q * b + r * c + s * d
            nz = -(climb[i] * a + climb[i + 1] * b + climb[i + 2] * c + climb[i + 3] * d) / size
            a, b, c, d = climbs[k]
            nx = -(p * a + q * b + r * c + s * d) / size
            up = 1 / math.sqrt(nx * nx + 1 + nz * nz)
            (sun, sky), (sun1, sky1) = shade[i], shade[i + 1]
            vertices.extend(((left + i + u) * size, y, z, nx * up, up, nz * up,
                             sun + (sun1 - sun) * u, sky + (sky1 - sky) * u))
    return vertices


def chunk(terrain, cx, cz, fine):
    """Vertices and 16-bit indices of a chunk, with the cut below the borders of the map.
    `fine` is the number of drawn squares along the side of a cell."""
    vertices, indices = surface(terrain, cx, cz, fine), array("H", grid(fine))
    side = CHUNK * fine + 1
    last = terrain.cells // CHUNK - 1
    borders = ((cx == 0, range(0, side * side, side), (-1, 0, 0)),
               (cx == last, range(side - 1, side * side, side), (1, 0, 0)),
               (cz == 0, range(side), (0, 0, -1)),
               (cz == last, range(side * (side - 1), side * side), (0, 0, 1)))
    for cut, corners, normal in borders:
        first = len(vertices) // 8
        for n in corners:
            x, y, z, *rest = vertices[8 * n:8 * n + 8]
            if cut:
                vertices.extend((x, y, z, *normal, 1, 1, x, BASE, z, *normal, 1, .55))
            else:
                vertices.extend((x, y, z, *rest, x, y - FLAP, z, *rest))
        for a in range(first, first + 2 * (side - 1), 2):
            indices.extend((a, a + 1, a + 2, a + 2, a + 1, a + 3))
    return vertices, indices


def table(size):
    """Large square on which the map is laid."""
    low, high = -3 * size, 4 * size
    vertices = array("f")
    for x, z in ((low, low), (high, low), (high, high), (low, high)):
        vertices.extend((x, BASE, z, 0, 1, 0, 1, 1))
    return vertices, array("H", (0, 3, 1, 1, 3, 2))
