"""The wagon, with its boarding steps, bench, brake post and the gondola it carries."""
import math

from ...sim.aim import BRAKE_AT, STEP_BOXES
from ...sim.level import COLORS
from ...sim.rail import LENGTH, WHEELBASE, WIDTH
from .gondola import fittings, wood
from .meshes import GAUGE, STEEL, box, lit, shifted


class WagonView:
    def __init__(self, ui):
        self.deck = box(ui, WIDTH, 0.14, LENGTH)
        self.frame = box(ui, 0.7, 0.14, LENGTH - 0.2)
        self.board = box(ui, WIDTH, 0.14, 0.08)
        self.wheel = ui.mesh_shape("cylinder", 0.17, 0.09)
        self.post = box(ui, 0.06, 0.52, 0.06)
        self.grip = box(ui, 0.28, 0.07, 0.07)
        self.tread = box(ui, 0.22, 0.06, 0.6)
        self.bench = box(ui, 0.55, 0.1, 0.3)
        self.bench_leg = box(ui, 0.45, 0.12, 0.08)
        self.gondola, self.fittings = wood(ui), fittings(ui)

    def draws(self, rail, target, alpha):
        centre, yaw = rail.pose(alpha)
        turn = yaw / math.tau

        def part(mesh, color, side, up, ahead, turned=turn):
            return {"mesh": mesh, "color": color, "at": shifted(centre, yaw, side, up, ahead), "turn": turned}

        body = lit(COLORS["wood"]) if target == "wagon" else COLORS["wood"]
        yield part(self.frame, COLORS["iron"], 0, 0.33, 0)
        yield part(self.deck, body, 0, 0.47, 0)
        for end in (-1, 1):
            yield part(self.board, COLORS["teal"], 0, 0.61, end * (LENGTH / 2 - 0.04))
            for side in (-GAUGE / 2, GAUGE / 2):
                yield part(self.wheel, STEEL, side, 0.25, end * WHEELBASE / 2, (turn, 0, 0.25))
        for low, high in STEP_BOXES:
            yield part(self.tread, lit(COLORS["brass"]) if target == "step" else COLORS["brass"], (low[0] + high[0]) / 2, 0.22, 0)
        yield part(self.gondola, body, 0, 0, 0)
        yield part(self.fittings, COLORS["brass"], 0, 0, 0)
        yield part(self.bench_leg, COLORS["iron"], 0, 0.6, -0.08)
        yield part(self.bench, COLORS["brick"], 0, 0.7, -0.08)
        side, ahead = BRAKE_AT
        yield part(self.post, lit(COLORS["iron"]) if target == "brake" else COLORS["iron"], side, 0.8, ahead)
        # The handle lies across the post when the brake is on, along it when released
        yield part(self.grip, lit(COLORS["brass"]) if target == "brake" else COLORS["brass"], side, 1.08, ahead,
                   turn if rail.braked else turn + 0.25)
