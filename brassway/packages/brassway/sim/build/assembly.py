"""What is built on the site: placed parts, where the next one would go, and the undo journal."""
import math
from collections import namedtuple

from ..aim import ray_box
from .parts import PARTS, SETTINGS

SITE = (1., 4., 3.5, 8.5)        # x0, x1, z0, z1 of the building ground
REACH = 4.                      # metres from the eye
SNAP = 0.25                     # grid of the parts standing on the ground
NEAR_SOCKET = 0.45              # largest gap between the line of sight and a socket aimed at

# `pose`: (x, y, z, quarter turns)
Instance = namedtuple("Instance", "id part pose parent socket")
Ghost = namedtuple("Ghost", "part pose parent socket reason")


def turned(x, z, quarters):
    """(x, z) turned like the yaw of the game: a quarter turn brings +z to +x."""
    for _ in range(quarters % 4):
        x, z = z, -x
    return x, z


def offset(pose, at):
    """World point of `at`, given in the frame of `pose`."""
    x, y, z, quarters = pose
    dx, dz = turned(at[0], at[2], quarters)
    return x + dx, y + at[1], z + dz


def footprint(part, pose):
    """x0, x1, z0, z1 covered on the ground."""
    wide, _, deep = PARTS[part].size
    if pose[3] % 2:
        wide, deep = deep, wide
    return pose[0] - wide / 2, pose[0] + wide / 2, pose[2] - deep / 2, pose[2] + deep / 2


class Assembly:
    def __init__(self):
        self.instances = {}     # id -> Instance
        self.journal = []       # (placed or removed, instance), newest last
        self.settings = {}      # id -> value of an adjustable part, when changed
        self.next = 1

    def setting(self, ident):
        """Value of an adjustable part, in centimetres, or None."""
        limits = SETTINGS.get(self.instances[ident].part)
        return limits and self.settings.get(ident, limits[0])

    def adjust(self, ident, way):
        """One step up (way = 1) or down. Returns why it cannot, or ""."""
        if ident not in self.instances:
            return "nothing"
        value = self.setting(ident)
        if value is None:
            return "fixed"
        low, high, step = SETTINGS[self.instances[ident].part]
        self.settings[ident] = min(high, max(low, value + way * step))
        return ""

    def move(self, ident, pose):
        """Puts a part at `pose`, with everything fixed on it."""
        instance = self.instances[ident] = self.instances[ident]._replace(pose=pose)
        for child in [i for i in self.instances.values() if i.parent == ident]:
            at = PARTS[instance.part].sockets[child.socket].at
            self.move(child.id, (*offset(pose, at), pose[3]))

    def left(self, part):
        """Pieces of `part` still in stock."""
        return PARTS[part].stock - sum(i.part == part for i in self.instances.values())

    def free_sockets(self, kind):
        """(parent, index, world point) of the sockets of type `kind` with nothing on them."""
        taken = {(i.parent, i.socket) for i in self.instances.values()}
        for parent in self.instances.values():
            for index, socket in enumerate(PARTS[parent.part].sockets):
                if socket.type == kind and (parent.id, index) not in taken:
                    yield parent.id, index, offset(parent.pose, socket.at)

    def ghost(self, part, eye, way, quarters=0, walker=None):
        """Where `part` would go for the line of sight from `eye` along `way`, and why it cannot."""
        definition = PARTS[part]
        # Point of the ground looked at, or as far as one can reach
        down = -way[1]
        length = min(REACH, eye[1] / down) if down > 1e-6 else REACH
        x, z = eye[0] + way[0] * length, eye[2] + way[2] * length
        pose = (round(x / SNAP) * SNAP, 0., round(z / SNAP) * SNAP, quarters % 4)
        parent = socket = None
        reason = ""
        if definition.accepts:
            reason = "no_socket"
            best = NEAR_SOCKET
            for owner, index, at in self.free_sockets(definition.accepts):
                toward = tuple(a - e for a, e in zip(at, eye))
                along = min(REACH, max(0., sum(t * w for t, w in zip(toward, way))))
                gap = math.dist(toward, tuple(w * along for w in way))
                if gap < best:
                    best, parent, socket, reason = gap, owner, index, ""
                    pose = (*at, self.instances[owner].pose[3])
        else:
            x0, x1, z0, z1 = footprint(part, pose)
            if x0 < SITE[0] or x1 > SITE[1] or z0 < SITE[2] or z1 > SITE[3]:
                reason = "outside"
            elif any(self._overlap((x0, x1, z0, z1), other) for other in self.instances.values()
                     if not other.parent):
                reason = "overlap"
            elif walker and x0 - 0.4 < walker[0] < x1 + 0.4 and z0 - 0.4 < walker[2] < z1 + 0.4:
                reason = "walker"
        if self.left(part) < 1:
            reason = "stock"
        return Ghost(part, pose, parent, socket, reason)

    @staticmethod
    def _overlap(area, other):
        x0, x1, z0, z1 = footprint(other.part, other.pose)
        return area[0] < x1 and area[1] > x0 and area[2] < z1 and area[3] > z0

    def place(self, ghost):
        if ghost.reason:
            return False
        self.settings.pop(self.next, None)
        instance = Instance(self.next, ghost.part, ghost.pose, ghost.parent, ghost.socket)
        self.next += 1
        self.instances[instance.id] = instance
        self.journal.append((True, instance))
        return True

    def aimed(self, eye, way):
        """Id of the nearest placed part on the line of sight, or None."""
        found, nearest = None, REACH
        for instance in self.instances.values():
            x, y, z, quarters = instance.pose
            wide, high, deep = PARTS[instance.part].size
            # The ray in the frame of the part
            ex, ez = turned(eye[0] - x, eye[2] - z, -quarters)
            wx, wz = turned(way[0], way[2], -quarters)
            distance = ray_box((ex, eye[1] - y, ez), (wx, way[1], wz), (-wide / 2, 0., -deep / 2),
                               (wide / 2, high, deep / 2))
            if distance is not None and distance < nearest:
                found, nearest = instance.id, distance
        return found

    def remove(self, ident):
        """Takes a part back to stock. Returns why it cannot, or ""."""
        if ident not in self.instances:
            return "nothing"
        if any(i.parent == ident for i in self.instances.values()):
            return "supports"
        self.journal.append((False, self.instances.pop(ident)))
        return ""

    def undo(self):
        if not self.journal:
            return False
        placed, instance = self.journal.pop()
        if placed:
            del self.instances[instance.id]
        else:
            self.instances[instance.id] = instance
        return True

    def state(self):
        return [[i.id, i.part, list(i.pose), i.parent, i.socket, self.setting(i.id)]
                for i in self.instances.values()]

    @classmethod
    def restore(cls, state):
        """Raises on a state that does not hold together."""
        built = cls()
        for ident, part, pose, parent, socket, *value in state:
            x, y, z = (float(v) for v in pose[:3])
            if part not in PARTS or not all(map(math.isfinite, (x, y, z))) or ident in built.instances:
                raise ValueError(f"unknown part: {part!r}")
            if parent is not None and PARTS[built.instances[parent].part].sockets[socket].type != PARTS[part].accepts:
                raise ValueError(f"part {ident} on the wrong socket")
            built.instances[int(ident)] = Instance(int(ident), part, (x, y, z, int(pose[3])), parent, socket)
            if value and value[0] is not None:
                low, high, _ = SETTINGS[part]
                built.settings[int(ident)] = min(high, max(low, int(value[0])))
        if any(built.left(part) < 0 for part in PARTS):
            raise ValueError("more parts than the stock")
        built.next = max(built.instances, default=0) + 1
        return built
