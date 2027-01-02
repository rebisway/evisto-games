"""Rails and sleepers."""
from ...render.geometry import PLANKS, RUST
from ..palette import DARK_WOOD
from .sizes import X


def track(b):
    for side in (-0.42, 0.42):
        b.chamfered((X + side - 0.035, 0.02, 14.4), (X + side + 0.035, 0.1, 25.4), RUST, "#6A4636", 0.018)
    for i in range(20):
        z = 14.6 + 0.56 * i
        b.chamfered((X - 0.65, 0.002, z), (X + 0.65, 0.04, z + 0.2), PLANKS, DARK_WOOD, 0.012)
