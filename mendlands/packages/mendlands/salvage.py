"""What a ruin gives when it is taken apart: pieces which hold to it at first, then lie next to it like other waste."""
from itertools import count
import math
from random import Random

from .debris import FLAT, KINDS, Item, masses
from .land import here
from .ruins import SOLID

# kg of scrap of each kind of ruin, metal unless it is told below; the others stay, with the text which tells why
YIELD = {"conveyor": 150, "wreck": 110, "truck": 190, "rolls": 60, "wagon": 70, "drums": 120, "silos": 160, "dead_tree": 24, "portal": 210, "burnt_tree": 32}
MATTER = {"dead_tree": "scrap_wood", "burnt_tree": "scrap_wood"}
KEPT = {"bucket_wheel": "monument", "loader": "to_repair", "excavator": "to_repair", "old_pump": "to_repair", "sawmill": "to_repair", "machine_hall": "to_repair", "sorting_hall": "to_repair", "lodging_hall": "to_repair", "old_panels": "to_repair", "old_mill": "to_repair", "sluice": "too_heavy", "old_barn": "to_repair", "forge": "to_repair", "school": "to_repair", "cenotaph": "monument", "hauler": "to_repair", "foundry": "monument", "chimney": "monument", "gasometer": "too_heavy", "crusher": "too_heavy",
        "office": "too_heavy", "workshop": "too_heavy", "heap": "gravel_later"}
LIGHTEST, HEAVIEST = 8, 16  # kg of a piece, which one person carries
ASIDE = .8, 2.4             # metres between the ruin and its pieces
PATIENT = 200               # places tried before one on a slope, or further away, will do


def pieces(terrain, paths, seed, first):
    """All the pieces, numbered from `first`, each where somebody can come and take it."""
    rng, items = Random(seed + 11), []
    for number, ruin in enumerate(here.RUINS):
        for kg in masses(YIELD.get(ruin.kind, 0), LIGHTEST, HEAVIEST, rng):
            x, z = beside(terrain, paths, ruin, rng)
            kind = MATTER.get(ruin.kind, "scrap_metal")
            items.append(Item(first + len(items), kind, rng.randrange(KINDS[kind][2]), x, z,
                              rng.uniform(0, math.tau), kg, ruin=number))
    return items


def beside(terrain, paths, ruin, rng):
    """A point next to a ruin where somebody can come: flat if there is one, always further and further away."""
    for tried in count():
        x, z, radius = rng.choice(SOLID[ruin.kind])
        away, turn = radius + (rng.uniform(*ASIDE) + .1 * max(0, tried - PATIENT)) / ruin.scale, rng.uniform(0, math.tau)
        x, z = ruin.place(x + away * math.sin(turn), z + away * math.cos(turn))
        if terrain.cell(x, z) and paths.far((x, z)) < math.inf and (terrain.slope(terrain.cell(x, z)) < FLAT or tried > PATIENT):
            return x, z
