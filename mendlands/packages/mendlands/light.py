"""Light received by the corners of the relief: soft shadows of the sun, and the part of the sky they see."""
import math

from .terrain import CHUNK, SHADOW, SUN, SUN_FLAT, SUN_WAY, smooth

SUN_SLOPE = SUN[1] / SUN_FLAT
AROUND = tuple((round(d * math.cos(a)), round(d * math.sin(a)), d)
               for a in (n * math.pi / 4 for n in range(8)) for d in (1, 3, 6))


def corner_light(terrain, i, j):
    """(sun, sky) between 0 and 1. See REACH for the corners it depends on."""
    known = terrain.light.get((i, j))
    if known:
        return known
    corner, size = terrain.corner, terrain.cell_m
    here = corner(i, j)
    horizon = 0.
    for k in range(1, SHADOW):
        x, z = i + k * SUN_WAY[0], j + k * SUN_WAY[1]
        a, b = math.floor(x), math.floor(z)
        u, v = x - a, z - b
        y = ((corner(a, b) * (1 - u) + corner(a + 1, b) * u) * (1 - v)
             + (corner(a, b + 1) * (1 - u) + corner(a + 1, b + 1) * u) * v)
        horizon = max(horizon, (y - here) / (k * size))
    sky = 0.
    for n in range(0, len(AROUND), 3):
        rise = max(0., max((corner(i + a, j + b) - here) / (d * size) for a, b, d in AROUND[n:n + 3]))
        sky += 1 - rise / math.sqrt(1 + rise * rise)
    known = 1 - smooth(SUN_SLOPE - .22, SUN_SLOPE + .10, horizon), sky / 8
    terrain.light[i, j] = known
    return known


def light_chunk(terrain, cx, cz, out_of_time):
    """Work out the light of the corners a chunk needs. False when the time ran out first: what is done is kept."""
    for j in range(cz * CHUNK, min(terrain.cells, (cz + 1) * CHUNK + 1) + 1):
        for i in range(cx * CHUNK, min(terrain.cells, (cx + 1) * CHUNK + 1) + 1):
            corner_light(terrain, i, j)
        if out_of_time():
            return False
    return True
