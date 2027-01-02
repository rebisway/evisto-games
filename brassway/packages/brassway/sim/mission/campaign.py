"""Scenario 1, missions 01.01 to 01.10, as data: steps which latch once seen in the state of the game."""
from collections import namedtuple

from ..documents import PAPERS
from ..freight import STAND
from ..level import LEVELS_HIGH
from ..locks import STOP

# `goal` is the point (x, y, z) where the guide stands while the step is the next one
Step = namedtuple("Step", "id done goal")

SITE, LEVER, WAGON = (2.5, 0., 4.), (-1.3, 0., 8.), (0., 0., 4.8)
BOILER = (-5.95, 0., 27.75)
WINCH, PIT, HEAD = (-4.5, 0., 27.75), (0., 0., 27.), (0., LEVELS_HIGH, 33.)
CRADLE, BUFFER, CART = (STAND[0], 0., STAND[1]), (-3.3, 0., 6.8), (-3., 0., 3.)


def _fitted(*parts):
    return lambda s: all(p in s.rail.lift.winch.fitted for p in parts)


def _low(s):
    return s.rail.cargo == "low"


def _rides(s):
    # Still on the platform: the chock which the ride asks for cannot be taken off from the seat
    lift = s.rail.lift
    return bool(s.ride and s.ride.seated and s.rail.aboard and lift.floor == "high" and lift.locked)


MISSIONS = (
    ("01_01", (Step("survey", lambda s: s.survey.done, SITE),
               Step("lever", lambda s: s.rail.locks.open("lever"), LEVER))),
    ("01_02", (Step("factory", lambda s: s.rail.front.edge == "factory", LEVER),
               Step("north", lambda s: s.rail.front.edge == "north", LEVER),
               Step("stop", lambda s: s.rail.locks.open("stop"), (0., 0., STOP)))),
    ("01_03", (Step("deck", lambda s: s.rail.aboard and s.rail.lift.floor == "low", PIT),
               Step("off", lambda s: _low(s), PIT))),
    ("01_04", (Step("transmission", _fitted("coupling", "reducer", "cable"), WINCH),
               Step("steam", lambda s: s.rail.lift.winch.boiler.running, BOILER),
               Step("raise", lambda s: s.rail.lift.height >= 1. and not s.rail.aboard, WINCH))),
    ("01_05", (Step("brake", _fitted("brake"), WINCH),
               Step("hold", lambda s: s.rail.lift.floor == "between" and not s.rail.lift.motion
                    and s.rail.lift.winch.braked, WINCH),
               Step("level", lambda s: s.rail.lift.floor == "high" and s.rail.lift.locked, HEAD))),
    ("01_06", (Step("chock", lambda s: s.rail.aboard and s.rail.freight.chocked, WAGON),
               Step("lifted", lambda s: s.rail.aboard and s.rail.freight.chocked and s.rail.lift.motion != 0, PIT))),
    ("01_07", (Step("loaded", lambda s: s.rail.freight.nacelle == "wagon" and s.rail.freight.strapped, CRADLE),
               Step("rides", _rides, PIT))),
    ("01_08", (Step("hangar", lambda s: s.rail.freight.nacelle == "hangar", HEAD),
               Step("back", _low, PIT))),
    ("01_09", (Step("crate", lambda s: s.rail.freight.received, BUFFER),
               Step("parked", lambda s: s.rail.freight.received and s.rail.freight.braked, BUFFER))),
    ("01_10", (Step("waiting", lambda s: s.rail.freight.received, BUFFER),
               Step("empty", lambda s: _low(s) and s.rail.freight.nacelle == "hangar" and s.rail.speed != 0., WAGON),
               Step("leaves", lambda s: s.rail.freight.tied and s.rail.freight.cart[1] < 5., CART))),
)


class Campaign:
    def __init__(self, index=0, done=(), read=()):
        self.index, self.done = index, set(done)
        self.read = set(read)       # names of the papers read

    @property
    def finished(self):
        return self.index >= len(MISSIONS)

    @property
    def mission(self):
        """(id, steps) of the current mission, the last one once finished."""
        return MISSIONS[min(self.index, len(MISSIONS) - 1)]

    @property
    def next(self):
        """The first step not yet done, or None."""
        return None if self.finished else next(s for s in self.mission[1] if s.id not in self.done)

    def update(self, simulation):
        """Latches the steps in their order. Returns the id of the mission just completed, or ""."""
        if self.finished:
            return ""
        name, steps = self.mission
        for step in steps:
            if step.id not in self.done:
                if not step.done(simulation):
                    return ""
                self.done.add(step.id)
        self.index, self.done = self.index + 1, set()
        return name

    def state(self):
        return {"index": self.index, "done": sorted(self.done), "read": sorted(self.read)}

    @classmethod
    def restore(cls, state):
        if not state:
            return cls()
        index, done = int(state["index"]), [str(d) for d in state["done"]]
        if not 0 <= index <= len(MISSIONS):
            raise ValueError("unknown mission")
        known = {s.id for s in MISSIONS[min(index, len(MISSIONS) - 1)][1]}
        return cls(index, [d for d in done if d in known], [n for n in map(str, state.get("read", ())) if n in PAPERS])
