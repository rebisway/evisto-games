"""Resuming a saved game, exactly or else at the last safe landing. No dependency on `ui`.

The saved value is `Simulation.state()`. A state of an older schema is upgraded by `MIGRATIONS`.
"""
import math

from .build.assembly import Assembly
from .level import HEIGHT, LIFT_BAY, SPAWN
from .mission.campaign import Campaign
from .mission.gauge import Survey
from .lift import ALIGNED, LEVELS, Lift
from .rail import WHEELBASE, Rail
from .ride import SEAT, Ride, free
from .simulation import SCHEMA
from .track import Location

MIGRATIONS = {}         # schema -> function returning the state in the next schema
SHOWN = 360             # steps the outcome of a load stays on screen
# Centre of a recovered wagon, along the edge that receives it
RECOVERED = {"deck": 2., "high": 3.}


def _finite(value):
    """Whether every number of a state is finite: JSON readers accept NaN and infinities."""
    if isinstance(value, dict):
        return all(map(_finite, value.values()))
    if isinstance(value, (list, tuple)):
        return all(map(_finite, value))
    return not isinstance(value, float) or math.isfinite(value)


def upgraded(state):
    while state.get("schema") in MIGRATIONS:
        state = MIGRATIONS[state["schema"]](state)
    return state


def resume(simulation, state):
    """Restores `state`. Returns "loaded", or "recovered_low" or "recovered_high" after a fallback.

    The caller then moves the physical body to `player.position`.
    """
    try:
        state = upgraded(state)
        if state.get("schema") != SCHEMA or not _finite(state):
            raise ValueError("state that cannot be restored")
        simulation.restore(state)
        return "loaded"
    except (ArithmeticError, AttributeError, IndexError, KeyError, TypeError, ValueError):
        return "recovered_" + recover(simulation, state)


def _read(state, *path):
    """The value at `path` in a damaged state, or None."""
    for key in path:
        try:
            state = state[key]
        except (IndexError, KeyError, TypeError):
            return None
    return state


def _dock(state):
    """Last safe landing: the one the platform stands at, else the one it left last."""
    height, last = _read(state, "rail", "lift", "height"), _read(state, "rail", "lift", "last")
    if isinstance(height, (int, float)):
        for name, level in LEVELS.items():
            if abs(height - level) <= ALIGNED:
                return name
    return last if last in LEVELS else "low"


def recover(simulation, state):
    """Puts the lift at its last safe landing with what it carried. Returns that landing."""
    dock = _dock(state)
    rail = Rail(simulation.rail.track)
    lift = Lift()
    lift.height = lift.previous = LEVELS[dock]
    lift.last = dock
    rail.lift = lift
    for node, (_, branches) in rail.track.switches.items():
        setting = _read(state, "rail", "switches", node)
        if setting in list(branches):
            rail.switches[node] = setting
    edges = [_read(state, "rail", "axles", i, 0) for i in (0, 1)]
    carrier = "deck" if "deck" in edges else "high" if "high" in edges else None
    if carrier:
        sense = -1 if _read(state, "rail", "axles", 0, 2) == -1 else 1
        middle = RECOVERED[carrier]
        rail.front = Location(carrier, middle + sense * WHEELBASE / 2, sense)
        rail.rear = Location(carrier, middle - sense * WHEELBASE / 2, sense)
    simulation.rail, simulation.paused, simulation.clock.left = rail, False, 0.
    try:                                    # what was built is kept when it holds together
        simulation.assembly = Assembly.restore(_read(state, "build") or [])
    except (ArithmeticError, AttributeError, IndexError, KeyError, TypeError, ValueError):
        simulation.assembly = Assembly()
    try:
        simulation.survey = Survey.restore(_read(state, "survey") or {})
    except (ArithmeticError, AttributeError, TypeError, ValueError):
        simulation.survey = Survey()
    try:
        simulation.campaign = Campaign.restore(_read(state, "campaign"))
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
        simulation.campaign = Campaign()
    riding = bool(_read(state, "ride"))
    simulation.ride = Ride("seat", SEAT, SEAT) if riding else None
    simulation.player.yaw = simulation.player.pitch = 0.
    if riding:
        x, y, z = rail.to_world((0., 0., 0.))
        simulation.player.place((x, y + HEIGHT / 2, z))
    else:
        simulation.player.place(_standing(_read(state, "player", "position"), lift, dock))
    return dock


def _standing(saved, lift, dock):
    """Where to put a walker on foot: on the platform if they were on it, else where they were if they can."""
    try:
        x, y, z = (float(v) for v in saved)
    except (TypeError, ValueError):
        return SPAWN
    if not all(map(math.isfinite, (x, y, z))):
        return SPAWN
    x0, x1, z0, z1 = LIFT_BAY
    if x0 < x < x1 and z0 < z < z1:
        return x, LEVELS[dock] + HEIGHT / 2, z
    on_floor = any(abs(y - HEIGHT / 2 - level) < 0.1 for level in LEVELS.values())
    return (x, y, z) if on_floor and free((x, y, z), lift, False) else SPAWN
