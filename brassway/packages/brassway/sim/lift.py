"""Goods lift of the Canal station: a guided platform as a state machine. No dependency on `ui`.

The platform is a frame that only moves up and down: what stands on it is located in that frame.
Commands return "" when done, else the reason of the refusal.
"""
from .level import HEIGHT, LANDING, LIFT_BAY, RADIUS
from .winch import Winch

LEVELS = {"low": 0., "high": LANDING}
SPEED = Winch().speed           # m/s, with the winch as first designed
DRIFT = 0.25                    # m/s, sinking of a platform left without brake
ALIGNED = 0.005                 # metres between the platform and a landing to count as level
# Rail joint -> level the platform must be locked at for the rails to be continuous
JOINTS = {"sill": "low", "head": "high"}
# Gates across the rails: south edge at the low level, north edge at the high one
EDGES = {"low": LIFT_BAY[2], "high": LIFT_BAY[3]}
GATES = {level: edge + 0.05 for level, edge in EDGES.items()}      # centre of the landing gate


GATE_TIME = 0.9               # seconds a gate takes to go up or down


class Lift:
    def __init__(self):
        self.height = self.previous = 0.        # of the floor of the platform, last two steps
        self.locked = True
        self.motion = 0                         # 1 going up, -1 going down
        self.last = "low"                       # landing it left last
        self.winch, self.laden = Winch(), False  # what drives it, whether the wagon is aboard
        self.hold = ""                          # why what is aboard is not ready to be lifted
        self.settle_gates()

    @property
    def floor(self):
        """"low", "high", or "between" when aligned with neither landing."""
        return next((name for name, y in LEVELS.items() if abs(self.height - y) <= ALIGNED), "between")

    @property
    def status(self):
        """"up", "down", "locked", "unlocked" or "stopped" between the landings."""
        if self.motion:
            return "up" if self.motion > 0 else "down"
        if self.floor == "between":
            return "stopped"
        return "locked" if self.locked else "unlocked"

    def open(self, level):
        """Whether the platform may be entered and left at that level."""
        return self.locked and self.floor == level

    def settle_gates(self):
        """Puts the gates where they belong, without moving them there."""
        # How far up each gate is, from 0 to 1, at the last two steps
        self.raised = {level: float(self.open(level)) for level in LEVELS}
        self.raised_before = dict(self.raised)

    def gate(self, level, alpha=1.):
        """How far up the gates of a level are between the last two steps, easing at both ends."""
        t = self.raised_before[level] + (self.raised[level] - self.raised_before[level]) * alpha
        return t * t * (3. - 2. * t)

    def joints(self):
        """Rail joint -> whether rails run through it."""
        return {node: self.open(level) for node, level in JOINTS.items()}

    def why_closed(self, node):
        return "unlocked" if self.floor == JOINTS[node] else "unaligned"

    def at(self, alpha=1.):
        """Height between the last two steps, for rendering."""
        return self.previous + (self.height - self.previous) * alpha

    def on_platform(self, position, slack=0.3):
        """Whether a walker centred at `position` stands on the platform."""
        x, y, z = position
        x0, x1, z0, z1 = LIFT_BAY
        return x0 < x < x1 and z0 < z < z1 and abs(y - HEIGHT / 2 - self.height) < slack

    def in_gate(self, position):
        """Whether a walker stands where closing the open gate would catch them."""
        x, y, z = position
        level = self.floor
        return (level != "between" and LIFT_BAY[0] - RADIUS < x < LIFT_BAY[1] + RADIUS
                and abs(y - HEIGHT / 2 - self.height) < 1. and abs(z - EDGES[level]) < RADIUS + 0.1)

    def _release(self, walker, straddled):
        if straddled:
            return "straddle"
        if walker is not None and self.in_gate(walker):
            return "in_gate"
        self.locked = False
        return ""

    def toggle_lock(self, walker=None, straddled=False):
        if self.locked:
            return self._release(walker, straddled)
        if self.motion or self.floor == "between":
            return "lock_unaligned"
        self.locked = True
        return ""

    def drive(self, way, loose=False):
        """The lever of the platform: 1 up, -1 down. While it moves, any command stops it.

        `loose` is True when a wagon aboard has its brake off.
        """
        if self.motion:
            self.motion = 0
            return ""
        if self.locked:
            return "locked"
        return self._start(way, loose)

    def call(self, level, walker=None, straddled=False, loose=False):
        """Call post of a landing: releases the lock of the other level and brings the platform."""
        if self.motion:
            return "moving"
        if self.floor == level:
            return "there"
        way = 1 if LEVELS[level] > self.height else -1
        if loose:
            return "loose"
        if self.locked:
            why = self._release(walker, straddled)
            if why:
                return why
        return self._start(way, loose)

    def _start(self, way, loose):
        if self.height == LEVELS["high" if way > 0 else "low"]:
            return "there"
        if loose:
            return "loose"
        why = self.hold or self.winch.why(way, self.laden)
        if why:
            return why
        if self.floor != "between":
            self.last = self.floor
        self.motion = way
        return ""

    def step(self, dt):
        """Returns how far the platform rose."""
        self.previous = self.height
        self.raised_before = dict(self.raised)
        for level, up in self.raised.items():
            change = dt / GATE_TIME if self.open(level) else -dt / GATE_TIME
            self.raised[level] = min(1., max(0., up + change))
        self.winch.boiler.step(dt, bool(self.motion))
        if self.motion and not self.winch.boiler.running:
            self.motion = 0             # out of steam
        self.winch.shaft += self.winch.engine_speed(self.motion) * dt
        if self.motion:
            self.height = min(LANDING, max(0., self.height + self.motion * self.winch.speed * dt))
            end = LEVELS["high" if self.motion > 0 else "low"]
            if abs(self.height - end) < 1e-6:
                self.height, self.motion = end, 0
        elif not (self.winch.braked or self.locked):
            self.height = max(0., self.height - DRIFT * dt)
        return self.height - self.previous

    def state(self):
        return {"height": self.height, "locked": self.locked, "motion": self.motion, "last": self.last,
                "winch": self.winch.state()}

    def restore(self, state):
        height, locked, motion = float(state["height"]), bool(state["locked"]), int(state["motion"])
        self.height = self.previous = min(LANDING, max(0., height))
        if motion not in (-1, 0, 1) or (locked and (motion or self.floor == "between")):
            raise ValueError("impossible lift state")
        last = str(state.get("last", "low"))
        if last not in LEVELS:
            raise ValueError("unknown landing")
        if "winch" in state:                    # older saves keep the complete winch
            self.winch.restore(state["winch"])
        self.locked, self.motion, self.last = locked, motion, last
        self.settle_gates()
