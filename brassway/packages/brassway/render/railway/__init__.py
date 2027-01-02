"""Rails, lever, platform and wagon as draws of scene3d. Reads the yard and never changes it."""
from ...sim.level import COLORS
from ..geometry import BRASS, IRON, PLANKS
from .hoist import HoistView
from .lever import LeverView
from .meshes import lit
from .platform import PlatformView
from .tracks import TracksView
from .wagon import WagonView


class RailView:
    def __init__(self, ui, track):
        self.tracks = TracksView(ui, track)
        self.platform = PlatformView(ui, track)
        self.lever = LeverView(ui)
        self.hoist = HoistView(ui)
        self.wagon = WagonView(ui)

    def draws(self, rail, target, alpha=1.):
        yield from self.tracks.static
        yield from self.hoist.draws(rail.lift, alpha)
        for node, setting in rail.switches.items():
            yield self.tracks.blades[node, setting]
        for draw in (*self.platform.draws(rail.lift, target, alpha), *self.lever.draws(rail, target),
                     *self.wagon.draws(rail, target, alpha)):
            # Moving parts: wood, brass or painted iron according to their colour
            wood = draw["color"] in (COLORS["wood"], lit(COLORS["wood"]))
            brass = draw["color"] in (COLORS["brass"], lit(COLORS["brass"]))
            draw.setdefault("params", (PLANKS if wood else BRASS if brass else IRON, 0, 0, 0))
            yield draw
