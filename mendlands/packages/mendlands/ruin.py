"""What was left behind on a land: a machine, a building or a dead tree."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Ruin:
    kind: str
    x: float
    z: float
    turn: float = 0.        # 0 looks towards +z
    scale: float = 1.

    def place(self, x, z):
        """Point of the map for a point given from the middle of the ruin."""
        s, c = self.scale * math.sin(self.turn), self.scale * math.cos(self.turn)
        return self.x + x * c + z * s, self.z + z * c - x * s
