"""Soft shadows of the things on the ground. Each is a piece of ground drawn again a little higher, darker in its middle."""
from array import array
import math

from .light import corner_light
from .terrain import SUN, SUN_FLAT
from .turns import product, yaw

SHADOW = "shadow"           # parameters of the shadows, put in by render.py: the marks of the ground
SIDES = 10                  # of each rounded end
LIFT = .035                 # metres above the ground
AWAY = yaw(math.atan2(-SUN[0], -SUN[2]))        # from the sun, along +z
# half width and height in metres of what makes each shadow
SIZES = {"sack": (.42, .40), "cartons": (.50, .36), "planks": (.62, .14), "pallet": (.66, .15), "sheets": (.70, .16), "iron": (.55, .22),
         "person": (.27, 1.55), "sitting": (.36, .85), "hut": (2.6, 2.9), "tent": (1.35, 1.2), "depot": (2.6, 2.2), "fireplace": (.85, .2),
         "storage": (2.1, .9), "recycler": (4.2, 3.4), "composter": (1.9, 1.1), "vault": (2.9, 2.9), "lookout": (1.6, 4.9), "mechanic": (4.2, 3.4), "quarters": (4.2, 3.4), "battery": (1.6, 1.7), "wheel": (1.6, 3.2), "sorting": (2.2, 1.9), "craft_shop": (2.7, 2.2), "shelter": (2., 2.5), "market": (3., 2.4), "garage": (2.9, 3.7), "solar": (2.7, 2.1), "big_tank": (1.4, 2.2), "loader": (1.45, 2.4), "digger": (1.7, 2.9), "motor_pump": (.42, .85), "soiled_earth": (.27, .45), "rabbit": (.12, .22), "deer": (.25, .95), "fox": (.13, .42), "rain_sheet": (1.5, 1.6), "water_tower": (.95, 3.9), "wheelbarrow": (.36, .55), "pump": (.20, .95), "board": (.6, .12), "glass_crate": (.35, .28), "plastic": (.36, .38), "tyres": (.33, .5), "organic": (.40, .24),
         "gravel": (.40, .24), "sand": (.40, .24), "charcoal": (.40, .24), "vegetables": (.36, .30), "cask": (.34, .95), "filter_drum": (.36, 1.35), "cauldron": (.42, .75), "residue": (.27, .30), "log": (.55, .35), "rack": (.55, 1.2), "water": (.85, .85)}


def patch(name):
    """Long rounded shape from below the thing to the end of its shadow; the uv are its distance from the middle line."""
    wide, high = SIZES[name]
    long = high * SUN_FLAT / SUN[1]
    vertices = array("f")
    ends = [math.pi * k / SIDES for k in range(SIDES + 1)]
    around = [(-math.cos(a), long, math.sin(a)) for a in ends] + [(math.cos(a), 0, -math.sin(a)) for a in ends]
    for (s0, z0, t0), (s1, z1, t1) in zip(around, around[1:] + around[:1]):
        for z, s, t in ((z0, 0, 0), (z0, s0, t0), (z1, s1, t1), (z0, 0, 0), (z1, s1, t1), (z1, 0, 0)):
            vertices.extend((s * wide, 0, z + t * wide, 0, 1, 0, s, t))
    return vertices


def ground_color(terrain, x, z, brush=0):
    """Colour which tells the shader about the ground of a shadow: its grass, the brush, its light on 16 levels."""
    size = terrain.cell_m
    sun, sky = corner_light(terrain, round(x / size), round(z / size))
    i, j = int(x / size), int(z / size)
    u, v = x / size - i, z / size - j
    soil = sum(terrain.soil(i + a, j + b) * (u if a else 1 - u) * (v if b else 1 - v) for a in (0, 1) for b in (0, 1))
    return f"#{20 + round(12 * soil):02X}{round(10 * brush):02X}{16 * round(15 * sun) + round(15 * sky):02X}"


def lean(terrain, x, z):
    """Turn which lays a thing along the slope."""
    y, step = terrain.height(x, z), .4
    return tilt((terrain.height(x + step, z) - y) / step, (terrain.height(x, z + step) - y) / step)


def tilt(dx, dz):
    """The same from the slopes along x and z."""
    turn = math.sin(math.atan(dz) / -2), 0., math.sin(math.atan(dx) / 2), 1.
    long = math.sqrt(sum(v * v for v in turn))
    return tuple(v / long for v in turn)


def lean_to_end(terrain, x, z, name):
    """The same for a shadow alone, whose end stays on the ground where the slope changes under it, as on a bank."""
    y, long, step = terrain.height(x, z), sum(SIZES[name]) * SUN_FLAT / SUN[1], .25
    flat = math.hypot(SUN[0], SUN[2])
    a, b = -SUN[0] / flat, -SUN[2] / flat
    ahead = (terrain.height(x + a * long, z + b * long) - y) / long
    side = (terrain.height(x + b * step, z - a * step) - terrain.height(x - b * step, z + a * step)) / (2 * step)
    return tilt(a * ahead + b * side, b * ahead - a * side)


def shadow_place(terrain, x, z, scale=1., turn=None):
    """The 8 numbers of a copy."""
    return x, terrain.height(x, z) + LIFT, z, scale, *product(turn or lean(terrain, x, z), AWAY)
