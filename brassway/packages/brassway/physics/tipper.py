"""Skip, flap, chute and trough as bodies of the physics, and the balls they carry."""
import math

from ..sim.tipper import CHUTE, POUR, SKIP, X

BALL, BALLS = 0.055, 14
GROUP = "balls"
THIN = 0.05
# Part -> (size, centre) in the frame of the edge it turns about
SKIP_PARTS = {"skip_floor": ((0.6, THIN, 0.6), (0., 0.025, -0.3)),
              "skip_back": ((0.6, 0.26, THIN), (0., 0.18, -0.575)),
              "skip_left": ((THIN, 0.26, 0.6), (-0.275, 0.18, -0.3)),
              "skip_right": ((THIN, 0.26, 0.6), (0.275, 0.18, -0.3))}
FLAP_HINGE, FLAP = (0., 0.31, -0.025), ((0.5, 0.26, THIN), (0., -0.13, 0.))
TROUGH_PARTS = {"trough_floor": ((0.7, THIN, 0.7), (0., -0.3, 0.35)),
                "trough_near": ((0.7, 0.3, THIN), (0., -0.15, 0.025)),
                "trough_far": ((0.7, 0.3, THIN), (0., -0.15, 0.675)),
                "trough_left": ((THIN, 0.3, 0.7), (-0.325, -0.15, 0.35)),
                "trough_right": ((THIN, 0.3, 0.7), (0.325, -0.15, 0.35))}
_RUN, _FALL = CHUTE[1][0] - CHUTE[0][0], CHUTE[0][1] - CHUTE[1][1]
CHUTE_ANGLE, CHUTE_LONG = math.atan2(_FALL, _RUN), math.hypot(_RUN, _FALL)
CHUTE_PARTS = {"chute_floor": ((0.5, THIN, CHUTE_LONG), (0., -0.025, CHUTE_LONG / 2)),
               "chute_left": ((THIN, 0.16, CHUTE_LONG), (-0.275, 0.05, CHUTE_LONG / 2)),
               "chute_right": ((THIN, 0.16, CHUTE_LONG), (0.275, 0.05, CHUTE_LONG / 2))}
CHUTE_AT = (X, CHUTE[0][1], CHUTE[0][0])


def placed(edge, angle, centre):
    """Place of a part at `centre` in the frame of `edge`, turned by `angle` about x."""
    x, y, z = centre
    sin, cos = math.sin(angle), math.cos(angle)
    return (edge[0] + x, edge[1] + y * cos - z * sin, edge[2] + y * sin + z * cos), \
        (math.sin(angle / 2), 0., 0., math.cos(angle / 2))


def moving(tipper):
    """Name -> (size, centre, quaternion) of the parts which move."""
    angle = tipper.skip()
    parts = {name: (size, *placed(SKIP, angle, centre)) for name, (size, centre) in SKIP_PARTS.items()}
    hinge = placed(SKIP, angle, FLAP_HINGE)[0]
    parts["skip_flap"] = (FLAP[0], *placed(hinge, -0.9 * angle, FLAP[1]))      # swings open as it tips
    edge, tilt = tipper.trough()
    parts.update({name: (size, *placed(edge, tilt, centre)) for name, (size, centre) in TROUGH_PARTS.items()})
    return parts


def fixed():
    return {name: (size, *placed(CHUTE_AT, CHUTE_ANGLE, centre)) for name, (size, centre) in CHUTE_PARTS.items()}


def heap(loaded):
    """Where the balls rest, in the skip or in the trough."""
    x, y, z = (SKIP[0], SKIP[1] + 0.11, SKIP[2] - 0.42) if loaded else (X, 0.22, 12.55)
    return [(x + 0.12 * (i % 3 - 1), y + 0.12 * (i // 9), z + 0.12 * (i // 3 % 3)) for i in range(BALLS)]


def spawn(ui, world, tipper):
    for name, (size, at, turn) in moving(tipper).items():
        ui.physics_spawn(world, name, ("box", *size), [(*at, 1, *turn)], motion="kinematic")
    for name, (size, at, turn) in fixed().items():
        ui.physics_spawn(world, name, ("box", *size), [(*at, 1, *turn)], motion="static")
    ui.physics_spawn(world, GROUP, ("sphere", BALL), heap(tipper.loaded), mass=0.4, friction=0.4, bounce=0.2)


def follow(ui, world, tipper):
    """One step: moves the skip and the trough, and wakes the balls they carry."""
    if tipper.moved:
        for i, at in enumerate(heap(tipper.loaded)):
            ui.physics_set(world, GROUP, i, at=at, velocity=(0, 0, 0))
        tipper.moved = False
    if tipper.busy:
        for name, (_, at, turn) in moving(tipper).items():
            ui.physics_set(world, name, at=at, turn=turn)
