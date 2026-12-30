"""The trees, bushes and boulders of the living ground, and the shade they give."""
from dataclasses import dataclass
import math
from random import Random

from .refuge import POND, REACH, depth
from .terrain import SUN, smooth

LOOKS = 3                   # models of each kind
# height of the middle of the crown, its radius, and the radius of the trunk, in metres for a size of 1
KINDS = {"oak": (6.0, 4.0, .34), "birch": (7.0, 2.5, .17), "pine": (8.2, 2.7, .24), "spruce": (4.6, 2.2, .20), "bush": (.8, 1.25, 0.), "rock": (.3, 1.1, .85)}
TURN = .45                  # the shade inside a crown is made for a tree which is not turned
WANTED = 380                # of them around the pond
# what the water reflects of each kind: middle and half height of the crown, its radius, its shape, 1 for a cone
MIRRORED = {"oak": (5.9, 3.2, 3.9, 0), "birch": (6.8, 4.2, 2.1, 0), "pine": (8.0, 2.8, 2.9, 0), "spruce": (5.3, 5.0, 2.4, 1), "bush": (.75, .75, 1.2, 0)}
ROCKS = 16                  # the first ones, along the shore
BUCKET = 8.                 # metres along the side of the squares which know the crowns above them


@dataclass
class Plant:
    kind: str
    look: int
    x: float
    z: float
    size: float
    turn: float


def grow(terrain, seed):
    """The plants of a new map, where the ground is alive. The view of the pond stays open from the camp."""
    rng, found = Random(seed + 23), []
    while len(found) < ROCKS:       # along the shore, half of them in the water
        turn, size = rng.uniform(0, math.tau), .35 + .9 * rng.random() ** 2
        away = next((r for r in range(4, 40) if depth(terrain, POND[0] + r * math.cos(turn), POND[1] + r * math.sin(turn)) < rng.uniform(-.25, .25)), 40)
        x, z = POND[0] + away * math.cos(turn), POND[1] + away * math.sin(turn)
        if all(math.dist((x, z), (other.x, other.z)) > .9 * (size + other.size) for other in found):
            found.append(Plant("rock", rng.randrange(LOOKS), x, z, size, rng.uniform(0, math.tau)))
    for _ in range(16000):
        if len(found) == WANTED:
            break
        x, z = POND[0] + rng.uniform(-REACH, REACH), POND[1] + rng.uniform(-REACH, REACH)
        cell = terrain.cell(x, z)
        if not cell or terrain.alive(x, z) < .35 or terrain.slope(cell) > .5 or depth(terrain, x, z) > -.12:
            continue
        away = math.hypot((x - POND[0]) / 1.5, z - POND[1])
        # towards the camp, in the south-west, a meadow with a few bushes
        open_ = smooth(.1, .8, (-.6 * (x - POND[0]) + .8 * (z - POND[1])) / (1.2 * away + 1))
        if rng.random() < .90 * open_ and away < 44:
            continue
        kind = rng.choices(tuple(KINDS), (3, 4 if away < 24 else 2, 2.5, 2 if away > 22 else .5, 6, 5 if away < 19 else .6))[0]
        size = rng.uniform(.65, 1.2) * (.8 if away < 19 else 1) if kind != "rock" else .3 + 1.1 * rng.random() ** 2.5
        reach = KINDS[kind][1] * size
        if any(math.dist((x, z), (other.x, other.z)) < .55 * (reach + KINDS[other.kind][1] * other.size) for other in found):
            continue
        found.append(Plant(kind, rng.randrange(LOOKS), x, z, size, rng.uniform(0, math.tau) if kind == "rock" else rng.uniform(-TURN, TURN)))
    return found


def mirrored(terrain, plants):
    """The plants around the pond as the water sees them, the nearest first: (x, middle, z, radius), (half height, kind, shape, trunk)."""
    near = sorted((plant for plant in plants if plant.kind in MIRRORED), key=lambda plant: math.dist((plant.x, plant.z), POND) - 3 * plant.size)
    found = []
    for plant in near:
        middle, half, radius, shape = MIRRORED[plant.kind]
        size = plant.size
        found.append(((plant.x, terrain.height(plant.x, plant.z) + middle * size, plant.z, radius * size),
                      (half * size, list(MIRRORED).index(plant.kind), shape, KINDS[plant.kind][2] * size)))
    return found


def trunks(plants):
    """(x, z, radius) of what stops a walker."""
    return [(plant.x, plant.z, KINDS[plant.kind][2] * plant.size + .2) for plant in plants if KINDS[plant.kind][2]]


class Canopy:
    """The crowns between the sun and the ground."""

    def __init__(self, terrain, plants):
        self.squares, self.mirrored = {}, mirrored(terrain, plants)
        for plant in plants:
            if plant.kind == "rock":
                continue
            high, radius, _ = (v * plant.size for v in KINDS[plant.kind])
            middle = plant.x, terrain.height(plant.x, plant.z) + high, plant.z
            # the shadow, along the ground
            x, z = plant.x - high * SUN[0] / SUN[1], plant.z - high * SUN[2] / SUN[1]
            long = radius / SUN[1] + 1
            for j in range(int((z - long) // BUCKET), int((z + long) // BUCKET) + 1):
                for i in range(int((x - long) // BUCKET), int((x + long) // BUCKET) + 1):
                    self.squares.setdefault((i, j), []).append((*middle, radius))

    def over(self, x, z):
        return self.squares.get((int(x // BUCKET), int(z // BUCKET)), ())

    def light(self, x, y, z):
        """Part of the sun which comes through the leaves, from 0 to 1."""
        light = 1.
        for cx, cy, cz, radius in self.over(x, z):
            dx, dy, dz = cx - x, cy - y, cz - z
            along = dx * SUN[0] + dy * SUN[1] + dz * SUN[2]
            if along > 0:
                far = math.sqrt(max(0., dx * dx + dy * dy + dz * dz - along * along)) / radius
                light *= 1 - .86 * (1 - smooth(.55, 1.12, far))
        return light
