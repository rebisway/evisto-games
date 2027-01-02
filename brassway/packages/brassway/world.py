"""Physics of the district: static colliders, the walker, the wagon and the lift, stepped by the simulation."""
import math

from .aim import LEVER
from .level import BOXES, HEIGHT, LIFT_BAY, RADIUS, STEP_UP
from .lift import GATES, LEVELS
from .rail import LENGTH, TALL, WIDTH

WORLD, WALKER, WAGON = "brassway", "walker", "wagon"
THICK = 0.1                     # of the floor of the platform and of the gates
GATE_HEIGHT, RAISED = 1.1, 2.2  # of a gate, and how high it goes to let a walker under
_X0, _X1, _Z0, _Z1 = LIFT_BAY
DECK = (_X1 - _X0, THICK, _Z1 - _Z0)
GATE = (_X1 - _X0, GATE_HEIGHT, THICK)
SIDE = (THICK, GATE_HEIGHT, _Z1 - _Z0)          # railing along each side of the platform
POST = (0.2, 1.1, 1.6)                          # control post of the platform


def raised(pose):
    """Centre and quaternion of the collider of the wagon."""
    (x, y, z), yaw = pose
    return (x, y + TALL / 2, z), (0., math.sin(yaw / 2), 0., math.cos(yaw / 2))


def platform(lift, height):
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
        up = RAISED if lift.open(level) else 0.
        parts[f"gate_{level}"] = (GATE, (middle, LEVELS[level] + up + GATE_HEIGHT / 2, z))
        # The upper landing gate stands just beyond the platform, whose own gate is inside it
        end = z if level == "low" else _Z1 - THICK / 2
        parts[f"end_{level}"] = (GATE, (middle, height + up + GATE_HEIGHT / 2, end))
    return parts


class Body:
    """The walker in the Evisto physics, as the simulation expects it."""

    def __init__(self, ui, lift):
        self.ui, self.lift = ui, lift

    def ensure(self, position, pose):
        """Builds the world when it does not exist yet, with the walker at `position` and the wagon at `pose`."""
        ui = self.ui
        # Manual world: it only moves when the simulation steps, so pause freezes it too
        if not ui.physics_world(WORLD, manual=True):
            return
        shapes = {}
        for b in BOXES:
            if b.solid:
                shapes.setdefault(b.size, []).append(b.centre)
        for i, (size, places) in enumerate(shapes.items()):
            ui.physics_spawn(WORLD, f"solid_{i}", ("box", *size), places, motion="static")
        x, y, z = LEVER
        ui.physics_spawn(WORLD, "lever", ("box", 0.4, 0.5, 0.5), [(x, y + 0.25, z)], motion="static")
        at, turn = raised(pose)
        ui.physics_spawn(WORLD, WAGON, ("box", WIDTH, TALL, LENGTH), [(*at, 1, *turn)], motion="kinematic")
        for name, (size, centre) in platform(self.lift, self.lift.height).items():
            ui.physics_spawn(WORLD, name, ("box", *size), [centre], motion="kinematic")
        ui.physics_character(WORLD, WALKER, at=position, radius=RADIUS, height=HEIGHT, step=STEP_UP)

    def step(self, velocity, dt):
        grounded = self.ui.physics_walk(WORLD, WALKER, velocity)
        self.ui.physics_step(WORLD, dt)
        return tuple(self.ui.physics_body(WORLD, WALKER)["at"]), grounded

    def place(self, position):
        self.ui.physics_set(WORLD, WALKER, at=position, velocity=(0, 0, 0))

    def carry(self, pose, height):
        at, turn = raised(pose)
        self.ui.physics_set(WORLD, WAGON, at=at, turn=turn)
        for name, (_, centre) in platform(self.lift, height).items():
            self.ui.physics_set(WORLD, name, at=centre)
