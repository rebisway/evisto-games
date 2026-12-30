"""Grass, flowers and undergrowth of the worlds.

`world.grass` is the density: 0 for bare ground, 1 for tufts, 2 for thicker meadows, their flowers and their bushes.
`world.meadow(x, z, chance, lush)` tells what grows on a cell for a random number between 0 and 1: its ground, the
height of the shortest blades and the value read by the shader, or None. `lush` multiplies the share of the grass.
"""

import math

from .voxels import TUFTS

LUSH = 1.9                   # share of the grass of the thick meadows
SECOND = .6                  # share of the cells of the thick meadows with a second tuft
BUSHES = 7.                  # the higher, the fewer
BUSH = "undergrowth"         # name of the model, see models.CATALOG


def scatter(x, z):
    """Even random number of a cell, from 0 to 1: a plain product would draw rows."""
    seed = (x*0x1f1f1f1f ^ z*0x5f356495) & 0xffffffff
    seed = (seed ^ seed >> 15)*0x2c1b3c6d & 0xffffffff
    seed = (seed ^ seed >> 12)*0x297a2d39 & 0xffffffff
    return (seed ^ seed >> 15)/0x100000000


def tuft(vertices, x, y, z, tall, turn, reach, value):
    """Two crossed cards, whose faces are seen from both sides."""
    for angle in (.45+turn, -1.05+turn):     # never close to the z axis: the blades are cut along x
        a, b = reach*math.cos(angle), reach*math.sin(angle)
        corners = tuple((*corner, 0, 1, 0, TUFTS, value) for corner in
                        ((x-a, y, z-b), (x+a, y, z+b), (x+a, y+tall, z+b), (x-a, y+tall, z-b)))
        for corner in (0, 1, 2, 0, 2, 3):
            vertices.extend(corners[corner])


def tufts(world, vertices, chunk):
    """Fill the grass of a chunk by small steps."""
    if not world.grass:
        return
    size, thick = world.CHUNK, world.grass > 1
    lush = LUSH if thick else 1.
    for x in range(chunk[0]*size, (chunk[0]+1)*size):
        yield
        for z in range(chunk[1]*size, (chunk[1]+1)*size):
            found = world.meadow(x, z, scatter(x, z), lush)
            if found is None:
                continue
            y, low, value = found
            size_of, turn = scatter(z, x), .6*scatter(x+7, z)
            tuft(vertices, x+.5, y+1, z+.5, low+.38*size_of, turn, .52, value)
            if thick and scatter(x, z+13) < SECOND:
                side = math.tau*size_of
                tuft(vertices, x+.5+.24*math.cos(side), y+1, z+.5+.24*math.sin(side), low+.2*turn, .6-turn, .3, value)


def bushes(world, chunk):
    """Low bushes of a chunk, away from the sites: place, scale and turn."""
    if world.grass < 2:
        return
    size = world.CHUNK
    for x in range(chunk[0]*size, (chunk[0]+1)*size):
        for z in range(chunk[1]*size, (chunk[1]+1)*size):
            chance = scatter(x+31, z+17)*BUSHES
            if chance < 1. and world.wild(x, z):
                found = world.meadow(x, z, chance, 1.)
                if found:
                    yield (x+.5, found[0]+1, z+.5), .6+.55*scatter(z, x+5), math.pi*scatter(x, z+3)
