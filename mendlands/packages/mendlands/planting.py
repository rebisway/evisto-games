"""Places where the player wants a seed planted."""
from dataclasses import dataclass

EFFORT = 10             # of a hole dug, filled and watered, against the speed of the tools, see agents.TOOLS


@dataclass(eq=False)
class Spot:
    """Stands for a piece of waste in what the inhabitants choose from: the same names tell the same things."""
    kind: str
    x: float
    z: float
    agent: int | None = None
    marked: bool = True
    gone: bool = False
    kg: int = EFFORT
    task = "plant"
    loose = False
    ruin = None

    @property
    def place(self):
        return self.x, self.z
