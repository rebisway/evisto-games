"""Probe: the game with keys X and V, which raise a corner inside a chunk, then the corner shared by four."""
import time

from mendlands import game as module
from mendlands.camera import Camera
from mendlands.game import Game, register

module.KEYS += ("x", "v")
register(ui)
for name in ("dirty", "fps", "ms", "worst", "sent"):
    ui.register("probe_quarry_" + name, "out", kind="number")
game = Game()
game.camera = Camera(262, 262)
game.quality.watch = lambda *_: None    # the uploads counted do not depend on the speed of the computer
frames, costs = [], []
before = 0      # uploads when the relief last changed


def draw(ui):
    global before
    terrain = game.world.terrain
    for key, corner in (("x", (120, 120)), ("v", (128, 128))):
        if ui.key(key):
            terrain.raise_corner(*corner, 4)
            before = game.renderer.uploads
    start = time.perf_counter()
    game.draw(ui)
    frames.append(start)
    costs.append(time.perf_counter() - start)
    del frames[:-60], costs[:-60]
    ui.shared["probe_quarry_ms"] = 1000 * sorted(costs)[len(costs) // 2]
    ui.shared["probe_quarry_worst"] = 1000 * max(costs)
    ui.shared["probe_quarry_fps"] = (len(frames) - 1) / (frames[-1] - frames[0]) if len(frames) > 1 else 0
    ui.shared["probe_quarry_sent"] = game.renderer.uploads - before
    ui.shared["probe_quarry_dirty"] = len(terrain.dirty)
