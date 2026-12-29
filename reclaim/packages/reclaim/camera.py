"""Camera turning around a point of the ground."""
import math

NEAREST, FARTHEST = 14., 190.
LOWEST, HIGHEST = math.radians(18), math.radians(80)
MARGIN = 2.     # metres kept between the eye and the ground


class Camera:
    def __init__(self, x, z):
        self.x, self.z = x, z
        self.y = None
        self.yaw, self.pitch = math.radians(35), math.radians(38)
        self.distance = self.wanted = 135.

    def update(self, terrain, dt, side=0, ahead=0, turn=0, tilt=0, notches=0, aim=None):
        """Apply the inputs of a frame; `aim` is the (x, z) point which the zoom comes closer to."""
        sin, cos = math.sin(self.yaw), math.cos(self.yaw)
        length = math.hypot(side, ahead) or 1.
        step = .7 * self.distance * dt / length
        self.x += (side * cos + ahead * sin) * step
        self.z += (ahead * cos - side * sin) * step
        self.yaw = (self.yaw + 1.6 * turn * dt) % math.tau
        self.pitch = min(HIGHEST, max(LOWEST, self.pitch + .9 * tilt * dt))

        self.wanted = min(FARTHEST, max(NEAREST, self.wanted * .87 ** notches))
        distance = self.distance + (self.wanted - self.distance) * (1 - math.exp(-12 * dt))
        if aim and distance < self.distance:
            closer = 1 - distance / self.distance
            self.x += (aim[0] - self.x) * closer
            self.z += (aim[1] - self.z) * closer
        self.distance = distance

        self.x = min(terrain.size_m, max(0., self.x))
        self.z = min(terrain.size_m, max(0., self.z))
        ground = terrain.height(self.x, self.z)
        self.y = ground if self.y is None else self.y + (ground - self.y) * (1 - math.exp(-6 * dt))
        self.floor = -math.inf
        x, _, z = self.eye
        if terrain.cell(x, z):
            self.floor = terrain.height(x, z) + MARGIN

    @property
    def target(self):
        return self.x, self.y, self.z

    @property
    def eye(self):
        flat = self.distance * math.cos(self.pitch)
        return (self.x - flat * math.sin(self.yaw),
                max(self.floor, self.y + self.distance * math.sin(self.pitch)),
                self.z - flat * math.cos(self.yaw))
