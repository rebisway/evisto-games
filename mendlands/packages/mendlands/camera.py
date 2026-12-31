"""Camera turning around a point of the ground."""
import math

from .flight import Approach
from .horizon import Horizon

NEAREST, FARTHEST = 6., 620.
WIDEST = 2.4    # width of the picture for a height of 1, or a little more
LOWEST, HIGHEST = math.radians(5), math.radians(80)
MARGIN = 1.4    # metres kept between the eye and the ground
ARRIVED, LEVELLED = 18., math.radians(20)  # distance and pitch at the end of an approach

SHADED = 60., 330.      # metres: least and greatest radius of the ball of the shadows


def stepped(radius):
    least, most = SHADED
    return min(most, least * 1.25 ** math.ceil(math.log(max(radius, least) / least, 1.25)))


class Camera:
    fov = 36        # degrees, from bottom to top

    def __init__(self, x, z):
        self.x, self.z = x, z
        self.y = None
        self.yaw, self.pitch = math.radians(35), math.radians(38)
        self.distance = self.wanted = 300.
        self.horizon = Horizon()
        self.approach = None

    def beside(self, x, z, distance, aside):
        """The point to look at from this distance for a place to be `aside` metres, for each metre of the distance, on the left of the middle."""
        return x + aside * distance * math.cos(self.yaw), z - aside * distance * math.sin(self.yaw)

    def fly_to(self, x, z, aside=0.):
        """Come quickly to a place, `aside` as in beside(); from nearby, closer still."""
        near = max(NEAREST, min(ARRIVED, .4 * self.distance))
        x, z = self.beside(x, z, near, aside)
        self.approach = Approach((self.x, self.z, math.log(self.distance), self.pitch), (x, z, math.log(near), min(self.pitch, LEVELLED)))

    def fly(self, dt):
        """Go on with an approach."""
        part = self.approach.step(dt)
        x, z, distance, self.pitch = self.approach.between(part)
        self.distance = self.wanted = math.exp(distance)
        # the place aimed at stays on the same line of the picture while it grows
        first, last = (math.exp(way[2]) for way in (self.approach.start, self.approach.end))
        if first > 1.2 * last:
            x, z, *_ = self.approach.between((first - self.distance) / (first - last))
        self.x, self.z = x, z
        if self.approach.over:
            self.approach = None

    def turn(self, yaw, pitch):
        """Turn around the point looked at, by so many radians."""
        self.approach = None
        self.yaw = (self.yaw + yaw) % math.tau
        self.pitch = min(HIGHEST, max(LOWEST, self.pitch + pitch))

    def update(self, terrain, dt, side=0, ahead=0, turn=0, tilt=0, notches=0, aim=None):
        """Apply the inputs of a frame; `aim` is the (x, z) point which the zoom comes closer to."""
        if side or ahead or turn or tilt or notches:
            self.approach = None        # the player takes over
        if self.approach:
            self.fly(dt)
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
        self.floor = terrain.ground(x, z) + MARGIN

    @property
    def nearest(self):
        """Distance under which nothing is drawn: the further it is, the better the distances are told apart."""
        return max(.4, .25 * (self.eye[1] - self.floor + MARGIN))

    @property
    def target(self):
        return self.x, self.y, self.z

    @property
    def eye(self):
        flat = self.distance * math.cos(self.pitch)
        return (self.x - flat * math.sin(self.yaw),
                max(self.floor, self.y + self.distance * math.sin(self.pitch)),
                self.z - flat * math.cos(self.yaw))

    def shaded(self, terrain):
        """Ball (x, y, z, radius) where the shadows are cast. The radius goes by steps, or the shadows would tremble in a zoom."""
        return *self.target, stepped(1.1 * self.distance)

    def look_around(self, terrain):
        """Find a part of what the relief hides, once a frame."""
        self.horizon.update(terrain, self.eye)

    def hidden(self, terrain, x, y, z, radius):
        """Whether the relief hides a ball whose top is at the height `y`."""
        return self.horizon.hides(terrain, self.eye, x, y, z, radius)

    def sight(self):
        """A function which tells whether a ball (x, y, z, radius) may be in the picture."""
        eye = self.eye
        ahead = [a - b for a, b in zip(self.target, eye)]
        length = math.sqrt(sum(v * v for v in ahead))
        ax, ay, az = (v / length for v in ahead)
        flat = math.hypot(ax, az)
        rx, rz = az / flat, -ax / flat
        ux, uy, uz = -ay * ax / flat, flat, -ay * az / flat
        high = math.tan(math.radians(self.fov / 2))
        wide = high * WIDEST
        # A ball touches the picture when it goes past none of the slanted sides
        beyond_high, beyond_wide = math.hypot(1, high), math.hypot(1, wide)

        def sees(x, y, z, radius):
            x, y, z = x - eye[0], y - eye[1], z - eye[2]
            deep = x * ax + y * ay + z * az
            return (deep > -radius and abs(x * rx + z * rz) < deep * wide + radius * beyond_wide
                    and abs(x * ux + y * uy + z * uz) < deep * high + radius * beyond_high)
        return sees
