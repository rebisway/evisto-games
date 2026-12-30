"""What the camp has learned by doing. It is never lost, and opens the improvements of the buildings."""
from dataclasses import dataclass

from .improvements import IMPROVEMENTS
from .missions import Goal, built, done
from .places import LOT


@dataclass(frozen=True)
class Knowledge:
    name: str
    goals: tuple        # all to be reached, in any order

    @property
    def opens(self):
        """The buildings which can then be improved."""
        return [kind for kind, better in IMPROVEMENTS.items() if better.knowledge == self.name]


def buildings(town):
    return sum(place.built and place.kind not in ("depot", "works") for place in town.yard.places)


def catches(town):
    """What gathers water: hollows and rain sheets."""
    return sum(basin.dug for basin in town.terrain.basins) + len(town.yard.sheets)


KNOWLEDGE = (Knowledge("crafts", (Goal("first_lot", LOT, done("sorted"), "kg"), Goal("craft_shop", 1, built("craft_shop")))),
             Knowledge("building", (Goal("two_buildings", 2, buildings),)),
             Knowledge("water_lore", (Goal("catch", 1, catches), Goal("filter", 1, done("filter")))))
LATER = "botany", "energy", "mechanics"         # names of what the game does not have yet


class Learned:
    kind = "knowledge"      # name of its window, see Game.windows

    def __init__(self, town):
        self.town = town
        self.known = set()
        self.news = None    # name of what has just been learned

    def step(self):
        for knowledge in KNOWLEDGE:
            if knowledge.name not in self.known and all(goal.measure(self.town) >= goal.target for goal in knowledge.goals):
                self.known.add(knowledge.name)
                self.news = knowledge.name

    def progress(self, knowledge, goal):
        return goal.target if knowledge.name in self.known else min(goal.target, goal.measure(self.town))

    def restore(self, saved):
        """`saved` is None for a game from before the knowledge: what it has already done counts."""
        self.known = {knowledge.name for knowledge in KNOWLEDGE if knowledge.name in (saved or ())}
        if saved is None:
            self.step()
            self.news = None
