"""Mission 01.01: a gauge built on the site, set to the track, pushed to the foot of the lift, then the
notes taken with it. Sizes are in centimetres so that settings compare exactly."""
import math

from ..level import LIFT_BAY

WIDTH, HEIGHT = 80, 220             # the track and the underside of a raised gate
PASSAGE = round((LIFT_BAY[1] - LIFT_BAY[0] - 0.2) * 100)     # between the side railings of the platform
LANE = (2.5, 9.5)                   # (x, z) where the way north begins
FOOT = (2.5, 26.5)                  # where the gauge is read, at the foot of the lift
BEHIND = 1.35                       # metres from the chassis to the one pushing it
SPEED = 1.1                         # m/s, the pace of a pushed wagon
NOTES = ("width", "height", "passage", "access")
NEEDED = {"chassis": 1, "axle": 2, "beam": 2, "rod": 2}


def missing(assembly):
    """Why the gauge is not ready to be pushed, or ""."""
    placed = {}
    for instance in assembly.instances.values():
        placed.setdefault(instance.part, []).append(assembly.setting(instance.id))
    if any(len(placed.get(part, ())) < count for part, count in NEEDED.items()):
        return "parts"
    if any(value != WIDTH for value in placed["beam"]):
        return "width"
    if any(value != HEIGHT for value in placed["rod"]):
        return "height"
    return ""


class Survey:
    def __init__(self, notes=None):
        self.notes = dict(notes or {})

    @property
    def done(self):
        return all(name in self.notes for name in NOTES)

    def push(self, assembly, walker, dt):
        """Moves the gauge one step on its way, the walker behind it. Returns why it cannot, or ""."""
        why = missing(assembly)
        if why:
            return why
        root = next(i for i in assembly.instances.values() if i.part == "chassis")
        x, _, z, _ = root.pose
        if "width" in self.notes and (x, z) == FOOT:
            return "arrived"
        goal = LANE if z < LANE[1] - 1e-6 else FOOT
        dx, dz = goal[0] - x, goal[1] - z
        away = math.hypot(dx, dz)
        if walker[2] > z - 0.6:
            return "behind"
        share = min(1., SPEED * dt / away) if away else 1.
        place = goal if share >= 1. else (x + dx * share, z + dz * share)
        assembly.move(root.id, (place[0], 0., place[1], 0))
        if place == FOOT:
            self.notes.update(width=WIDTH, height=HEIGHT, passage=PASSAGE)
        return ""

    @staticmethod
    def follow(assembly, walker):
        """Velocity which keeps the one pushing behind the gauge, without climbing onto it."""
        x, _, z, _ = next(i for i in assembly.instances.values() if i.part == "chassis").pose
        dx, dz = x - walker[0], z - BEHIND - walker[2]
        away = math.hypot(dx, dz)
        share = min(3., 2 * SPEED / away) if away else 0.       # catches up, then slows down
        return dx * share, 0., dz * share

    def visit(self, zone):
        """Notes the way on foot round the track, once the gauge has been read."""
        if zone == "stairs" and "width" in self.notes:
            self.notes["access"] = True

    def state(self):
        return dict(self.notes)

    @classmethod
    def restore(cls, state):
        notes = {name: int(state[name]) for name in NOTES[:3] if name in state}
        if state.get("access"):
            notes["access"] = True
        return cls(notes)
