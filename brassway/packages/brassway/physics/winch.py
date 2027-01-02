"""The moving bodies of the winch: a motorised drum on its hinge, and the ballast hung from the cable."""
from ..render.winch import BALLAST, BALLAST_SIZE, DRUM_AT, HANG
from ..sim.clock import STEP
from ..sim.level import LANDING
from ..sim.winch import DRUM

AXLE = (0., 0., 0.7071, 0.7071)     # lays the upright cylinder of the engine along x
TORQUE = 600.                       # N·m of the hinge motor: the limits of the game are in sim/winch.py
SHORT, TRAVEL = 0.45, 1.05          # cable out with the platform low, and what the travel pays out
SLACK = HANG[1]                     # without cable the ballast rests on the ground


def spawn(ui, world):
    ui.physics_spawn(world, "drum", ("cylinder", DRUM * 1.15, 0.5), [(*DRUM_AT, 1, *AXLE)], mass=40)
    ui.physics_joint(world, "drum", "hinge", ("drum", 0), at=DRUM_AT, axis=(1, 0, 0))
    ui.physics_spawn(world, BALLAST, ("box", *BALLAST_SIZE), [(HANG[0], BALLAST_SIZE[1] / 2, HANG[2])], mass=60)
    ui.physics_joint(world, "cable", "distance", (BALLAST, 0), at=(HANG[0], BALLAST_SIZE[1], HANG[2]), to=HANG,
                     limits=(0, SLACK))


def follow(ui, world, lift):
    """One step: the drum turns and the counterweight goes down as the platform goes up."""
    ui.physics_motor(world, "drum", speed=(lift.height - lift.previous) / STEP / DRUM, limit=TORQUE)
    length = SHORT + TRAVEL * lift.height / LANDING if "cable" in lift.winch.fitted else SLACK
    ui.physics_reel(world, "cable", length)
