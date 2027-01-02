"""What the reticle points at. Pure geometry: a ray against the targets and the walls."""
import math

from .documents import BOXES as PAPERS
from .freight import STAND
from .level import BOXES, LANDING
from .locks import BOXES as DRUMS
from .rail import LENGTH, TALL, WIDTH
from .tipper import TIPPER_BOX

REACH = 2.5                     # metres from the eye
LEVER = (-1.3, 0., 8.)          # foot of the switch lever
LEVER_BOX = ((-1.85, 0., 7.75), (-0.75, 1.2, 8.25))
# Brake post in the frame of the wagon: rear left corner, standing above the deck
BRAKE_AT = (-0.4, -0.72)
BRAKE_BOX = ((-0.55, 0.5, -0.87), (-0.25, 1.15, -0.57))
# Boarding steps on both sides of the wagon
STEP_BOXES = tuple(((low, 0.12, -0.3), (low + 0.22, 0.34, 0.3)) for low in (-WIDTH / 2 - 0.22, WIDTH / 2))
WAGON_BOX = ((-WIDTH / 2, 0., -LENGTH / 2), (WIDTH / 2, TALL, LENGTH / 2))
# Handles of the control post of the platform, relative to its floor
CONTROLS = {name: ((-1.9, 1.05, z - 0.14), (-1.68, 1.4, z + 0.14))
            for name, z in (("lock", 29.4), ("up", 30.0), ("down", 30.6))}
# Heads of the call posts of the landings
CALLS = {f"call_{name}": ((-2.6, y + 1.05, z - 0.15), (-2.3, y + 1.4, z + 0.15))
         for name, y, z in (("low", 0., 27.65), ("high", LANDING, 32.55))}


# The winch beside the lift, on the ground
WINCH_BOX = ((-5.5, 0., 26.8), (-3.5, 1.1, 28.7))


# The chock and the nacelle, in the frame of the wagon
CHOCK_BOX = ((-0.5, 0., -1.15), (0.5, 0.48, -0.9))
NACELLE_BOX = ((-0.35, 0.7, 0.15), (0.35, 1.25, 0.9))
STAND_BOX = ((STAND[0] - 0.35, 0., STAND[1] - 0.4), (STAND[0] + 0.35, 0.75, STAND[1] + 0.4))


# The boiler of the winch engine
BOILER_BOX = ((-6.4, 0., 27.35), (-5.6, 1.9, 28.15))


def ray_box(origin, direction, low, high):
    """Distance along the ray to the box, or None."""
    near, far = 0., math.inf
    for o, d, a, b in zip(origin, direction, low, high):
        if abs(d) < 1e-9:
            if not a <= o <= b:
                return None
            continue
        t0, t1 = sorted(((a - o) / d, (b - o) / d))
        near, far = max(near, t0), min(far, t1)
        if near > far:
            return None
    return near


def aimed(eye, target, rail, riding=False):
    """"lever", "brake", "wagon", "step", a lift control or "": the nearest thing within reach on the line from `eye`
    to `target`. A rider is not offered the wagon they sit in."""
    direction = tuple(t - e for e, t in zip(eye, target))           # of unit length
    centre, yaw = rail.pose()
    side, ahead = rail.local(eye, (centre, yaw))
    sin, cos = math.sin(yaw), math.cos(yaw)
    local_eye = side, eye[1] - centre[1], ahead
    local_way = direction[0] * cos - direction[2] * sin, direction[1], direction[0] * sin + direction[2] * cos

    hits = [(ray_box(eye, direction, *LEVER_BOX), "lever"),
            (ray_box(local_eye, local_way, *BRAKE_BOX), "brake")]
    freight = rail.freight
    if freight.nacelle == "wagon":
        hits.append((ray_box(local_eye, local_way, *NACELLE_BOX), "nacelle"))
    elif freight.nacelle == "stand":
        hits.append((ray_box(eye, direction, *STAND_BOX), "nacelle"))
    if not riding:
        hits.append((ray_box(local_eye, local_way, *CHOCK_BOX), "chock"))
        hits.append((ray_box(local_eye, local_way, *WAGON_BOX), "wagon"))
        hits += [(ray_box(local_eye, local_way, *box), "step") for box in STEP_BOXES]
    hits += [(ray_box(eye, direction, *box), "paper_" + name) for name, box in PAPERS.items()]
    hits += [(ray_box(eye, direction, *box), name) for name, box in DRUMS.items()]
    hits.append((ray_box(eye, direction, *WINCH_BOX), "winch"))
    hits.append((ray_box(eye, direction, *BOILER_BOX), "boiler"))
    if not freight.tipper.busy:
        hits.append((ray_box(eye, direction, *TIPPER_BOX), "tipper"))
    on_deck = eye[0], eye[1] - rail.lift.height, eye[2]
    hits += [(ray_box(on_deck, direction, *box), name) for name, box in CONTROLS.items()]
    hits += [(ray_box(eye, direction, *box), name) for name, box in CALLS.items()]
    distance, name = min(((d, n) for d, n in hits if d is not None), default=(math.inf, ""))
    if distance > REACH:
        return ""
    for b in BOXES:
        if b.solid:
            wall = ray_box(eye, direction, b.low, b.high)
            if wall is not None and wall < distance:
                return ""
    return name
