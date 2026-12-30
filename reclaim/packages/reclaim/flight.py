"""Quick approach of a place: the double click which asks for it, and the way there."""
import math

DOUBLE = .35        # seconds between the two presses
LASTS = 1.1         # seconds of an approach


class DoubleClick:
    def __init__(self):
        self.down, self.at, self.aim = False, -math.inf, None

    def press(self, left, aim, now):
        """The place aimed at by the first of two quick presses, at the second one; else None."""
        pressed, self.down = left and not self.down, left
        if not pressed:
            return None
        if now - self.at < DOUBLE and self.aim:
            self.at = -math.inf
            return self.aim
        self.at, self.aim = now, aim
        return None


class Approach:
    """Values going from the ones to the others, slowly at both ends."""

    def __init__(self, start, end):
        self.start, self.end, self.time = start, end, 0.

    @property
    def over(self):
        return self.time >= LASTS

    def step(self, dt):
        """How much of the way is done, from 0 to 1."""
        self.time = min(LASTS, self.time + dt)
        part = self.time / LASTS
        return part * part * part * (part * (6 * part - 15) + 10)

    def between(self, part):
        return [a + (b - a) * part for a, b in zip(self.start, self.end)]
