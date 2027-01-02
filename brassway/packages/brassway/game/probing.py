"""Orders of the engine scenarios: stand the walker where a command can be aimed at, or keep them pushing
until a goal is met. The reticle and the keys then act as for any player."""
import math

from ..sim.aim import BOILER_BOX, CALLS, CONTROLS, LEVER_BOX, WINCH_BOX, aimed
from ..sim.documents import PAPERS
from ..sim.freight import STAND
from ..sim.level import BOXES, EYE, HEIGHT, LANDING, LIFT_BAY, RADIUS
from ..sim.locks import BOXES as DRUMS
from ..sim.rail import LENGTH, WIDTH

# Points of the wagon, in its frame
ON_WAGON = {"brake": (-0.4, 0.95, -0.72), "chock": (0., 0.25, -1.02), "chocked": (-0.38, 0.4, -0.98),
            "nacelle": (0., 1., 0.55), "step": (-WIDTH / 2 - 0.11, 0.23, 0.)}
# Goal of a push -> (way, test of the simulation)
GOALS = {"factory": (1, lambda s: s.rail.front.edge == "factory"),
         "start": (-1, lambda s: s.rail.pose()[0][2] < 5.),
         "north": (1, lambda s: s.rail.front.edge == "north"),
         "aboard": (1, lambda s: s.rail.aboard),
         "off_low": (-1, lambda s: s.rail.cargo == "low" and s.rail.pose()[0][2] < 24.),
         "stand": (-1, lambda s: s.rail.pose()[0][2] < 5.6),
         "off_high": (1, lambda s: s.rail.cargo == "high"),
         "back_aboard": (-1, lambda s: s.rail.aboard),
         "moving": (1, lambda s: s.rail.speed != 0.),
         "cart_buffer": (0, lambda s: s.rail.freight.cart[1] > 6.6),
         "cart_away": (0, lambda s: s.rail.freight.cart[1] < 4.6)}


def _middle(box):
    return tuple((a + b) / 2 for a, b in zip(*box))


def _point(simulation, name):
    rail = simulation.rail
    if name == "nacelle" and rail.freight.nacelle == "stand":
        return STAND[0], 0.45, STAND[1]
    if name == "chock" and not rail.freight.chocked:
        name = "chocked"        # it waits on the buffer beam until set
        return rail.to_world(ON_WAGON[name])
    if name == "chock":
        return rail.to_world((0.3, 0.2, -1.02))
    if name in ON_WAGON:
        return rail.to_world(ON_WAGON[name])
    if name in CONTROLS:
        x, y, z = _middle(CONTROLS[name])
        return x, y + rail.lift.height, z
    if name in DRUMS:
        return _middle(DRUMS[name])
    if name in CALLS:
        return _middle(CALLS[name])
    if name == "cart":
        x, z, _ = rail.freight.cart
        return x, 0.4, z
    return _middle({"lever": LEVER_BOX, "winch": WINCH_BOX, "boiler": BOILER_BOX}[name])


def _clear(rail, x, floor, z):
    """Whether a walker can stand there: no solid box, not inside the wagon."""
    for box in BOXES:
        if box.solid and box.low[1] < floor + HEIGHT and box.high[1] > floor + 0.3 \
                and box.low[0] - RADIUS < x < box.high[0] + RADIUS and box.low[2] - RADIUS < z < box.high[2] + RADIUS:
            return False
    centre = rail.pose()[0]
    if abs(centre[1] - floor) < 1.:
        side, ahead = rail.local((x, floor, z))
        if abs(side) < WIDTH / 2 + RADIUS and abs(ahead) < LENGTH / 2 + RADIUS:
            return False
    return True


def _floor(rail, x, y, z):
    x0, x1, z0, z1 = LIFT_BAY
    if x0 < x < x1 and z0 < z < z1:
        return rail.lift.height
    return LANDING if y > LANDING and z > z1 - 0.5 else 0.


def _view(stand, floor, point):
    """(position of the walker, yaw and pitch towards `point` in degrees, eye, direction)."""
    position = stand[0], floor + HEIGHT / 2, stand[1]
    eye = position[0], position[1] + EYE, position[2]
    way = tuple(p - e for p, e in zip(point, eye))
    long = math.hypot(*way)
    yaw = math.degrees(math.atan2(way[0], way[2]))
    pitch = math.degrees(math.atan2(way[1], math.hypot(way[0], way[2])))
    return position, yaw, pitch, eye, tuple(w / long for w in way)


def find(simulation, name):
    """(x, y, z, yaw, pitch) from which the reticle finds `name`, or None."""
    if name.startswith("paper_"):
        paper = PAPERS[name[len("paper_"):]]
        position, yaw, pitch, _, _ = _view((paper.stand[0], paper.stand[2]), paper.stand[1], paper.at)
        return (*position, yaw, pitch)
    rail, point = simulation.rail, _point(simulation, name)
    for away in (1.2, 1.6, 0.9, 2.0):
        for turn in range(0, 360, 15):
            stand = (point[0] + away * math.sin(math.radians(turn)), point[2] + away * math.cos(math.radians(turn)))
            floor = _floor(rail, stand[0], point[1], stand[1])
            if not _clear(rail, stand[0], floor, stand[1]):
                continue
            position, yaw, pitch, eye, way = _view(stand, floor, point)
            if name == "cart":          # from behind its handle
                if abs(math.remainder(math.radians(yaw) - rail.freight.cart[2], math.tau)) < 0.5:
                    return (*position, yaw, pitch)
            elif aimed(eye, tuple(e + w for e, w in zip(eye, way)), rail) == name:
                return (*position, yaw, pitch)
    return None


def behind(simulation, way):
    """(x, y, z, yaw, pitch) of a walker who pushes the wagon `way`."""
    rail = simulation.rail
    stand = rail.to_world((0., 0., -way * (LENGTH / 2 + 0.6)))
    floor = _floor(rail, stand[0], stand[1] + 0.9, stand[2])
    # The chock waits on one buffer beam: look for a point of that end which gives the wagon itself
    for side, up in ((0., 0.35), (0.35, 0.35), (0.35, 0.55), (0., 0.6)):
        position, yaw, pitch, eye, look = _view((stand[0], stand[2]), floor,
                                                rail.to_world((side, up, -way * LENGTH / 2)))
        if aimed(eye, tuple(e + w for e, w in zip(eye, look)), rail) == "wagon":
            break
    return (*position, yaw, pitch)
