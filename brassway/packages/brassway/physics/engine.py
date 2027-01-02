"""The steam engine of the winch: a flywheel on its hinge, its connecting rod and its piston, all bodies of
the physics. The motor of the hinge stands for the steam: the linkage does the rest."""
from ..render.engine import CENTRE, CRANK, PIN, PISTON, PISTON_END, ROD, ROD_TILT, WHEEL

IDLE, WORKING = 2.5, 6.             # rad/s of the flywheel, alone and driving the winch
TORQUE = 250.                       # N·m: what gives the wheel its slow start
_UPRIGHT = (0., 0., 0.7071, 0.7071)     # lays the upright cylinder of the engine along x


def spawn(ui, world):
    ui.physics_spawn(world, "flywheel", ("cylinder", WHEEL, 0.08), [(*CENTRE, 1, *_UPRIGHT)], mass=40)
    ui.physics_joint(world, "flywheel", "hinge", ("flywheel", 0), at=CENTRE, axis=(1, 0, 0))
    ui.physics_spawn(world, "rod", ("box", 0.04, 0.05, ROD), [(*_middle(), 1, *ROD_TILT)], mass=3)
    ui.physics_spawn(world, "piston", ("box", 0.06, 0.07, PISTON), [(*PISTON_END[:2], PISTON_END[2] - PISTON / 2)],
                     mass=4)
    ui.physics_joint(world, "crankpin", "point", ("rod", 0), ("flywheel", 0), at=PIN)
    ui.physics_joint(world, "gudgeon", "point", ("rod", 0), ("piston", 0), at=PISTON_END)
    ui.physics_joint(world, "guide_bar", "slider", ("piston", 0), at=PISTON_END, axis=(0, 0, 1))


def _middle():
    return tuple((a + b) / 2 for a, b in zip(PIN, PISTON_END))


def follow(ui, world, lift):
    """One step: the wheel turns as long as the regulator and the pressure let it."""
    boiler = lift.winch.boiler
    speed = 0.
    if boiler.running and lift.winch.complete:
        speed = (WORKING if lift.motion > 0 else -WORKING) if lift.motion else IDLE
    ui.physics_motor(world, "flywheel", speed=speed, limit=TORQUE)
