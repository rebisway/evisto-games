"""Sizes and places of the moving parts of the goods lift."""
from ..sim.level import LIFT_BAY
from ..sim.lift import GATES, LEVELS

_X0, _X1, _Z0, _Z1 = LIFT_BAY
THICK = 0.1                     # of the floor of the platform and of the gates
GATE_HEIGHT, RAISED = 1.1, 2.2  # of a gate, and how high it goes to let a walker under
DECK = (_X1 - _X0, THICK, _Z1 - _Z0)
GATE = (_X1 - _X0, GATE_HEIGHT, THICK)
SIDE = (THICK, GATE_HEIGHT, _Z1 - _Z0)          # railing along each side of the platform
POST = (0.2, 1.1, 1.6)                          # control post of the platform


def platform(lift, height, alpha=1.):
    """Name -> (size, centre) of the moving parts of the lift with its floor at `height`.

    A gate is raised when the platform is locked at its level: the landing gate stays at its level,
    the gate of the platform travels with it.
    """
    middle = (_X0 + _X1) / 2
    parts = {"deck": (DECK, (middle, height - THICK / 2, (_Z0 + _Z1) / 2)),
             "post": (POST, (_X0 + 0.15, height + POST[1] / 2, 30.))}
    for side, x in (("left", _X0 + THICK / 2), ("right", _X1 - THICK / 2)):
        parts[f"side_{side}"] = (SIDE, (x, height + GATE_HEIGHT / 2, (_Z0 + _Z1) / 2))
    for level, z in GATES.items():
        up = RAISED * lift.gate(level, alpha)
        parts[f"gate_{level}"] = (GATE, (middle, LEVELS[level] + up + GATE_HEIGHT / 2, z))
        # The upper landing gate stands just beyond the platform, whose own gate is inside it
        end = z if level == "low" else _Z1 + 0.4
        parts[f"end_{level}"] = (GATE, (middle, height + up + GATE_HEIGHT / 2, end))
    return parts
