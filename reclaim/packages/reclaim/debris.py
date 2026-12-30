"""Waste left on the ground of the quarry. The masses are whole kilograms, so that nothing is lost when they are added."""
from dataclasses import dataclass
import math
from random import Random

from .camp import FIRE

# kind: total kg, lightest and heaviest piece, number of looks
KINDS = {"mixed_waste": (1380, 4, 14, 2), "scrap_wood": (200, 8, 18, 2), "scrap_metal": (220, 6, 18, 2)}
# x, z, radius, share: access road, around the camp, way down, workshop, loader, bottom of the pits
SPOTS = ((92., 122., 15., .20), (88., 68., 13., .11), (36., 116., 12., .08), (124., 205., 16., .10), (432., 112., 20., .16),
         (392., 326., 17., .10), (205., 340., 40., .14), (345., 225., 32., .11))
FLAT = .4           # steepest cell where waste stays
CLEAR = 24.         # metres around the fire of the camp, already clean


@dataclass
class Item:
    id: int
    kind: str
    look: int
    x: float
    z: float
    turn: float
    kg: int
    marked: bool = False        # to be collected
    agent: int | None = None    # who took charge of it
    gone: bool = False


def masses(total, low, high, rng):
    """Whole masses between two bounds, which add up to the total."""
    found = []
    while total:
        kg = min(total, rng.randint(low, high))
        if 0 < total - kg < low:
            kg = total - low if total - low >= low else total
        found.append(kg)
        total -= kg
    return found


def scatter_debris(terrain, paths, seed):
    """The waste of the quarry, always within reach of a walker."""
    rng = Random(seed + 7)
    items = []
    for kind, (total, low, high, looks) in KINDS.items():
        for kg in masses(total, low, high, rng):
            while True:
                x0, z0, radius, _ = rng.choices(SPOTS, [spot[3] for spot in SPOTS])[0]
                away, turn = radius * rng.random() ** .7, rng.uniform(0, 2 * math.pi)
                x, z = x0 + away * math.sin(turn), z0 + away * math.cos(turn)
                if (math.dist((x, z), FIRE) > CLEAR and terrain.slope(terrain.cell(x, z)) < FLAT
                        and paths.far((x, z)) < math.inf):
                    break
            items.append(Item(len(items), kind, rng.randrange(looks), x, z, rng.uniform(0, 2 * math.pi), kg))
    return items
