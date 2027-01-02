"""The drawing of a paper held up, in the units of the overlay."""
from ..sim.drawings import DRAWINGS

INK = "#4A321A"


def draw(ui, name, at, scale):
    for stroke, weight in DRAWINGS[name]:
        ui.polyline([(at[0] + x * scale, at[1] + y * scale) for x, y in stroke], color=INK,
                    width=max(0.8, 2. * weight * scale))
