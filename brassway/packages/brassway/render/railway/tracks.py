"""Fixed rails, sleepers, buffers, and the blades showing the route of the switch."""
import math

from ...sim.level import COLORS
from ..geometry import BRASS, PLANKS, RUST
from .meshes import GAUGE, RAIL, SLEEPER, STEEL, TIMBER, box, copies, pieces, shifted

BLADES = 3.2                # length of rail showing which way the switch is set


class TracksView:
    def __init__(self, ui, track):
        rail = box(ui, 0.07, 0.07, RAIL + 0.04)
        sleeper = box(ui, 1.15, 0.03, 0.16)
        blade = box(ui, 0.09, 0.08, RAIL + 0.04)
        steel, timber = [], []
        for edge in track.edges.values():
            if edge.id == "deck":           # drawn with the platform, which moves
                continue
            for position, yaw, _ in pieces(edge, RAIL):
                steel += [(*shifted(position, yaw, side, 0.05), yaw) for side in (-GAUGE / 2, GAUGE / 2)]
            timber += [(*shifted(position, yaw, 0, 0.018), yaw) for position, yaw, _ in pieces(edge, SLEEPER)]
        self.static = [{"mesh": rail, "color": STEEL, "transforms": copies(ui, steel), "params": (RUST, 0, 0, 0)},
                       {"mesh": sleeper, "color": TIMBER, "transforms": copies(ui, timber), "params": (PLANKS, 0, 0, 0)}]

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

        self.blades = {}        # (node, setting) -> draw
        for node, (_, branches) in track.switches.items():
            for setting, branch in branches.items():
                edge = track.edges[branch]
                span = (0., BLADES) if edge.start == node else (edge.length - BLADES, edge.length)
                places = [(*shifted(p, yaw, side, 0.065), yaw) for p, yaw, _ in pieces(edge, RAIL, *span)
                          for side in (-GAUGE / 2, GAUGE / 2)]
                self.blades[node, setting] = {"mesh": blade, "color": COLORS["brass"],
                                              "transforms": copies(ui, places), "params": (BRASS, 0, 0, 0)}
