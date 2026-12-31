"""What was left broken and runs again once the inhabitants have repaired it: the loader, the excavator, the old pump."""
import math

from .agents import WALK
from .chores import Chore
from .clock import MINUTES_PER_TICK
from .ruins import RUINS

STINT = 35                  # effort done before looking for something else
EARLY = 9.5                 # hour until which somebody leaves for a place too far to come back from at noon
EVENING = 17                # hour from which no new round begins


def number_of(kind):
    return next(n for n, ruin in enumerate(RUINS) if ruin.kind == kind)


class Repair(Chore):
    """A part of the repair of an engine."""
    tool_for = "build"

    def __init__(self, engine, x, z, kg=STINT):
        self.engine, self.x, self.z, self.kg = engine, x, z, kg
        self.faces = engine.x, engine.z

    def pack(self):
        return ["repair", self.x, self.z, self.kg, self.engine.name]

    def begin(self):
        self.engine.under_way += self.kg

    def give_up(self):
        self.engine.under_way -= self.kg

    def finish(self):
        self.give_up()
        self.engine.mend(self.kg)


class Drive(Chore):
    """A working day in the cab. It ends when the engine is parked again."""

    def __init__(self, engine):
        self.engine = engine
        self.x, self.z = engine.beside(engine.x, engine.z, 2.4) or (engine.x, engine.z)

    @property
    def kg(self):
        return 0 if self.engine.phase == "parked" else math.inf

    def pack(self):
        return ["drive", self.engine.name]

    def begin(self):
        self.engine.driver = True

    def give_up(self):
        self.engine.driver = False
        self.engine.park()

    finish = give_up


class Engine:
    """Something to repair where it was left, against mechanical kits. Those with a cab then follow their driver."""
    name = ""               # kind of its ruin, also in the saved games
    needs = 4               # mechanical kits the repair takes
    effort = 280            # of the repair, against the speed of the tools, see agents.TOOLS
    away = 4.6              # metres from its middle to who repairs it
    fast = 3                # times as fast as somebody on foot

    def __init__(self, town):
        self.town, self.number = town, number_of(self.name)
        ruin = RUINS[self.number]
        self.x, self.z, self.heading = ruin.x, ruin.z, ruin.turn
        self.ordered = False                    # the repair
        self.done, self.under_way = 0, 0        # effort of the repair
        self.driver = False                     # somebody is in the cab or on the way to it
        self.phase = "parked"
        self.route, self.along, self.before, self.wait = None, 0., 0., 0

    @property
    def works(self):
        """Whether it runs again."""
        return self.done >= self.effort

    @property
    def running(self):
        return self.phase != "parked"

    # --- the repair

    def order(self, wanted=True):
        """Have it repaired. Why it cannot be, or None."""
        stock = self.town.machines
        if wanted and not self.done and not self.ordered:
            if stock.kits < self.needs:
                return "kits_lacking"
            stock.kits -= self.needs
        elif not wanted and not self.done and self.ordered:
            stock.kits += self.needs
        self.ordered = wanted or bool(self.done)
        return None

    def to_repair(self, agent, tools):
        """A part of the repair somebody can do now, or None."""
        if self.ordered and self.done + self.under_way < self.effort and any("build" in tasks for tasks in tools.values()):
            if self.in_reach(agent, stand := self.beside(self.x, self.z, self.away, self.under_way // STINT)):
                return Repair(self, *stand, min(STINT, self.effort - self.done - self.under_way))
        return None

    def mend(self, effort):
        self.done = min(self.effort, self.done + effort)
        if self.works:
            self.start()
            self.town.open_ground()

    def start(self):
        """It has just been repaired."""

    # --- where it is

    def in_reach(self, agent, place):
        """Whether it is worth leaving for a place now: what is far asks for a whole day."""
        paths, hour = self.town.paths, self.town.hour
        return bool(place) and paths.far(place) < math.inf and (paths.far(place) < 100 or hour < EARLY or math.dist((agent.x, agent.z), place) < 60 and hour < EVENING)

    def beside(self, x, z, away, turn=0):
        """Where one stands next to a point."""
        for step in range(12):
            for k in range(8):
                a = (k + 3 * turn) * math.tau / 8
                point = x + (away + .7 * step) * math.sin(a), z + (away + .7 * step) * math.cos(a)
                if self.town.paths.far(point) < math.inf:
                    return point
        return None

    def place(self, part=1.):
        """(x, z, heading) between the last tick and this one."""
        if self.route:
            return self.route.at(self.before + (self.along - self.before) * part)
        return self.x, self.z, self.heading

    # --- the work

    def work(self):
        """One tick of whoever drives."""
        driver = next((agent for agent in self.town.agents if isinstance(agent.item, Drive) and agent.item.engine is self), None)
        if driver is None or driver.state != "work":
            return
        if self.phase == "parked":
            self.leave()
        if self.route:
            self.before = self.along
            if self.along < self.route.length:
                self.along = min(self.route.length, self.along + self.fast * WALK)
                self.x, self.z, self.heading = self.route.at(self.along)
            else:
                self.route = None
                self.arrive()
        elif self.wait > 0:
            self.wait -= MINUTES_PER_TICK
        else:
            self.go_on()
        driver.x, driver.z, driver.heading = self.x, self.z, self.heading

    def drive_to(self, phase, goal):
        """Without a way there, it stops where it is."""
        self.phase, self.route = phase, self.town.paths.route((self.x, self.z), goal)
        self.along = self.before = 0.
        if not self.route:
            self.park()

    def leave(self):
        """Begin the day."""

    def arrive(self):
        """The end of the way is reached."""

    def go_on(self):
        """What took some time is over."""

    def park(self):
        self.phase, self.route = "parked", None

    # --- saved games

    def pack(self):
        return {"ordered": self.ordered, "done": self.done, "place": [self.x, self.z, self.heading], "phase": self.phase,
                "route": self.route.points if self.route else None, "along": [self.along, self.before], "wait": self.wait}

    def restore(self, saved):
        from .navigation import Route
        self.ordered, self.done = saved["ordered"], saved["done"]
        self.x, self.z, self.heading = saved["place"]
        self.phase, self.wait = saved["phase"], saved["wait"]
        self.route = Route([tuple(point) for point in saved["route"]]) if saved["route"] else None
        self.along, self.before = saved["along"]


class OldPump(Engine):
    """The motor pump left by the lake. Repaired, it is fitted to a pipe which climbs, see pipes.Pipes.motored."""
    name = "old_pump"
    needs, effort, away = 1, 70, 1.3

    def start(self):
        self.town.records["pump"] += 1
        self.town.pipes.changes += 1
        self.town.machines.news = "pump_runs", 0
