"""The walker: where they are, where they look, and the velocity their keys ask for."""
import math

from .level import EYE, SPAWN

WALK, RUN = 3.2, 5.5                # m/s
STEEPEST = 1.4                      # radians of pitch, up or down

# Both keyboard layouts at once: ZQSD (AZERTY), WASD (QWERTY) and the arrows
FORWARD, BACK = ("z", "w", "up"), ("s", "down")
LEFT, RIGHT = ("q", "a"), ("d",)
TURN_LEFT, TURN_RIGHT = ("left",), ("right",)
RUN_KEY = "shift"
KEYS = (*FORWARD, *BACK, *LEFT, *RIGHT, *TURN_LEFT, *TURN_RIGHT, RUN_KEY)


def axis(key_down, more, less):
    """-1, 0 or 1 from two groups of keys; `key_down(name)` tells whether a key is held."""
    return any(map(key_down, more)) - any(map(key_down, less))


class Player:
    def __init__(self):
        self.position = self.previous = SPAWN       # centre of the capsule, last two steps
        self.yaw = self.pitch = 0.                  # radians: yaw 0 looks at +z, positive turns right
        self.grounded = True

    def look(self, turn, rise):
        self.yaw = (self.yaw + turn) % math.tau
        self.pitch = min(STEEPEST, max(-STEEPEST, self.pitch + rise))

    def velocity(self, ahead, side, run=False):
        """Horizontal velocity for the inputs; diagonals are no faster."""
        length = math.hypot(ahead, side)
        if not length:
            return 0., 0., 0.
        speed = (RUN if run else WALK) / length
        sin, cos = math.sin(self.yaw), math.cos(self.yaw)
        return (ahead * sin + side * cos) * speed, 0., (ahead * cos - side * sin) * speed

    def moved(self, position, grounded):
        """Records the result of a simulation step."""
        self.previous, self.position, self.grounded = self.position, tuple(position), bool(grounded)

    def place(self, position):
        """Teleports: nothing to interpolate from."""
        self.position = self.previous = tuple(position)

    def eye(self, alpha=1.):
        """Eye position between the last two steps, `alpha` from 0 to 1."""
        x, y, z = (a + (b - a) * alpha for a, b in zip(self.previous, self.position))
        return x, y + EYE, z

    def target(self, alpha=1., eye=None):
        """A point one metre ahead of the eye, which `eye` overrides."""
        x, y, z = eye or self.eye(alpha)
        flat = math.cos(self.pitch)
        return x + flat * math.sin(self.yaw), y + math.sin(self.pitch), z + flat * math.cos(self.yaw)
