"""Waste left on the ground of the quarry. The masses are whole kilograms, so that nothing is lost when they are added."""
from dataclasses import dataclass
import math
from random import Random

from .land import here


# kind: lightest and heaviest piece in kg, number of looks. How much there is comes from the land
KINDS = {"mixed_waste": (4, 14, 2), "scrap_wood": (8, 18, 2), "scrap_metal": (6, 18, 2)}
# kinds which come from the sorting or the workshop; they are on the ground only when somebody had to put them down
LOOSE = "gravel", "organic_waste", "scrap_glass", "scrap_plastic", "scrap_rubber", "inert_residue", "board", "sand", "charcoal", "vegetables", "soiled_earth", "compost", "grain", "flour", "bread"
LOOKS = {**{kind: values[2] for kind, values in KINDS.items()}, **dict.fromkeys(LOOSE, 1)}
FLAT = .4           # steepest cell where waste stays
AT_HAND = 40        # kg at least of wood and of metal on the access road, whatever the relief: enough for the first areas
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
    ruin: int | None = None     # number of the ruin it still holds to

    @property
    def loose(self):
        """Whether it lies on the ground."""
        return not self.gone and self.ruin is None

    @property
    def task(self):
        """What a tool is for: its kind, or a ruin."""
        return self.kind if self.ruin is None else "ruin"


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
    for kind, (low, high, looks) in KINDS.items():
        spots = here.WOOD_SPOTS if kind == "scrap_wood" else here.WASTE_SPOTS
        near = AT_HAND if kind != "mixed_waste" else 0
        for kg in masses(here.WASTE[kind], low, high, rng):
            while True:
                x0, z0, radius, _ = spots[0] if near > 0 else rng.choices(spots, [spot[3] for spot in spots])[0]
                away, turn = radius * rng.random() ** .7, rng.uniform(0, 2 * math.pi)
                x, z = x0 + away * math.sin(turn), z0 + away * math.cos(turn)
                if (math.dist((x, z), here.FIRE) > CLEAR and terrain.slope(terrain.cell(x, z)) < FLAT
                        and paths.far((x, z)) < math.inf):
                    break
            near -= kg
            items.append(Item(len(items), kind, rng.randrange(looks), x, z, rng.uniform(0, 2 * math.pi), kg))
    return items
