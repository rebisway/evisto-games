"""The wagon, with its boarding steps, bench, brake post and the gondola it carries."""
import math

from ...sim.aim import BRAKE_AT, STEP_BOXES
from ...sim.level import COLORS
from ...sim.rail import LENGTH, WHEELBASE, WIDTH
from .gondola import fittings, wood
from .meshes import GAUGE, STEEL, lit, shifted
from .parts import bench, chassis, end_beam, grip, planks, post, step, wheelset


class WagonView:
    def __init__(self, ui):
        self.deck = planks(ui, WIDTH, 0.14, LENGTH, 7)
        self.frame = chassis(ui, LENGTH - 0.2, WHEELBASE)
        self.board = end_beam(ui, WIDTH)
        self.wheels = wheelset(ui, GAUGE)
        self.post = post(ui, 0.52)
        self.grip = grip(ui, 0.28)
        self.treads = [step(ui, -1 if low[0] > 0 else 1) for low, _ in STEP_BOXES]
        self.bench = bench(ui)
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
            yield part(self.wheels, STEEL, 0, 0.26, end * WHEELBASE / 2)
        for tread, (low, high) in zip(self.treads, STEP_BOXES):
            yield part(tread, lit(COLORS["brass"]) if target == "step" else COLORS["brass"], (low[0] + high[0]) / 2, 0.22, 0)
        yield part(self.gondola, body, 0, 0, 0)
        yield part(self.fittings, COLORS["brass"], 0, 0, 0)
        yield part(self.bench, COLORS["brick"], 0, 0.7, -0.08)
        side, ahead = BRAKE_AT
        yield part(self.post, lit(COLORS["iron"]) if target == "brake" else COLORS["iron"], side, 0.8, ahead)
        # The handle lies across the post when the brake is on, along it when released
        yield part(self.grip, lit(COLORS["brass"]) if target == "brake" else COLORS["brass"], side, 1.08, ahead,
                   turn if rail.braked else turn + 0.25)
