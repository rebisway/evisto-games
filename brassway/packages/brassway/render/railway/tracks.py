"""Fixed rails, sleepers, buffers, and the blades showing the route of the switch."""
import math

from ...sim.level import COLORS
from ..geometry import BRASS, IRON, PLANKS, RUST
from .meshes import GAUGE, RAIL, SLEEPER, STEEL, TIMBER, box, copies, pieces, shifted
from .profile import fastenings, rail, sleeper

BLADES = 3.2                # length of rail showing which way the switch is set


class TracksView:
    def __init__(self, ui, track):
        piece = rail(ui, RAIL + 0.01)
        steel, ties, worn = [], [], []
        for edge in track.edges.values():
            if edge.id == "deck":           # drawn with the platform, which moves
                continue
            for position, yaw, _ in pieces(edge, RAIL):
                steel += [(*shifted(position, yaw, side, 0.), yaw) for side in (-GAUGE / 2, GAUGE / 2)]
            for i, (position, yaw, _) in enumerate(pieces(edge, SLEEPER)):
                # Every third timber is a newer one, laid slightly askew
                skew = 0.035 * math.sin(i * 2.3)
                (worn if i % 3 == 1 else ties).append((*position, yaw + skew))
        plates = fastenings(ui, GAUGE)
        timber = sleeper(ui)
        self.static = [{"mesh": piece, "color": STEEL, "transforms": copies(ui, steel), "params": (RUST, 0, 0, 0)}]
        for places, color in ((ties, TIMBER), (worn, "#77583C")):
            self.static += [{"mesh": timber, "color": color, "transforms": copies(ui, places), "params": (PLANKS, 0, 0, 0)},
                            {"mesh": plates, "color": "#3A3432", "transforms": copies(ui, places), "params": (IRON, 0, 0, 0)}]

        # Buffers: a timber beam across the end of the rails
        beam = box(ui, 1.1, 0.16, 0.14)
        stop = box(ui, 0.12, 0.3, 0.16)
        for edge, s in track.dead_ends():
            position, yaw = edge.pose(s)
            self.static.append({"mesh": beam, "color": COLORS["brick"], "at": shifted(position, yaw, 0, 0.32),
                                "turn": yaw / math.tau})
            for side in (-GAUGE / 2, GAUGE / 2):
                self.static.append({"mesh": stop, "color": COLORS["iron"], "at": shifted(position, yaw, side, 0.15),
                                    "turn": yaw / math.tau})

        blade = box(ui, 0.05, 0.014, RAIL + 0.01)
        self.blades = {}        # (node, setting) -> draw
        for node, (_, branches) in track.switches.items():
            for setting, branch in branches.items():
                edge = track.edges[branch]
                span = (0., BLADES) if edge.start == node else (edge.length - BLADES, edge.length)
                places = [(*shifted(p, yaw, side, 0.092), yaw) for p, yaw, _ in pieces(edge, RAIL, *span)
                          for side in (-GAUGE / 2, GAUGE / 2)]
                self.blades[node, setting] = {"mesh": blade, "color": COLORS["brass"],
                                              "transforms": copies(ui, places), "params": (BRASS, 0, 0, 0)}
