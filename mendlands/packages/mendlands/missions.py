"""The missions: each is a name and goals which are measured. They count in any order, whatever mission is shown.
Those of the quarry are here, those of the other lands in a module of their own."""
from dataclasses import dataclass
from importlib import import_module
import math
from typing import Callable

from .garden import AREA
from .land import here
from .nature import LIVING
from .plants import KINDS
from .reserve import ENOUGH

LARGE = 20.             # m³ a hollow holds at least to be counted
YOUNG = .3              # growth from which a tree makes a wood
SHADE = 1.6             # radius of the wood around a tree, against that of its crown


@dataclass(frozen=True)
class Goal:
    name: str
    target: float
    measure: Callable       # what the settlement has done of it
    unit: str = "count"     # name, in the texts, of how it is written
    natural: bool = False   # goes back with the nature until its mission is done


@dataclass(frozen=True)
class Mission:
    name: str
    goals: tuple = ()
    later: tuple = ()       # names of what the game cannot measure yet


def cleared(town):
    return sum(item.kg for item in town.items[:town.scattered] if item.gone)


def cleared_part(town):
    return 100 * cleared(town) / sum(item.kg for item in town.items[:town.scattered])


def built(kind):
    return lambda town: sum(place.kind == kind and place.built for place in town.yard.places)


def done(name):
    """What the inhabitants have done since the beginning, see Settlement.records."""
    return lambda town: town.records[name]


def hollows(town):
    return sum(basin.dug and basin.most >= LARGE for basin in town.terrain.basins)


def green(town):
    """(m² of meadow, m² of young wood): the living ground, outside and under the trees."""
    nature, terrain = town.nature, town.terrain
    if nature.green[0] != nature.version:
        size, wood = terrain.cell_m, set()
        for plant in nature.plants:
            if plant.kind in ("rock", "bush") or plant.grown < YOUNG:
                continue
            radius = SHADE * KINDS[plant.kind][1] * plant.size
            for j in range(max(0, math.ceil((plant.z - radius) / size)), min(terrain.cells, int((plant.z + radius) / size)) + 1):
                for i in range(max(0, math.ceil((plant.x - radius) / size)), min(terrain.cells, int((plant.x + radius) / size)) + 1):
                    if math.dist((i * size, j * size), (plant.x, plant.z)) < radius and nature.life[j * terrain.side + i] >= LIVING:
                        wood.add((i, j))
        living = sum(life >= LIVING for life in nature.life)
        nature.green = nature.version, size * size * (living - len(wood)), size * size * len(wood)
    return nature.green[1:]


def gained(town):
    """The same without what was already alive when the game began."""
    return tuple(max(0., now - first) for now, first in zip(green(town), town.first_green))


QUARRY = (
    Mission("first_camp", (Goal("cleared", 100, cleared, "kg"), Goal("water_found", 1, done("water_found")))),
    Mission("recover", (Goal("sorting", 1, built("sorting")), Goal("craft_shop", 1, built("craft_shop")), Goal("sorted", 200, done("sorted"), "kg"),
                        Goal("boards", 30, done("board"), "kg"), Goal("wheelbarrow", 1, done("wheelbarrow")))),
    Mission("road", (Goal("road_cleared", 100, lambda town: town.road.metres, "m"), Goal("road_firm", 40, lambda town: town.road.firm_metres, "m"),
                     Goal("market", 1, built("market")), Goal("exchange", 1, done("exchanges")))),
    Mission("pump", (Goal("hollow", 1, hollows), Goal("pump", 1, done("pump")), Goal("brought", 5, lambda town: town.pipes.brought, "m3"))),
    Mission("soiled", (Goal("surveyed", 570, lambda town: town.soil.area, "m2"), Goal("removed", 65, lambda town: town.soil.removed, "percent"),
                       Goal("healthy", 85, lambda town: town.soil.healthy, "percent"), Goal("treated", 100, done("treated"), "kg"))),
    Mission("machines", (Goal("machine", 1, done("machines")), Goal("garage", 1, built("garage")), Goal("rubble", 30, lambda town: town.machines.moved + town.machines.excavator.moved, "m3"),
                         Goal("tank", 1, done("raised")))),
    Mission("lake", (Goal("spring", 4, lambda town: len(town.lake.opened)), Goal("outlet", 100, lambda town: 100 * len(town.lake.firm) / len(here.OUTLET), "percent"),
                     Goal("shores", 400, lambda town: town.lake.held, "m2", True), Goal("water_clean", 3, lambda town: town.lake.good, "days", True))),
    Mission("feed", (Goal("beds", 4, lambda town: town.arrivals.beds - len(here.BEDS)), Goal("newcomers", 2, lambda town: len(town.agents) - len(here.BEDS)),
                     Goal("garden", 200, lambda town: AREA * len(town.yard.gardens), "m2"), Goal("harvest", 30, done("harvested"), "kg"))),
    Mission("life", (Goal("meadow", 1000, lambda town: green(town)[0], "m2", True), Goal("wood", 600, lambda town: green(town)[1], "m2", True),
                     Goal("animals", 3, lambda town: len(town.animals.present), "count", True),
                     Goal("rocks", ENOUGH, lambda town: town.reserve.area, "m2", True))),
    Mission("free", (Goal("waste", 90, cleared_part, "percent"), Goal("water_kept", 5, lambda town: town.lake.best, "days", True), Goal("needs", 5, lambda town: town.meals.fed, "days", True),
                     Goal("tidy", 2, done("taken_down")))))


def missions_of(land):
    """The missions of a land, in their order."""
    if land == "quarry":
        return QUARRY
    return import_module(f".missions_{land}", __package__).MISSIONS


class Missions:
    kind = "missions"       # name of their window, see Game.windows

    def __init__(self, town):
        self.town = town
        self.all = missions_of(here.name)
        self.playable = tuple(mission for mission in self.all if mission.goals)
        self.goals = {goal.name: goal for mission in self.all for goal in mission.goals}
        self.reached = set()    # names of goals
        self.news = None        # the mission which has just been done

    def step(self):
        """Look at what has been reached since the last tick."""
        for mission in self.playable:
            if self.is_done(mission):
                continue
            for goal in mission.goals:
                if goal.natural or goal.name not in self.reached:
                    (self.reached.add if goal.measure(self.town) >= goal.target else self.reached.discard)(goal.name)
            if self.is_done(mission):
                self.news = mission

    def is_done(self, mission):
        return bool(mission.goals) and all(goal.name in self.reached for goal in mission.goals)

    @property
    def done(self):
        return sum(map(self.is_done, self.playable))

    @property
    def count(self):
        return len(self.playable)

    @property
    def current(self):
        """The first mission which is not done, or None."""
        return next((mission for mission in self.playable if not self.is_done(mission)), None)

    @property
    def goal(self):
        """The first goal of this mission still to reach, or None."""
        mission = self.current
        return mission and next(goal for goal in mission.goals if goal.name not in self.reached)

    def progress(self, goal):
        """What is done of a goal, never more than its target."""
        return goal.target if goal.name in self.reached else min(goal.target, goal.measure(self.town))

    def pack(self):
        return sorted(self.reached)

    def restore(self, saved):
        """`saved` is None for a game from before the missions: what it has already done counts."""
        self.reached = {name for name in saved or () if name in self.goals}
        if saved is None:
            self.step()
            self.news = None
