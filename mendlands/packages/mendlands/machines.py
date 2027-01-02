"""The old loader, which somebody drives to move the rubble of a heap where the player wants it, and what the other machines share with it."""
import math

from .chores import Chore
from .energy import LEAST, Supply
from .engines import EVENING, Care, Drive, Engine, OldPump, Repair, Sawmill
from .excavator import Excavator
from .halls import Panels, halls
from .hauler import Hauler
from .land import here
from .road import near

KITS, REPAIR = Engine.needs, Engine.effort      # of the loader
SEARCH = 60                 # effort, against the speed of the hands, see agents.HANDS
BUCKET = 2.                 # m³ in a load
LOADING, DUMPING = 10, 4    # minutes
HEAP = 45.                  # m³ in a heap when the game begins
SHAPED = 6.                 # m³ dumped before the relief changes
WIDE = 5.                   # metres around the middle of a mound
CLEAR = 2.8                 # metres between its foot and the loader
STEEPEST = .35              # slope of the ground a mound can be on
DELIVERY = 60               # kg of gravel which a load gives to a store
PARKING = 2.                # metres before a garage


class Search(Chore):
    """A look into an old building."""
    kg, tool_for = SEARCH, None

    def __init__(self, machines, number, x, z):
        self.machines, self.number, self.x, self.z = machines, number, x, z
        self.faces = here.RUINS[number].x, here.RUINS[number].z

    def pack(self):
        return ["search", self.number, self.x, self.z]

    def begin(self):
        self.machines.busy.add(self.number)

    def give_up(self):
        self.machines.busy.discard(self.number)

    def finish(self):
        self.give_up()
        self.machines.found(self.number)


class Machines(Engine):
    """The loader. Its phases: "parked", "heap", "load", "carry", "dump" and "home"."""
    name = "loader"

    def __init__(self, town):
        super().__init__(town)
        self.excavator, self.pump = Excavator(town), OldPump(town)
        self.sawmill, self.panels, self.halls = Sawmill(town), Panels(town), halls(town)
        self.hauler = Hauler(town)
        self.engines = self, self.excavator, self.pump, self.sawmill, self.panels, self.hauler, *self.halls
        self.kits = here.START_KITS             # in the camp
        self.wanted = set()         # ruins to be searched
        self.searched = set()
        self.busy = set()           # those somebody searches
        self.load = 0.              # m³ in the bucket
        self.target = None          # (x, z) of the mound, or None: the gravel goes to the stores
        self.digging = False        # the player wants the rubble moved
        self.heaps = dict.fromkeys(here.HEAPS, HEAP)
        self.moved = 0.             # m³ since the beginning
        self.mounds = []            # (x, z) of those which were begun
        self.waiting = 0.           # m³ dumped which the relief does not show yet
        self.news = None

    # --- orders of the player

    @property
    def gone(self):
        """Numbers of the ruins which are none any more."""
        return [engine.number for engine in self.engines if engine.works and not engine.stays]

    def search(self, number, wanted=True):
        if number in here.SEARCHED and number not in self.searched and number not in self.town.gone_ruins:
            (self.wanted.add if wanted else self.wanted.discard)(number)

    def refusal(self, x, z):
        """Why no mound can be made there, or None."""
        town, cell = self.town, self.town.terrain.cell(x, z)
        if not cell or not 15 < x < town.terrain.size_m - 15 or not 15 < z < town.terrain.size_m - 15:
            return "outside"
        if town.zones.holds(x, z, WIDE) is not None:
            return "zone_closed"
        if town.terrain.slope(cell) > STEEPEST:
            return "steep_basin"
        if town.soil.soiled(x, z):
            return "soiled"
        if town.reserve.holds(x, z, WIDE):
            return "reserved"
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

    @property
    def waits(self):
        """Name, in the texts, of what an engine lacks to do what the player has asked, or None."""
        digger = self.excavator
        busy = [(self, self.digging and self.heap is not None), (digger, digger.digging and digger.next_basin() is not None), (self.hauler, self.hauler.hauling and self.town.mountain.ordered and self.town.mountain.left > 0)]
        for engine, wanted in busy:
            if engine.works and wanted and not engine.running and not engine.able:
                return "engine_worn_out" if engine.state <= 0 else "no_energy" if self.town.energy.stock < LEAST and not engine.supplied else None
        return None

    # --- work of the inhabitants

    def to_do(self, agent, tools):
        """Something to do for the machines, or None."""
        for number in sorted(self.wanted - self.busy - set(self.town.gone_ruins)):
            ruin = here.RUINS[number]
            if self.in_reach(agent, stand := self.beside(ruin.x, ruin.z, 5.)):
                return Search(self, number, *stand)
        for engine in self.engines:
            if repair := engine.to_repair(agent, tools) or engine.to_care(agent, tools):
                return repair
        if supply := self.town.energy.to_supply(agent):
            return supply
        if self.digging and self.able and not self.driver and not self.cared and self.heap is not None and self.in_reach(agent, self.beside(self.x, self.z, 2.4)):
            return Drive(self)
        digger = self.excavator
        if digger.wanted and self.in_reach(agent, self.beside(digger.x, digger.z, 2.4)):
            return Drive(digger)
        return None

    def to_haul(self, agent):
        """A day at the wheel of the lorry, or None."""
        lorry = self.hauler
        return Drive(lorry) if lorry.wanted and self.in_reach(agent, self.beside(lorry.x, lorry.z, 2.4)) else None

    def found(self, number):
        self.wanted.discard(number)
        self.searched.add(number)
        self.kits += here.SEARCHED[number]
        kind = here.RUINS[number].kind
        self.town.papers.find(kind)
        self.town.hoist.winch |= kind == "truck"
        self.town.hoist.tub |= kind == "wagon"
        self.news = "searched_" + kind, 0

    def start(self):
        self.town.records["machines"] += 1
        self.news = "loader_runs", 0

    # --- the loader

    @property
    def heap(self):
        """The nearest heap to where the rubble goes, or None when all are used."""
        left = [n for n, volume in self.heaps.items() if volume >= BUCKET and self.town.paths.far(self.mouth(n)) < math.inf]
        aim = self.target or here.HOME
        return min(left, key=lambda n: math.dist((here.RUINS[n].x, here.RUINS[n].z), aim), default=None)

    def mouth(self, number):
        """Where the loader fills its bucket."""
        return self.beside(here.RUINS[number].x, here.RUINS[number].z, 6.) or (here.RUINS[number].x, here.RUINS[number].z)

    @property
    def garage(self):
        return next((place for place in self.town.yard.places if place.built and place.kind == "garage"), None)

    def step(self):
        """One tick of all those who drive."""
        self.work()
        self.excavator.work()
        self.hauler.work()
        self.pump.step()

    def leave(self):
        self.leave_for("heap")

    def leave_for(self, phase):
        """Drive to the next place of the round. Without a way there, the loader stops where it is."""
        heap = self.heap
        if phase == "heap" and (heap is None or not self.digging or not self.able or self.town.hour >= EVENING):
            phase = "home"
        if phase == "home" and not self.garage:
            self.park()
            return
        goal = self.mouth(heap) if phase == "heap" else self.dump if phase == "carry" else self.garage.at(0, self.garage.plan.front + PARKING)
        self.drive_to(phase, goal)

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
            ruin = here.RUINS[self.heap] if self.heap is not None else None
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
        super().park()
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
        return {**super().pack(), "kits": self.kits, "wanted": sorted(self.wanted), "searched": sorted(self.searched), "excavator": self.excavator.pack(), "old_pump": self.pump.pack(), "sawmill": self.sawmill.pack(), **{engine.name: engine.pack() for engine in (self.panels, self.hauler, *self.halls)},
                "load": self.load, "target": self.target, "digging": self.digging, "heaps": sorted(self.heaps.items()), "moved": self.moved, "mounds": self.mounds, "waiting": self.waiting}

    def restore(self, saved):
        super().restore(saved)
        for engine in self.engines[1:]:
            if engine.name in saved:        # games from before them have them as ruins
                engine.restore(saved[engine.name])
        self.kits, self.load = saved["kits"], saved["load"]
        self.wanted, self.searched = set(saved["wanted"]), set(saved["searched"])
        self.target = tuple(saved["target"]) if saved["target"] else None
        self.digging, self.moved, self.waiting = saved["digging"], saved["moved"], saved["waiting"]
        self.heaps = dict(saved["heaps"])
        self.mounds = [tuple(mound) for mound in saved["mounds"]]
        for mound in self.mounds:
            self.town.nature.bare(*mound, WIDE)
        if not self.wanted | self.searched <= here.SEARCHED.keys() or self.heaps.keys() != set(here.HEAPS) or min(self.heaps.values(), default=0) < 0:
            raise ValueError("Unknown machine")


def unpack(saved, town):
    name, *values = saved
    machines = town.machines
    if name == "search":
        return Search(machines, *values)
    named = {engine.name: engine for engine in machines.engines}
    if name == "drive":
        return Drive(named[values[0] if values else "loader"])      # there was only the loader at first
    if name in ("care", "supply"):
        engine = named[values[0]]
        return Care(engine, *values[1:]) if name == "care" else Supply(town.energy, engine, *values[1:])
    x, z, kg, *engine = values
    return Repair(named[engine[0] if engine else "loader"], x, z, kg)
