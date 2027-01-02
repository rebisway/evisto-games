"""Probe: the whole map, then the ground from near, with the time of each part of a frame once everything is there."""
import math
import time

from mendlands.game import Game, register
from mendlands.quality import LEVELS

VIEWS = (("whole", 258, 246, 35, 45, 560), ("start", 258, 246, 35, 38, 300), ("low", 250, 330, 200, 18, 130),
         ("near", 370, 130, 60, 22, 34), ("horizon", 262, 262, 250, 7, 170), ("camp", 70, 100, 40, 12, 60))

register(ui)
for name in ("view", "settled", "frames", "ms_draw", "ms_waiting", "draws", "objects"):
    ui.register("probe_map_views_map_" + name, "out", kind="number")
game = Game()
view = frames = settled = 0
costs, waits = [], []


def draw(ui):
    global view, frames, settled
    if ui.key("v"):
        view, frames, settled = (view + 1) % len(VIEWS), 0, 0
    ui.capture_keys(keys=["v"])
    _, x, z, yaw, pitch, distance = VIEWS[view]
    camera, terrain, renderer = game.camera, game.world.terrain, game.renderer
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance
    camera.update(terrain, 1)
    start = time.perf_counter()
    renderer.draw(ui, terrain, camera, LEVELS[2], None, None, 640)
    middle = time.perf_counter()
    work = renderer.waiting(terrain, LEVELS[2], camera.eye)
    costs.append(middle - start)
    waits.append(time.perf_counter() - middle)
    del costs[:-60], waits[:-60]
    frames += 1
    if work and not settled:
        ui.shared["probe_map_views_map_frames"] = frames
    settled = not work
    ui.shared["probe_map_views_map_view"], ui.shared["probe_map_views_map_settled"] = view, int(settled)
    ui.shared["probe_map_views_map_ms_draw"] = 1000 * sorted(costs)[len(costs) // 2]
    ui.shared["probe_map_views_map_ms_waiting"] = 1000 * sorted(waits)[len(waits) // 2]
    ui.shared["probe_map_views_map_draws"] = len(renderer.meshes)
    ui.shared["probe_map_views_map_objects"] = sum(len(t) // 8 for block in renderer.objects.values() for t in block.values())
