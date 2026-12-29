"""Probe: time of a picture of the quarry, by quality level and by samples per pixel. The screen caps the frames, so the scene is
drawn COPIES times in each of them."""
from dataclasses import replace
import time

from reclaim.game import Game, register
from reclaim.quality import LEVELS

COPIES = 8
FRAMES = 60         # timed, once the relief and its objects are there
CASES = [(level, level.samples) for level in LEVELS] + [(LEVELS[2], samples) for samples in (1, 2, 8)]

register(ui)
ui.register("cost_done", "out", kind="number")
for level, samples in CASES:
    ui.register(f"cost_{level.name}_{samples}", "out", kind="number")
game = Game()
game.camera.update(game.world.terrain, 0, side=0, ahead=0, turn=0, tilt=0, notches=0, aim=None)
case = 0
times = []


def draw(ui):
    global case
    if case == len(CASES):
        ui.shared["cost_done"] = 1
        return
    level, samples = CASES[case]
    level = replace(level, samples=samples)
    world, camera, renderer = game.world, game.camera, game.renderer
    for _ in range(COPIES):
        renderer.draw(ui, world.terrain, camera, level, None, None, 604)
    if renderer.waiting(world.terrain, level, camera.x, camera.z):
        return
    times.append(time.perf_counter())
    if len(times) == FRAMES + 20:
        ui.shared[f"cost_{level.name}_{samples}"] = 1000 * (times[-1] - times[20]) / (FRAMES - 1) / COPIES
        times.clear()
        case += 1
