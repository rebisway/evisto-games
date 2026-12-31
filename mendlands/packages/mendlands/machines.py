"""The old loader: it is repaired where it was left, then somebody drives it to move the rubble of a heap where the player wants it."""
import math

from .agents import WALK
from .chores import Chore
from .clock import MINUTES_PER_TICK
from .road import near
from .ruins import RUINS

LOADER = next(n for n, ruin in enumerate(RUINS) if ruin.kind == "loader")
HEAPS = tuple(n for n, ruin in enumerate(RUINS) if ruin.kind == "heap")
SEARCHED = {n: kits for n, ruin in enumerate(RUINS) if (kits := {"workshop": 2, "office": 0, "truck": 0, "wagon": 0}.get(ruin.kind)) is not None}      # ruins with something left in them: mechanical kits
KITS = 4                    # mechanical kits the repair takes
REPAIR, SEARCH = 280, 60    # effort, against the speed of the tools, see agents.TOOLS
STINT = 35                  # effort done before looking for something else
AWAY = 4.6                  # metres from the middle of the loader to who repairs it
FAST = 3                    # times as fast as somebody on foot
BUCKET = 2.                 # m³ in a load
LOADING, DUMPING = 10, 4    # minutes
HEAP = 45.                  # m³ in a heap when the game begins
SHAPED = 6.                 # m³ dumped before the relief changes
WIDE = 5.                   # metres around the middle of a mound
CLEAR = 2.8                 # metres between its foot and the loader
STEEPEST = .35              # slope of the ground a mound can be on
DELIVERY = 60               # kg of gravel which a load gives to a store
PARKING = 2.                # metres before a garage
EARLY = 9.5                 # hour until which somebody leaves for a place too far to come back from at noon


class Search(Chore):
    """A look into an old building."""
    kg, tool_for = SEARCH, None

    def __init__(self, machines, number, x, z):
        self.machines, self.number, self.x, self.z = machines, number, x, z
        self.faces = RUINS[number].x, RUINS[number].z

    def pack(self):
        return ["search", self.number, self.x, self.z]

    def begin(self):
        self.machines.busy.add(self.number)

    def give_up(self):
        self.machines.busy.discard(self.number)

    def finish(self):
        self.give_up()
        self.machines.found(self.number)


class Repair(Chore):
    """A part of the repair of the loader."""
    tool_for = "build"

    def __init__(self, machines, x, z, kg=STINT):
        self.machines, self.x, self.z, self.kg = machines, x, z, kg
        self.faces = machines.x, machines.z

    def pack(self):
        return ["repair", self.x, self.z, self.kg]

    def begin(self):
        self.machines.under_way += self.kg

    def give_up(self):
        self.machines.under_way -= self.kg

    def finish(self):
        self.give_up()
        self.machines.mend(self.kg)


class Drive(Chore):
    """A working day in the cab. It ends when the loader is parked again."""

    def __init__(self, machines):
        self.machines = machines
        self.x, self.z = machines.beside(machines.x, machines.z, 2.4) or (machines.x, machines.z)

    @property
    def kg(self):
        return 0 if self.machines.phase == "parked" else math.inf

    def pack(self):
        return ["drive"]

    def begin(self):
        self.machines.driver = True

    def give_up(self):
        self.machines.driver, self.machines.phase, self.machines.route = False, "parked", None

    finish = give_up


class Machines:
    def __init__(self, town):
        self.town = town
        ruin = RUINS[LOADER]
        self.x, self.z, self.heading = ruin.x, ruin.z, ruin.turn
        self.kits = 0               # in the camp
        self.wanted = set()         # ruins to be searched
        self.searched = set()
        self.busy = set()           # those somebody searches
        self.ordered = False        # the repair
        self.done, self.under_way = 0, 0        # effort of the repair
        self.driver = False         # somebody is in the cab or on the way to it
        self.phase = "parked"       # then "heap", "load", "carry", "dump" and "home"
        self.route, self.along, self.before, self.wait = None, 0., 0., 0
        self.load = 0.              # m³ in the bucket
        self.target = None          # (x, z) of the mound, or None: the gravel goes to the stores
        self.digging = False        # the player wants the rubble moved
        self.heaps = dict.fromkeys(HEAPS, HEAP)
        self.moved = 0.             # m³ since the beginning
        self.mounds = []            # (x, z) of those which were begun
        self.waiting = 0.           # m³ dumped which the relief does not show yet
        self.news = None

    # --- orders of the player

    @property
    def works(self):
        """Whether the loader runs again."""
        return self.done >= REPAIR

    def search(self, number, wanted=True):
        if number in SEARCHED and number not in self.searched and number not in self.town.gone_ruins:
            (self.wanted.add if wanted else self.wanted.discard)(number)

    def order(self, wanted=True):
        """Have the loader repaired. Why it cannot be, or None."""
        if wanted and not self.done and not self.ordered:
            if self.kits < KITS:
                return "kits_lacking"
            self.kits -= KITS
        self.ordered = wanted or bool(self.done)
        if not wanted and not self.done:
            self.kits += KITS
        return None

    def refusal(self, x, z):
        """Why no mound can be made there, or None."""
        town, cell = self.town, self.town.terrain.cell(x, z)
        if not cell or not 15 < x < town.terrain.size_m - 15 or not 15 < z < town.terrain.size_m - 15:
            return "outside"
        if town.terrain.slope(cell) > STEEPEST:
            return "steep_basin"
        if town.soil.soiled(x, z):
            return "soiled"
        if any(math.dist((x, z), point) < reach + 2 for reach, points in town.standing for point in points):
            return "taken"
        if near(x, z, WIDE):
            return "on_road"
        if any(math.dist((x, z), (a, b)) < WIDE + radius for a, b, radius in town.solids):
            return "taken"
        return "far_away" if town.paths.far((x, z)) == math.inf else None

    def dump_at(self, target):
        """Have the rubble moved to a point, or to the stores when it is None. Why it cannot be, or None."""
        if not self.works:
            return "no_loader"
        if target and (refused := self.refusal(*target)):
            return refused
        self.show_mound()
        self.target, self.digging = target, True
        return None

    # --- work of the inhabitants

    def to_do(self, agent, tools):
        """Something to do for the machines, or None."""
        for number in sorted(self.wanted - self.busy - set(self.town.gone_ruins)):
            ruin = RUINS[number]
            if self.in_reach(agent, stand := self.beside(ruin.x, ruin.z, 5.)):
                return Search(self, number, *stand)
        if self.ordered and self.done + self.under_way < REPAIR and any("build" in tasks for tasks in tools.values()):
            if self.in_reach(agent, stand := self.beside(self.x, self.z, AWAY, self.under_way // STINT)):
                return Repair(self, *stand, min(STINT, REPAIR - self.done - self.under_way))
        if self.digging and not self.driver and self.heap is not None and self.in_reach(agent, self.beside(self.x, self.z, 2.4)):
            return Drive(self)
        return None

    def in_reach(self, agent, place):
        """Whether it is worth leaving for a place now: what is far asks for a whole day."""
        paths, hour = self.town.paths, self.town.hour
        return bool(place) and paths.far(place) < math.inf and (paths.far(place) < 100 or hour < EARLY or math.dist((agent.x, agent.z), place) < 60 and hour < 17)

    def beside(self, x, z, away, turn=0):
        """Where one stands next to a point."""
        for step in range(12):
            for k in range(8):
                a = (k + 3 * turn) * math.tau / 8
                point = x + (away + .7 * step) * math.sin(a), z + (away + .7 * step) * math.cos(a)
                if self.town.paths.far(point) < math.inf:
                    return point
        return None

    def found(self, number):
        self.wanted.discard(number)
        self.searched.add(number)
        self.kits += SEARCHED[number]
        kind = RUINS[number].kind
        self.town.papers.find(kind)
        self.town.hoist.winch |= kind == "truck"
        self.town.hoist.tub |= kind == "wagon"
        self.news = "searched_" + kind, 0

    def mend(self, effort):
        self.done = min(REPAIR, self.done + effort)
        if self.works:
            self.town.records["machines"] += 1
            self.news = "loader_runs", 0
            self.town.open_ground()

    # --- the loader

    @property
    def heap(self):
        """The nearest heap to where the rubble goes, or None when all are used."""
        left = [n for n, volume in self.heaps.items() if volume >= BUCKET and self.town.paths.far(self.mouth(n)) < math.inf]
        aim = self.target or (72., 88.)
        return min(left, key=lambda n: math.dist((RUINS[n].x, RUINS[n].z), aim), default=None)

    def mouth(self, number):
        """Where the loader fills its bucket."""
        return self.beside(RUINS[number].x, RUINS[number].z, 6.) or (RUINS[number].x, RUINS[number].z)

    @property
    def garage(self):
        return next((place for place in self.town.yard.places if place.built and place.kind == "garage"), None)

    @property
    def running(self):
        return self.phase != "parked"

    def place(self, part=1.):
        """(x, z, heading) between the last tick and this one."""
        if self.route:
            return self.route.at(self.before + (self.along - self.before) * part)
        return self.x, self.z, self.heading

    def step(self):
        """One tick of whoever drives."""
        driver = next((agent for agent in self.town.agents if isinstance(agent.item, Drive)), None)
        if driver is None or driver.state != "work":
            return
        if self.phase == "parked":
            self.leave_for("heap")
        if self.route:
            self.before = self.along
            if self.along < self.route.length:
                self.along = min(self.route.length, self.along + FAST * WALK)
                self.x, self.z, self.heading = self.route.at(self.along)
            else:
                self.route = None
                self.arrive()
        elif self.wait > 0:
            self.wait -= MINUTES_PER_TICK
        else:
            self.go_on()
        driver.x, driver.z, driver.heading = self.x, self.z, self.heading

    def leave_for(self, phase):
        """Drive to the next place of the round. Without a way there, the loader stops where it is."""
        heap = self.heap
        if phase == "heap" and (heap is None or not self.digging or self.town.hour >= 17):
            phase = "home"
        if phase == "home" and not self.garage:
            self.park()
            return
        goal = self.mouth(heap) if phase == "heap" else self.dump if phase == "carry" else self.garage.at(0, self.garage.plan.front + PARKING)
        self.phase, self.route = phase, self.town.paths.route((self.x, self.z), goal)
        self.along = self.before = 0.
        if not self.route:
            self.park()

    @property
    def dump(self):
        """Where the bucket is emptied."""
        if self.target is None:
            return self.town.yard.depot.front
        x, z = self.target
        return self.beside(x, z, WIDE + CLEAR) or self.target

    def arrive(self):
        if self.phase == "heap":
            self.phase, self.wait = "load", LOADING
            ruin = RUINS[self.heap] if self.heap is not None else None
        elif self.phase == "carry":
            self.phase, self.wait = "dump", DUMPING
            ruin = None
        else:
            self.park()
            return
        aim = (ruin.x, ruin.z) if ruin else self.target
        if aim:
            self.heading = math.atan2(aim[0] - self.x, aim[1] - self.z)

    def go_on(self):
        """The bucket is full, or empty."""
        if self.phase == "load":
            if (heap := self.heap) is not None:
                self.heaps[heap] -= BUCKET
                self.load = BUCKET
            self.leave_for("carry" if self.load else "home")
            return
        self.moved += self.load
        if self.target is None:
            store = next((place for place in self.town.yard.stores if place.room >= DELIVERY), None)
            if store:
                store.held["gravel"] = store.held.get("gravel", 0) + DELIVERY
            else:
                self.digging = False
        else:
            self.waiting += self.load
            if self.waiting >= SHAPED:
                self.show_mound()
        self.load = 0.
        self.leave_for("heap")

    def park(self):
        self.phase, self.route = "parked", None
        self.show_mound()

    def show_mound(self):
        """Raise the ground by what was dumped: a round mound, whose volume is exactly that."""
        if not self.waiting or not self.target:
            return
        terrain, (x, z) = self.town.terrain, self.target
        size = terrain.cell_m
        parts = {}
        for j in range(math.ceil((z - WIDE) / size), int((z + WIDE) / size) + 1):
            for i in range(math.ceil((x - WIDE) / size), int((x + WIDE) / size) + 1):
                away = math.dist((i * size, j * size), (x, z)) / WIDE
                if away < 1:
                    parts[i, j] = (1 - away * away) ** 2
        high = self.waiting / (size * size * sum(parts.values()))
        for (i, j), part in parts.items():
            terrain.raise_corner(i, j, high * part)
        self.town.nature.bare(x, z, WIDE)
        if self.target not in self.mounds:
            self.mounds.append(self.target)
        self.waiting = 0.

    # --- saved games

    def pack(self):
        return {"kits": self.kits, "wanted": sorted(self.wanted), "searched": sorted(self.searched), "ordered": self.ordered, "done": self.done,
                "place": [self.x, self.z, self.heading], "phase": self.phase, "route": self.route.points if self.route else None, "along": [self.along, self.before], "wait": self.wait,
                "load": self.load, "target": self.target, "digging": self.digging, "heaps": sorted(self.heaps.items()), "moved": self.moved, "mounds": self.mounds, "waiting": self.waiting}

    def restore(self, saved):
        from .navigation import Route
        self.kits, self.ordered, self.done = saved["kits"], saved["ordered"], saved["done"]
        self.wanted, self.searched = set(saved["wanted"]), set(saved["searched"])
        self.x, self.z, self.heading = saved["place"]
        self.phase, self.wait, self.load = saved["phase"], saved["wait"], saved["load"]
        self.route = Route([tuple(point) for point in saved["route"]]) if saved["route"] else None
        self.along, self.before = saved["along"]
        self.target = tuple(saved["target"]) if saved["target"] else None
        self.digging, self.moved, self.waiting = saved["digging"], saved["moved"], saved["waiting"]
        self.heaps = dict(saved["heaps"])
        self.mounds = [tuple(mound) for mound in saved["mounds"]]
        for mound in self.mounds:
            self.town.nature.bare(*mound, WIDE)
        if not self.wanted | self.searched <= SEARCHED.keys() or self.heaps.keys() != set(HEAPS) or min(self.heaps.values()) < 0:
            raise ValueError("Unknown machine")


def unpack(saved, town):
    name, *values = saved
    return {"search": Search, "repair": Repair, "drive": Drive}[name](town.machines, *values)
