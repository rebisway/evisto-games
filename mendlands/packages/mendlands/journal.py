"""The journal of the camp: a line for each great moment, the first time it happens, with a photograph, see photos.py."""
from dataclasses import dataclass
from importlib import import_module
import math
from typing import Callable

from .land import here
from .missions import built, cleared, green

EVERY = 10                  # ticks between two looks at what has changed


@dataclass(frozen=True)
class Moment:
    name: str               # "moment_" + name in the texts
    check: Callable         # whether it has come, for a world
    view: Callable          # x, z, metres, direction and slope in degrees of the photograph, for a town


def place_of(kind, away=22., pitch=20.):
    """A view of the first building of a kind, from its front."""
    def view(town):
        place = next((place for place in town.yard.places if place.kind == kind), town.depot)
        return place.x, place.z, away, math.degrees(place.turn) + 205, pitch
    return view


def at(x, z, away, yaw, pitch):
    return lambda town: (x, z, away, yaw, pitch)


def animal(name):
    return lambda world: world.settlement.animals.number(name) > 0


def first_tree(town):
    tree = next((plant for plant in town.plants if plant.kind != "rock"), None)
    return (tree.x, tree.z, 14., 35., 16.) if tree else (*here.FIRE, 26., 30., 18.)


def grove(town):
    trees = [plant for plant in town.plants if plant.kind not in ("rock", "bush")]
    x, z = (sum(getattr(plant, axis) for plant in trees) / len(trees) for axis in "xz") if trees else here.POND
    return x, z, 60., 40., 18.


def camp_view():
    return *here.FIRE, 62., 35., 22.


def lake_view():
    return here.POND[0], here.POND[1] + 4, 74., 20., 24.


def quarry():
    """The moments of the quarry."""
    return (Moment("arrival", lambda world: True, at(*camp_view())),
               Moment("dry_hollow", lambda world: True, at(*lake_view())),
               Moment("cleared", lambda world: cleared(world.settlement) >= 100, at(88., 108., 44., 35., 26.)),
               Moment("sorting", lambda world: built("sorting")(world.settlement) > 0, place_of("sorting")),
               Moment("craft_shop", lambda world: built("craft_shop")(world.settlement) > 0, place_of("craft_shop")),
               Moment("first_seed", lambda world: world.settlement.nature.trees > 0, first_tree),
               Moment("harvest", lambda world: world.settlement.records["harvested"] > 0, place_of("garden", 18., 24.)),
               Moment("newcomers", lambda world: len(world.settlement.agents) > 3, at(*here.FIRE, 20., 30., 17.)),
               Moment("road", lambda world: world.settlement.road.open, at(here.ROAD_WAY[2][0], here.ROAD_WAY[2][1], 60., 80., 24.)),
               Moment("exchange", lambda world: world.settlement.records["exchanges"] > 0, place_of("market")),
               Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
               Moment("fall", lambda world: world.settlement.lake.linked and world.settlement.lake.full, at(here.OUTFLOW[0], here.OUTFLOW[1] + 6, 30., 205., 12.)),
               Moment("healthy_soil", lambda world: world.settlement.soil.done, at(68., 152., 48., 20., 30.)),
               Moment("machine", lambda world: world.settlement.records["machines"] > 0, at(395., 335., 26., 60., 18.)),
               Moment("meadow", lambda world: green(world.settlement)[0] >= 500, grove),
               Moment("butterflies", animal("insects"), first_tree),
               Moment("birds", animal("birds"), grove),
               Moment("rabbits", animal("rabbits"), grove),
               Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
               Moment("fish", animal("fish"), at(here.POND[0], here.POND[1], 26., 40., 24.)),
               Moment("deer", animal("deer"), grove),
               Moment("herd", lambda world: world.settlement.records["tamed"] > 0, place_of("pen", 18., 24.)),
               Moment("fox", animal("foxes"), grove),
               Moment("contract", lambda world: world.settlement.records["contracts"] > 0, place_of("market")),
               Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
               Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*lake_view())))


def moments():
    """Those of the land which is played, in the order they are looked for."""
    return quarry() if here.name == "quarry" else import_module(f".story_{here.name}", __package__).moments()


class Journal:
    kind = "journal"        # name of its window, see Game.windows

    def __init__(self):
        self.entries = []           # [name, minute, view], the oldest first
        self.book = 0               # number which ties the photographs to this game
        self.fresh = []             # names of the entries without their photograph yet

    def watch(self, world):
        """Look for what has come since the last time."""
        known = {name for name, *_ in self.entries}
        for moment in moments():
            if moment.name not in known and moment.check(world):
                self.entries.append([moment.name, world.clock.minutes, [round(v, 1) for v in moment.view(world.settlement)]])
                self.fresh.append(moment.name)

    # --- saved games

    def pack(self):
        return [self.book, self.entries]

    def restore(self, saved):
        self.book, entries = saved
        names = {moment.name for moment in moments()}
        if any(name not in names or len(view) != 5 for name, _, view in entries):
            raise ValueError("Unknown moment")
        self.entries, self.fresh = [list(entry) for entry in entries], []

    def begin_late(self, world):
        """A game from before the journal: what has already happened is written on this day, without photographs."""
        self.watch(world)
        self.fresh = []
