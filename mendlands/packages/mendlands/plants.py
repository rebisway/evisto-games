"""The trees, bushes and boulders of the map, and the shade they give."""
from dataclasses import dataclass
import math
from random import Random

from .land import here
from .terrain import SUN, smooth

LOOKS = 3                   # models of each kind
# height of the middle of the crown, its radius, and the radius of the trunk, in metres for a size of 1
KINDS = {"oak": (6.0, 4.0, .34), "birch": (7.0, 2.5, .17), "pine": (8.2, 2.7, .24), "spruce": (4.6, 2.2, .20), "bush": (.8, 1.25, 0.), "rock": (.3, 1.1, .85)}
# days from the seed to the full size, more or less with the water around, see nature.py
DAYS = {"oak": 16., "birch": 8., "pine": 11., "spruce": 12., "bush": 4.}
SPROUT = .05                # part of its full size of a plant which comes out of the ground
TURN = .45                  # the shade inside a crown is made for a tree which is not turned
ROCKS = 16                  # boulders along the shore of the hollow
OLD = 15                    # plants of each refuge
BUCKET = 8.                 # metres along the side of the squares which know the crowns above them


@dataclass
class Plant:
    kind: str
    look: int
    x: float
    z: float
    full: float             # size when it is grown up
    turn: float
    age: float = 0.         # days, longer or shorter than those of the game
    y: float = 0.           # of the ground
    wet: float = -1.        # days left to live on the water of a bucket or of a shower; below 0 when nobody waters it
    dry: float = 0.         # days without water in a dry spell, see nature.py
    size: float = 0.        # now

    def __post_init__(self):
        self.follow_age()

    def follow_age(self):
        self.size = self.full * (SPROUT + (1 - SPROUT) * self.grown)

    @property
    def grown(self):
        """From 0, just out of the ground, to 1."""
        return smooth(-.12, 1, self.age / DAYS[self.kind]) if self.kind in DAYS else 1.

    @property
    def ripe(self):
        """Whether it gives seeds."""
        return self.kind in DAYS and self.age >= DAYS[self.kind]


def boulders(terrain, seed):
    """Rocks around the hollow, there from the beginning."""
    rng, found = Random(seed + 23), []
    while len(found) < ROCKS:
        turn, size = rng.uniform(0, math.tau), .35 + .9 * rng.random() ** 2

        def under(r):
            return here.LEVEL - terrain.height(here.POND[0] + r * math.cos(turn), here.POND[1] + r * math.sin(turn))
        away = next((r for r in range(4, 40) if under(r) < rng.uniform(-.25, .25)), 40)
        x, z = here.POND[0] + away * math.cos(turn), here.POND[1] + away * math.sin(turn)
        if all(math.dist((x, z), (other.x, other.z)) > .9 * (size + other.size) for other in found):
            found.append(Plant("rock", rng.randrange(LOOKS), x, z, size, rng.uniform(0, math.tau), y=terrain.height(x, z)))
    return found


def groves(terrain, seed):
    """The plants of the places which are still alive when the game begins: grown up, of all kinds."""
    rng, found = Random(seed + 41), []
    for middle in here.REFUGES:
        for n in range(OLD):
            for _ in range(200):
                away, turn = here.ALIVE * math.sqrt(rng.random()), rng.uniform(0, math.tau)
                x, z, kind = middle[0] + away * math.cos(turn), middle[1] + away * math.sin(turn), ("oak", "spruce", "pine", "birch", "bush")[n % 5]
                if all(math.dist((x, z), (other.x, other.z)) > .42 * (KINDS[kind][1] + KINDS[other.kind][1]) for other in found) and terrain.slope(terrain.cell(x, z)) < .5:
                    found.append(Plant(kind, rng.randrange(LOOKS), x, z, rng.uniform(.8, 1.2), rng.uniform(-TURN, TURN), DAYS[kind] * rng.uniform(1.1, 1.5), terrain.height(x, z)))
                    break
    return found


def trunks(plants):
    """(x, z, radius) of what stops a walker."""
    return [(plant.x, plant.z, KINDS[plant.kind][2] * plant.size + .2) for plant in plants if KINDS[plant.kind][2] and plant.size > .3]


class Canopy:
    """The crowns between the sun and the ground."""

    def __init__(self, plants):
        self.squares = {}
        for plant in plants:
            if plant.kind == "rock" or plant.size < .15:
                continue
            high, radius, _ = (v * plant.size for v in KINDS[plant.kind])
            x, z, long = shadow(plant)
            for j in range(int((z - long) // BUCKET), int((z + long) // BUCKET) + 1):
                for i in range(int((x - long) // BUCKET), int((x + long) // BUCKET) + 1):
                    self.squares.setdefault((i, j), []).append((plant.x, plant.y + high, plant.z, radius))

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
                if light < .02:
                    break
        return light


def shadow(plant):
    """Middle and radius in metres of the shadow of a plant on the ground."""
    high, radius, _ = (v * plant.size for v in KINDS[plant.kind])
    return plant.x - high * SUN[0] / SUN[1], plant.z - high * SUN[2] / SUN[1], radius / SUN[1] + 1
