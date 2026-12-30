"""Probe: time of a picture of the quarry, by quality level and by view. The screen caps the frames, so the scene is
drawn COPIES times in each of them."""
import math
import time

from mendlands.game import Game, register
from mendlands.nature import flourish
from mendlands.quality import LEVELS
from mendlands.visit import WalkCamera

COPIES = 5
FRAMES = 18         # timed, once the relief and its objects are there
VIEWS = {"whole": (262, 262, 35, 45, 560), "start": (262, 262, 35, 38, 300), "low": (200, 330, 200, 18, 130),
         "horizon": (262, 262, 250, 7, 170), "near": (425, 150, 60, 22, 34),
         "camp": (58, 97, 200, 14, 10), "giant": (194, 312, 115, 14, 62),
         "plant": (412, 200, -20, None, 0), "grass": (92, 112, 40, None, 0),
         "pond": (142, 70, 118, None, 0), "grove": (190, 72, -55, None, 0)}      # the last ones on foot
CASES = [(level, view) for level in LEVELS for view in VIEWS]

register(ui)
ui.register("cost_done", "out", kind="number")
for level, view in CASES:
    for name in ("ms", "python", "load", "objects"):
        ui.register(f"cost_{level.name}_{view}_{name}", "out", kind="number")
game = Game()
flourish(game.world.settlement)
case = 0
since = None
times, costs = [], []


def draw(ui):
    global case, since
    if case == len(CASES):
        ui.shared["cost_done"] = 1
        return
    level, view = CASES[case]
    x, z, yaw, pitch, distance = VIEWS[view]
    terrain, camera, renderer = game.world.terrain, game.camera, game.renderer
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch or 0)
    camera.distance = camera.wanted = distance
    camera.update(terrain, 1)
    if pitch is None:
        camera = WalkCamera()
        camera.yaw, camera.place = math.radians(yaw), (x, terrain.height(x, z) + 1.65, z)
    now = time.perf_counter()
    since = since or now
    if renderer.waiting(terrain, level, camera.eye) or renderer.changed or renderer.level != level:
        renderer.draw(ui, terrain, camera, level, None, None, 604)
        return
    name = f"cost_{level.name}_{view}_"
    if not times:
        ui.shared[name + "load"] = now - since
    things = game.things.draws(ui, game.world, camera, None, 0) + game.nature.draws(ui, game.world.settlement, camera, level, 0)
    if game.nature.missing or game.nature.wanted or game.nature.making:       # some plants are still to be made
        renderer.draw(ui, terrain, camera, level, None, None, 604, things, 0, game.nature.mirror)
        return
    for _ in range(COPIES):
        renderer.draw(ui, terrain, camera, level, None, None, 604, things, 0, game.nature.mirror)
    times.append(now)
    if len(times) == FRAMES + 8:
        ui.shared[name + "ms"] = 1000 * (times[-1] - times[8]) / (FRAMES - 1) / COPIES
        start = time.perf_counter()
        for _ in range(20):
            renderer.waiting(terrain, level, camera.eye)
        ui.shared[name + "python"] = 1000 * (time.perf_counter() - start) / 20
        ui.shared[name + "objects"] = sum(len(t) // 8 for block in renderer.objects.values() for t in block.values())
        times.clear()
        since = None
        case += 1
