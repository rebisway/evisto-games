"""What the inhabitants do piece by piece on a stretch of ground, once the player asks for it: the road, the soiled terrace."""
import math

from .chores import Chore, Water


class Ground:
    """A stretch of ground made of numbered pieces."""
    name = ""               # in the saved games
    kind, load = "", 0      # what is brought to a piece, and kg of it

    def __init__(self):
        self.ordered = False
        self.busy = set()       # pieces somebody works on
        self.changes = 0        # grows when it looks different

    def spot(self, number):
        """Where one stands to work on a piece."""

    def brings(self, number):
        """What is spread on a piece, and kg of it."""
        return self.kind, self.load

    def tasks(self):
        """(task, piece) in the order they are to be done; the task "spread" brings something there."""
        return ()

    def did(self, town, task, number):
        """A task is finished."""

    def next(self, town, tools):
        """Something to do there, or None. `tools` can be taken: name -> tasks."""
        if not self.ordered:
            return None
        for task, number in self.tasks():
            if number in self.busy or town.paths.far(self.spot(number)) == math.inf:
                continue
            if task == "spread":
                kind, load = self.brings(number)
                source = max((place for place in town.yard.places if place.built), key=lambda place: place.available(kind))
                if source.available(kind) >= load and kind not in town.yard.for_filter:
                    return Spread(town, self, number, source)
            elif not (tool := EFFORT[task][1]) or any(tool in tasks for tasks in tools.values()):
                return Work(town, self, task, number)
        return None

    def unpack(self, town, name, *values):
        """A chore of a saved game."""
        if name == "spread":
            return Spread(town, self, values[0], town.yard.places[values[1]], values[2])
        return Work(town, self, *values)


# of each task: kg of what hands or the tool collect in the same time, and what its tool is for, see agents.TOOLS
EFFORT = {"clear": (12, "dig"), "survey": (10, None), "dig_out": (14, "dig"), "pick": (30, "mixed_waste"), "glean": (30, None)}


class Work(Chore):
    """A task on a piece of ground."""

    def __init__(self, town, ground, task, number):
        self.town, self.ground, self.task, self.number = town, ground, task, number
        self.kg, self.tool_for = EFFORT[task]
        self.x, self.z = ground.spot(number)

    def pack(self):
        return ["ground", self.ground.name, self.task, self.number]

    def begin(self):
        self.ground.busy.add(self.number)

    def give_up(self):
        self.ground.busy.discard(self.number)

    def finish(self):
        self.give_up()
        self.ground.did(self.town, self.task, self.number)
        self.ground.changes += 1


class Spread(Water):
    """Something to take from a place, then to spread on a piece of ground."""
    kg = 16                 # of what hands sort in the same time

    def __init__(self, town, ground, number, source, full=False):
        self.town, self.ground, self.number, self.source, self.full = town, ground, number, source, full
        self.shore, (self.x, self.z) = source.front, ground.spot(number)
        self.kind, self.load = ground.brings(number)

    def pack(self):
        return ["spread", self.ground.name, self.number, self.town.yard.places.index(self.source), self.full]

    def begin(self):
        self.ground.busy.add(self.number)
        if not self.full:
            self.source.promise(self.kind, self.load)

    def fill(self):
        self.source.take(self.kind, self.load)
        self.full = True

    def give_up(self):
        """What was taken goes back where it comes from."""
        self.ground.busy.discard(self.number)
        kind, kg = self.kind, self.load
        if self.full:
            self.source.held[kind] = self.source.held.get(kind, 0) + kg
        else:
            self.source.keep(kind, kg)

    def finish(self):
        self.ground.busy.discard(self.number)
        self.ground.did(self.town, "spread", self.number)
        self.ground.changes += 1

