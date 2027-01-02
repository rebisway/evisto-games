"""The lever of the switch."""
import math

from ...sim.aim import LEVER
from ...sim.level import COLORS
from .meshes import lit
from .parts import lever_arm, lever_base

LEAN = 0.09                 # turns of the lever away from upright


class LeverView:
    def __init__(self, ui):
        self.base = lever_base(ui)
        self.arm = lever_arm(ui)
        self.knob = ui.mesh_shape("sphere", 0.09)

    def draws(self, rail, target):
        x, y, z = LEVER
        lean = LEAN if rail.switches["points"] == "branch" else -LEAN       # towards the side of the route
        angle = lean * math.tau
        tip = lambda length: (x + math.sin(angle) * length, y + 0.12 + math.cos(angle) * length, z)
        paint = lit if target == "lever" else str
        yield {"mesh": self.base, "color": COLORS["iron"], "at": (x, y + 0.09, z)}
        yield {"mesh": self.arm, "color": paint(COLORS["teal"]), "at": tip(0.47), "turn": (0, 0, -lean)}
        yield {"mesh": self.knob, "color": paint(COLORS["brass"]), "at": tip(0.95)}
