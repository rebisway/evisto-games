"""Horloge logique indépendante du rendu et de Jolt."""
from dataclasses import dataclass
import math

SPEEDS = (1, 2, 4, 8)
MINUTES_PER_TICK = 2
TICKS_PER_DAY = 1440 // MINUTES_PER_TICK
# Real seconds of a simulated day at speed 1
DAY_LENGTHS = (120, 300, 600)
DEFAULT_DAY = 300
MAX_TICKS_PER_FRAME = 16


@dataclass
class Clock:
    tick: int = 0
    pending_ticks: float = 0.0
    speed: int = 1
    paused: bool = False
    day_seconds: int = DEFAULT_DAY

    @property
    def minutes(self):
        return self.tick * MINUTES_PER_TICK

    def advance(self, seconds):
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("Durée réelle invalide")
        if self.paused:
            return 0
        self.pending_ticks += seconds * TICKS_PER_DAY / self.day_seconds * self.speed
        steps = min(MAX_TICKS_PER_FRAME, int(self.pending_ticks + 1e-9))
        self.pending_ticks = max(0.0, self.pending_ticks - steps)
        self.tick += steps
        return steps
