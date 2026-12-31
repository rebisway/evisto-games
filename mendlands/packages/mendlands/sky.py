"""The hour and the weather for the shader. They are hidden in the direction of the light, the only number common to a whole scene:
it leans by a hundredth of a radian at most, too little to be seen on the shadows. See the top of shader.py for the way back."""
import math
from random import Random

from .terrain import SUN

LEAN = .01                  # radians for a whole day, and for the thickest weather
UP, WAY = math.asin(SUN[1]), math.atan2(SUN[0], SUN[2])
SOFT = 1.2                  # seconds the weather takes to change, more or less
NOON = 12.


def light(hour=NOON, cover=0.):
    """Direction towards the sun. `cover`: from 0, clear, to 1, overcast by a shower, then to 2, full of sand."""
    up, way = UP + LEAN * (.1 + .8 * (hour % 24) / 24), WAY + LEAN * (.1 + .8 * cover / 2)
    return math.cos(up) * math.sin(way), math.sin(up), math.cos(up) * math.cos(way)


def night(hour):
    """How dark it is, from 0 to 1, as in the shader."""
    from .terrain import smooth
    hour %= 24
    return max(smooth(19.6, 21.6, hour), 1 - smooth(4.6, 6.4, hour))


class Weather:
    """The weather of the picture, which follows that of the game without jumps."""

    def __init__(self):
        self.cover = 0.
        self.time, self.next, self.after = 0., 4., -1.
        self.rolls = False          # the thunder is to be heard
        self.rng = Random(8)

    def update(self, wanted, dt):
        """`wanted`: 0 clear, up to 1 rain, from 1 to 2 sand, see light()."""
        if wanted > 1:              # the sand has its own rise
            self.cover = wanted
        elif self.cover > 1:
            self.cover = 0.
        else:
            self.cover += (wanted - self.cover) * (1 - math.exp(-dt / SOFT))
        return self.cover

    def flash(self, thunder, dt):
        """Whether the sky is lit by lightning now. The thunder rolls a little later."""
        self.time += dt
        if self.after >= 0:
            self.after -= dt
            if self.after < 0:
                self.rolls = True
        if not thunder:
            self.next = max(self.next, self.time + 1)
            return False
        if self.time > self.next + .16:
            self.next, self.after = self.time + self.rng.uniform(5, 16), self.rng.uniform(.4, 2.)
        since = self.time - self.next
        return 0 <= since < .05 or .09 <= since < .16
