"""Work in the wood: trees are felled for their timber, ripe ones give seeds. A stump holds the ground alive for some days,
which then goes back to the desert unless something else grows there."""
import math

from .chores import Chore
from .clock import MINUTES_PER_TICK
from .plants import KINDS

WOOD = {"oak": 70, "birch": 36, "pine": 48, "spruce": 44, "bush": 5}      # kg of a grown plant of size 1
BRANCHES = .15          # part of it which is only good for the gardens
LEAST = 1               # kg of the smallest one
EFFORT = 6, .5          # of a tree, then of each of its kg, against the speed of the saw, see agents.TOOLS
SEEDS = {"oak": 2, "birch": 3, "pine": 2, "spruce": 2, "bush": 3}         # collected at once
GIVES_AGAIN = 4.        # days before the same plant can give some again; meanwhile it sows nothing around
STUMP = 8.              # days a stump keeps the life of its ground, the second half less and less
ASIDE = 2.2, 3.8        # metres from the stump to the wood, then to the branches, where the trunk has fallen
FALLS = 12              # trees which fall at once in the picture, at most


def timber(plant):
    """kg of wood of a plant, as large as it is now."""
    return max(LEAST, round(WOOD[plant.kind] * plant.size ** 2))


class Fell(Chore):
    """A plant to cut."""
    tool_for = "fell"

    def __init__(self, forest, key, x, z):
        self.forest, self.key, self.x, self.z = forest, tuple(key), x, z
        plant = forest.plant(self.key)
        self.kg = EFFORT[0] + EFFORT[1] * (timber(plant) if plant else 0)
        self.faces = self.key

    def pack(self):
        return ["fell", self.key, self.x, self.z]

    def begin(self):
        self.forest.busy.add(self.key)

    def give_up(self):
        self.forest.busy.discard(self.key)

    def finish(self):
        self.give_up()
        self.forest.felled(self.key, math.atan2(self.key[0] - self.x, self.key[1] - self.z))


class Gather(Fell):
    """The seeds of a ripe plant to collect, by hand."""
    tool_for = None

    def __init__(self, forest, key, x, z):
        super().__init__(forest, key, x, z)
        self.kg = 14

    def pack(self):
        return ["gather", self.key, self.x, self.z]

    def finish(self):
        self.give_up()
        self.forest.gathered(self.key)


class Forest:
    def __init__(self, town):
        self.town = town
        self.marks = {"fell": set(), "gather": set()}       # places of the plants somebody has to see to
        self.busy = set()       # those somebody goes to
        self.stumps = []        # [x, z, size of the trunk, metres and strength of the life around, days left]
        self.falling = []       # (plant, heading) for the picture, the last ones
        self.quota = False      # no more is felled than what has grown
        self.stock = None       # kg of wood which stood at the last midnight
        self.grew = self.cut = 0        # kg which grew the day before, and which were felled today
        self.balance = 0        # days in a row at the end of which as much wood stood as the day before
        self.known = None, {}   # version of the plants, and each by its place

    @property
    def picked(self):
        """The plants which have given their seeds: days before they do again."""
        return self.town.nature.picked

    def plant(self, key):
        nature = self.town.nature
        if self.known[0] != (nature.version, len(nature.plants)):
            self.known = (nature.version, len(nature.plants)), {(plant.x, plant.z): plant for plant in nature.plants if plant.kind != "rock"}
        return self.known[1].get(key)

    # --- orders of the player

    def good(self, name, plant):
        """Whether this work can be done on a plant."""
        return plant.kind != "rock" and (name == "fell" or plant.ripe and (plant.x, plant.z) not in self.picked)

    def mark(self, name, a, b, radius, wanted=True):
        """Have the plants felled, or their seeds collected, closer than `radius` to the line between two points, or not any more."""
        marks = self.marks[name]
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = dx * dx + dz * dz or 1.
        for plant in self.town.plants:
            x, z = plant.x - a[0], plant.z - a[1]
            t = min(1., max(0., (x * dx + z * dz) / length))
            if math.hypot(x - t * dx, z - t * dz) < radius and self.good(name, plant):
                if wanted and name == "fell" and self.town.reserve.holds(plant.x, plant.z):
                    continue
                (marks.add if wanted else marks.discard)((plant.x, plant.z))
        if not wanted:
            for agent in self.town.agents:
                if isinstance(agent.item, Fell) and agent.item.key not in self.marks["gather" if isinstance(agent.item, Gather) else "fell"]:
                    self.town.release(agent)
                    agent.route, agent.state = None, "stuck"        # chooses again at the next tick

    def total(self, name):
        """kg of wood, or number of seeds, which are ordered."""
        plants = [plant for key in self.marks[name] if (plant := self.plant(key))]
        return sum(timber(plant) if name == "fell" else SEEDS[plant.kind] for plant in plants)

    # --- work of the inhabitants

    def to_do(self, agent, tools):
        """The nearest plant to see to, or None."""
        paths, machines = self.town.paths, self.town.machines
        for name, make in (("fell", Fell), ("gather", Gather)):
            if name == "fell" and not any("fell" in tasks for tasks in tools.values()) or name == "gather" and (agent.tool or agent.load):
                continue
            for key in sorted(self.marks[name] - self.busy, key=lambda key: (math.dist(key, (agent.x, agent.z)), key)):
                plant = self.plant(key)
                if plant is None or not self.good(name, plant):         # it has died, or was eaten
                    self.marks[name].discard(key)
                    continue
                if name == "fell" and self.quota and self.cut + timber(plant) > self.allowed:
                    continue
                away = .75 + KINDS[plant.kind][2] * plant.size
                around = [(key[0] + away * math.sin(k * math.tau / 8), key[1] + away * math.cos(k * math.tau / 8)) for k in range(8)]
                stand = min((point for point in around if paths.far(point) < math.inf), key=lambda point: math.dist(point, (agent.x, agent.z)), default=None)
                if stand and machines.in_reach(agent, stand):
                    return make(self, key, *stand)
        return None

    def felled(self, key, heading):
        """The tree lies there in pieces, its stump stays."""
        plant, town = self.plant(key), self.town
        self.marks["fell"].discard(key)
        self.marks["gather"].discard(key)
        self.picked.pop(key, None)
        if plant is None:
            return
        kg = timber(plant)
        self.cut += kg
        branches = round(BRANCHES * kg)
        radius, strength = town.nature.fell(plant)
        self.stumps.append([plant.x, plant.z, KINDS[plant.kind][2] * plant.size, radius, strength, STUMP])
        self.hold(self.stumps[-1])
        town.nature.renew(*key, radius)
        town.nature.settle()
        town.nature.refresh()
        along = [(key[0] + away * math.sin(heading), key[1] + away * math.cos(heading)) for away in ASIDE]
        lies = [point if town.paths.far(point) < math.inf else key for point in along]
        town.drop("scrap_wood", kg - branches, *lies[0])
        if branches:
            town.drop("organic_waste", branches, *lies[1])
        town.records["felled"] += 1
        self.falling = [*self.falling, (plant, heading)][-FALLS:]

    def gathered(self, key):
        plant = self.plant(key)
        self.marks["gather"].discard(key)
        if plant and self.good("gather", plant):
            self.town.nature.seeds[plant.kind] += SEEDS[plant.kind]
            self.town.records["seeds"] += SEEDS[plant.kind]
            self.town.records["seeds_" + plant.kind] += SEEDS[plant.kind]
            self.picked[key] = GIVES_AGAIN

    # --- time

    @staticmethod
    def place(stump):
        """Where its life comes from: a seed may be planted at the same place."""
        return stump[0] + .001, stump[1]

    @staticmethod
    def left(days):
        """Part of the life a stump still holds, by quarters."""
        return min(4, math.ceil(8 * days / STUMP)) / 4

    def hold(self, stump):
        *_, radius, strength, days = stump
        self.town.nature.quicken(self.place(stump), radius, strength * self.left(days))

    @property
    def allowed(self):
        """kg which the quota lets the camp fell in a day."""
        return max(0, self.grew)

    def count(self):
        """At midnight: weigh what stands."""
        stock = sum(timber(plant) for plant in self.town.plants if plant.kind not in ("rock", "bush"))
        if self.stock is not None:
            self.grew = stock - self.stock + self.cut
            self.balance = self.balance + 1 if stock and stock >= self.stock else 0
        self.stock, self.cut = stock, 0

    def step(self):
        if self.town.minutes % 1440 == 0:
            self.count()
        days, nature = MINUTES_PER_TICK / 1440, self.town.nature
        for key in list(self.picked):
            self.picked[key] -= days
            if self.picked[key] <= 0:
                del self.picked[key]
        faded = False
        for stump in list(self.stumps):
            before = self.left(stump[5])
            stump[5] = max(0., stump[5] - days)
            if self.left(stump[5]) != before:
                nature.reached.pop(self.place(stump), None)
                if stump[5] > 0:
                    self.hold(stump)
                else:
                    self.stumps.remove(stump)
                nature.renew(stump[0], stump[1], stump[3])
                faded = True
        if faded:
            nature.settle()
            nature.refresh()

    # --- saved games

    def pack(self):
        return [*(sorted(self.marks[name]) for name in ("fell", "gather")), self.stumps, [[*key, days] for key, days in self.picked.items()], [self.quota, self.stock, self.grew, self.cut, self.balance]]

    def restore(self, saved):
        fell, gather, stumps, picked, *counted = saved
        if counted:
            self.quota, self.stock, self.grew, self.cut, self.balance = counted[0]
        self.marks = {"fell": set(map(tuple, fell)), "gather": set(map(tuple, gather))}
        self.stumps = [list(stump) for stump in stumps]
        self.picked.update({(x, z): days for x, z, days in picked})
        for stump in self.stumps:
            self.hold(stump)
        if self.stumps:
            self.town.nature.settle()
            self.town.nature.refresh()

    def unpack(self, name, *values):
        """A chore of a saved game."""
        return (Fell if name == "fell" else Gather)(self, *values)
