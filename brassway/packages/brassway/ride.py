"""The rider of the wagon: getting on, sitting in its frame and getting off. No dependency on `ui`.

Places "in the wagon" are (side, up, ahead) from its centre at rail level. The eye follows a path between
two of them, so that it never jumps, whatever the wagon or the platform does meanwhile.
"""
from .aim import LEVER_BOX
from .level import BOXES, HEIGHT, LANDING, LIFT_BAY, RADIUS, STAIRS_END, STEP_UP
from .rail import LENGTH, WIDTH

SEAT = (0., 1.45, 0.1)              # eye of the seated rider
DURATION = 0.7                      # seconds to get on or off
BOARD_SPEED = 0.3                   # m/s, fastest wagon one can step onto
PARK = (0., 40., -20.)              # where the walking body waits while its owner rides
_SIDE, _END = WIDTH / 2 + RADIUS + 0.2, LENGTH / 2 + RADIUS + 0.2


class Ride:
    """`phase` is "in" while getting on, "seat" once seated, "out" while getting off."""

    def __init__(self, phase, start, end, spot=None, progress=0.):
        self.phase, self.start, self.end = phase, tuple(start), tuple(end)
        self.spot = spot and tuple(spot)        # centre of the walker once off
        self.progress = self.previous = progress

    @property
    def seated(self):
        return self.phase == "seat"

    def step(self, dt):
        """Returns True once the walker is off."""
        self.previous = self.progress
        if self.seated:
            return False
        self.progress = min(1., self.progress + dt / DURATION)
        if self.progress < 1.:
            return False
        if self.phase == "out":
            return True
        self.phase, self.start, self.progress, self.previous = "seat", self.end, 0., 0.
        return False

    def eye(self, alpha=1.):
        """Eye in the wagon between the last two steps."""
        t = self.previous + (self.progress - self.previous) * alpha
        t = t * t * (3 - 2 * t)         # starts and ends at rest
        return tuple(a + (b - a) * t for a, b in zip(self.start, self.end))

    def state(self):
        return {"phase": self.phase, "start": list(self.start), "end": list(self.end),
                "spot": self.spot and list(self.spot), "progress": self.progress}

    @classmethod
    def restore(cls, state):
        phase = state["phase"]
        if phase not in ("in", "seat", "out") or (phase == "out" and not state["spot"]):
            raise ValueError("impossible ride state")
        def point(values):
            x, y, z = (float(v) for v in values)
            return x, y, z
        return cls(phase, point(state["start"]), point(state["end"]),
                   point(state["spot"]) if state["spot"] else None, float(state["progress"]))


def free(position, lift, on_deck):
    """Whether a walker centred at `position` can stand there."""
    x, y, z = position
    floor = y - HEIGHT / 2
    x0, x1, z0, z1 = LIFT_BAY
    if on_deck:
        # Stay on the platform, inside its railings
        if not (x0 + 0.1 + RADIUS <= x <= x1 - 0.1 - RADIUS and z0 + RADIUS <= z <= z1 - RADIUS):
            return False
    elif x0 - RADIUS < x < x1 + RADIUS and z0 - RADIUS < z < z1 and not lift.open("low" if floor < 1 else "high"):
        return False                    # the shaft without its platform
    elif floor > 1 and z < STAIRS_END + RADIUS:
        return False                    # beyond the edge of the landing
    low = x - RADIUS, floor + STEP_UP, z - RADIUS
    high = x + RADIUS, floor + HEIGHT, z + RADIUS
    walls = [(b.low, b.high) for b in BOXES if b.solid] + [LEVER_BOX]
    return not any(all(a < d and c < b for a, b, c, d in zip(low, high, w0, w1)) for w0, w1 in walls)


def exit_spot(rail, side=1):
    """Where a walker can get off, trying `side` (1 right, -1 left) first, or None."""
    floor = rail.pose()[0][1]
    for across, ahead in ((side * _SIDE, 0.), (-side * _SIDE, 0.), (side * _SIDE, 0.6), (side * _SIDE, -0.6),
                          (-side * _SIDE, 0.6), (-side * _SIDE, -0.6), (0., -_END), (0., _END)):
        x, _, z = rail.to_world((across, 0., ahead))
        position = x, floor + HEIGHT / 2, z
        if free(position, rail.lift, rail.aboard):
            return position
    return None


def refusal(rail):
    """Why the rider cannot get off now, or ""."""
    if rail.speed:
        return "ride_rolling"
    if "deck" in (rail.front.edge, rail.rear.edge):
        if rail.lift.motion:
            return "ride_lift"
        if rail.lift.floor == "between":
            return "ride_between"
    return ""
