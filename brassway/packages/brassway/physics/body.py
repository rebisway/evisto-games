"""Physics of the district: static colliders, the walker, the wagon and the lift, stepped by the simulation."""
import math

from ..sim.aim import BOILER_BOX, LEVER
from ..sim.build.parts import CHASSIS
from ..sim.level import BOXES, HEIGHT, RADIUS, STEP_UP
from ..sim.rail import LENGTH, TALL, WIDTH
from ..sim.tipper import Tipper
from . import cart, engine, props, tipper, winch
from .platform import platform

WORLD, WALKER, WAGON = "brassway", "walker", "wagon"


def raised(pose):
    """Centre and quaternion of the collider of the wagon."""
    (x, y, z), yaw = pose
    return (x, y + TALL / 2, z), (0., math.sin(yaw / 2), 0., math.cos(yaw / 2))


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
        # The chassis being built stops the walker; it waits under the ground until placed
        ui.physics_spawn(WORLD, "build", ("box", *CHASSIS.size), [(0., -20., 0.)], motion="kinematic")
        # The boiler stops the walker; the parts of the engine and of the winch are moving bodies
        low, high = BOILER_BOX
        ui.physics_spawn(WORLD, "boiler", ("box", *(b - a for a, b in zip(low, high))),
                         [tuple((a + b) / 2 for a, b in zip(low, high))], motion="static")
        engine.spawn(ui, WORLD)
        winch.spawn(ui, WORLD)
        cart.spawn(ui, WORLD)
        props.spawn(ui, WORLD)
        tipper.spawn(ui, WORLD, Tipper())
        ui.physics_character(WORLD, WALKER, at=position, radius=RADIUS, height=HEIGHT, step=STEP_UP)

    def step(self, velocity, dt):
        grounded = self.ui.physics_walk(WORLD, WALKER, velocity)
        self.ui.physics_step(WORLD, dt)
        return tuple(self.ui.physics_body(WORLD, WALKER)["at"]), grounded

    def place(self, position):
        self.ui.physics_set(WORLD, WALKER, at=position, velocity=(0, 0, 0))

    def built(self, assembly):
        """Moves the collider of the building site to what stands there."""
        at, turn = (0., -20., 0.), (0., 0., 0., 1.)
        for instance in assembly.instances.values():
            if instance.part == CHASSIS.id:
                x, y, z, quarters = instance.pose
                half = quarters * math.pi / 4
                at, turn = (x, y + CHASSIS.size[1] / 2, z), (0., math.sin(half), 0., math.cos(half))
        self.ui.physics_set(WORLD, "build", at=at, turn=turn)

    def carry(self, pose, height):
        winch.follow(self.ui, WORLD, self.lift)
        engine.follow(self.ui, WORLD, self.lift)
        at, turn = raised(pose)
        self.ui.physics_set(WORLD, WAGON, at=at, turn=turn)
        for name, (_, centre) in platform(self.lift, height).items():
            self.ui.physics_set(WORLD, name, at=centre)
