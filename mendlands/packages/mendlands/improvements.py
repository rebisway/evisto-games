"""Better buildings: once the camp knows how, each can be improved once, without stopping its use."""
from dataclasses import dataclass

from .places import Place, Plan


@dataclass(frozen=True)
class Improvement:
    knowledge: str      # what the camp must know, see knowledge.py
    cost: dict          # kg of each kind
    effort: int         # against the speed of the tools, see agents.TOOLS


IMPROVEMENTS = {"storage": Improvement("building", {"board": 32, "scrap_metal": 16}, 140),
                "shelter": Improvement("building", {"board": 32, "scrap_metal": 14}, 160),
                "sorting": Improvement("crafts", {"board": 16, "scrap_metal": 18}, 120),
                "craft_shop": Improvement("crafts", {"board": 24, "scrap_metal": 16}, 140),
                "water_tower": Improvement("water_lore", {"board": 16, "scrap_metal": 24}, 160)}
ROOMIER = 4000          # kg an improved storage area holds
LARGER = 4.             # m³ in the drums of an improved tower
EASIER = {"sorting": 1.75, "craft_shop": 1.5}       # speed of the work there


class Works(Place):
    """The site of an improvement, on the building itself. It stays among the places once it is done."""

    def __init__(self, target, held=(), done=0):
        if target.kind not in IMPROVEMENTS:
            raise ValueError("Nothing to improve")
        better = IMPROVEMENTS[target.kind]
        plan = Plan(better.cost, better.effort, 0, (), target.plan.front, target.plan.half)
        super().__init__("works", target.x, target.z, target.turn, held, done, plan)
        self.target = target
        if self.built:
            improve(target)

    def build(self, effort):
        super().build(effort)
        if self.built:
            improve(self.target)


def improve(place):
    place.improved = True
    if place.kind == "storage":
        place.capacity = ROOMIER
    elif place.kind == "water_tower":
        place.tank.holds = LARGER


def ease(place):
    """How much faster one sorts or makes things there."""
    return EASIER.get(place.kind, 1.) if place.improved else 1.
