"""Work which is not on the ground: carrying from a place to another, building, digging, sorting, making, watering, laying pipes, pumping, boiling water, drinking.
Each stands for a piece of waste in what the inhabitants do: the same names tell the same things."""
import math

from .camp import CASK, COOK, FIRE
from .places import LOT
from .watering import BUCKET
from .workshop import RECIPES

STINT = 10              # effort of a building done before looking for something else


class Chore:
    agent, marked, gone, loose, ruin, tool_for = None, True, False, False, None, None
    by_fire = False

    def begin(self):
        """Keep for oneself what is needed."""

    def give_up(self):
        """The reverse."""

    @property
    def place(self):
        return self.x, self.z


class Haul(Chore):
    """Some kilograms to take from a place to another."""

    def __init__(self, kind, kg, source, target):
        self.kind, self.kg, self.source, self.target = kind, kg, source, target
        self.x, self.z = source.front

    def begin(self):
        self.source.promise(self.kind, self.kg)
        self.target.expect(self.kind, self.kg)

    def give_up(self):
        self.source.keep(self.kind, self.kg)
        self.target.forget(self.kind, self.kg)


class Build(Chore):
    """A part of the work on a site, from a point next to it."""
    tool_for = "build"

    def __init__(self, site, x, z, kg=STINT):
        self.site, self.x, self.z, self.kg = site, x, z, kg

    def begin(self):
        self.site.under_way += self.kg

    def give_up(self):
        self.site.under_way -= self.kg

    def finish(self):
        self.give_up()
        self.site.build(self.kg)


class Dig(Build):
    """The same on a basin."""
    tool_for = "dig"


class Water(Chore):
    """A bucket to fill at a place, then to pour at another."""
    kg = 8              # of what hands sort in the same time

    def __init__(self, watering, source, shore, place, full=False):
        self.watering, self.source, self.shore, self.full = watering, source, tuple(shore), full
        self.x, self.z = place

    def begin(self):
        self.watering.targets.append(self.place)

    def fill(self):
        self.source.pour(-BUCKET)
        self.full = True

    def give_up(self):
        """The water goes back where it comes from."""
        if self.full:
            self.source.pour(BUCKET)
        self.watering.targets.remove(self.place)

    def finish(self):
        self.watering.targets.remove(self.place)
        self.watering.soak(self.place)


class Boil(Water):
    """A pot to fill under the filter, then to boil on the fire. The cask is next to it."""
    kg, by_fire = 12, True

    def __init__(self, drinking, shore, place, full=False):
        self.drinking, self.shore, self.full = drinking, tuple(shore), full
        self.x, self.z = place

    def begin(self):
        self.drinking.boiling = True

    def fill(self):
        self.drinking.fill_pot()
        self.full = True

    def give_up(self):
        self.drinking.boiling = False
        if self.full:
            self.drinking.fill_pot(-1)

    def finish(self):
        self.drinking.boiling = False
        self.drinking.boiled()


class Drink(Chore):
    """Some water to drink at the cask."""
    kg = 4              # of what hands sort in the same time

    def __init__(self, drinking, drinker, x, z):
        self.drinking, self.drinker, self.x, self.z = drinking, drinker, x, z

    def finish(self):
        self.drinking.drink(self.drinker)


class Lay(Chore):
    """A piece of pipe to lay."""
    kg = 15             # of what hands sort in the same time

    def __init__(self, pipes, line, x, z):
        self.pipes, self.line, self.x, self.z = pipes, line, x, z

    def begin(self):
        self.line.under_way += 1

    def give_up(self):
        self.line.under_way -= 1

    def finish(self):
        self.give_up()
        self.line.done += 1
        self.pipes.changes += 1


class Pump(Chore):
    """Some water to bring with a pump."""
    kg = 20             # the same

    def __init__(self, pipes, line, x, z):
        self.pipes, self.line, self.x, self.z = pipes, line, x, z

    def begin(self):
        self.line.busy = True

    def give_up(self):
        self.line.busy = False

    def finish(self):
        self.give_up()
        self.pipes.pump(self.line)


class Sort(Chore):
    """A lot of mixed waste to sort by hand."""

    def __init__(self, site, kg=LOT):
        self.site, self.kg = site, kg
        self.x, self.z = site.front

    def begin(self):
        self.site.promise("mixed_waste", self.kg)
        self.site.busy = True

    def give_up(self):
        self.site.keep("mixed_waste", self.kg)
        self.site.busy = False

    def finish(self):
        self.site.busy = False
        self.site.sort(self.kg)


class Craft(Chore):
    """An order made at the workshop."""

    def __init__(self, site, name):
        self.site, self.name, self.kg = site, name, RECIPES[name].effort
        self.by_fire = RECIPES[name].by_fire
        self.x, self.z = COOK if self.by_fire else site.front

    def begin(self):
        for kind, kg in RECIPES[self.name].inputs.items():
            self.site.promise(kind, kg)
        self.site.busy, self.site.making = True, self.name

    def give_up(self):
        for kind, kg in RECIPES[self.name].inputs.items():
            self.site.keep(kind, kg)
        self.site.busy, self.site.making = False, None

    def finish(self):
        self.site.busy, self.site.making = False, None
        self.site.make(self.name)


def pack(chore, town):
    """A chore as a list of names and numbers."""
    places = town.yard.places
    if isinstance(chore, Boil):
        return ["boil", chore.shore, chore.place, chore.full]
    if isinstance(chore, Drink):
        return ["drink", chore.drinker.id, chore.x, chore.z]
    if isinstance(chore, Water):
        return ["water", town.watering.sources.index(chore.source), chore.shore, chore.place, chore.full]
    if isinstance(chore, (Lay, Pump)):
        return ["lay" if isinstance(chore, Lay) else "pump", town.pipes.lines.index(chore.line), chore.x, chore.z]
    if isinstance(chore, Dig):
        return ["dig", town.terrain.basins.index(chore.site), chore.x, chore.z, chore.kg]
    if isinstance(chore, Haul):
        return ["haul", chore.kind, chore.kg, places.index(chore.source), places.index(chore.target)]
    if isinstance(chore, Build):
        return ["build", places.index(chore.site), chore.x, chore.z, chore.kg]
    if isinstance(chore, Craft):
        return ["craft", places.index(chore.site), chore.name]
    return ["sort", places.index(chore.site), chore.kg]


def unpack(saved, town):
    places = town.yard.places
    name, *values = saved
    if name == "boil":
        return Boil(town.drinking, *values)
    if name == "drink":
        return Drink(town.drinking, town.agents[values[0]], *values[1:])
    if name == "water":
        return Water(town.watering, town.watering.sources[values[0]], *values[1:])
    if name in ("lay", "pump"):
        return (Lay if name == "lay" else Pump)(town.pipes, town.pipes.lines[values[0]], *values[1:])
    if name == "dig":
        return Dig(town.terrain.basins[values[0]], *values[1:])
    if name == "haul":
        kind, kg, source, target = values
        return Haul(kind, kg, places[source], places[target])
    return {"build": Build, "sort": Sort, "craft": Craft}[name](places[values[0]], *values[1:])


def facing(chore):
    """Heading of somebody at work on a place, None for the other works."""
    if getattr(chore, "by_fire", False):
        return math.atan2(FIRE[0] - chore.x, FIRE[1] - chore.z)
    if isinstance(chore, Drink):
        return math.atan2(CASK[0] - chore.x, CASK[1] - chore.z)
    if isinstance(chore, Pump):
        x, z, _ = chore.line.pump
        return math.atan2(x - chore.x, z - chore.z)
    site = getattr(chore, "site", None)
    return site and math.atan2(site.x - chore.x, site.z - chore.z)
