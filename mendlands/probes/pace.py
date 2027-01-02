"""Probe: the frame rate in high quality of the desert, the camp, an old forest by day, at night and in the rain, with and without its animals.
Key B goes to the next view."""
import math
import time

from mendlands.game import Game, register
from mendlands.lake import BANKS, SOURCE
from mendlands.land import here
from mendlands.nature import flourish

register(ui)
for name in ("fps", "ms", "worst", "draws", "card"):
    ui.register("probe_pace_" + name, "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
game.quality.choose("high")
town, clock, lake = game.world.settlement, game.world.clock, game.world.settlement.lake
WOOD = (158, 66, 85, 20, 24)
# x, z, metres, direction and slope, then hour, weather, forest, animals
VIEWS = [((66, 98, 300, 35, 38), 11, 0, 0, 0), ((58, 96, 26, 30, 16), 11, 0, 0, 0), (WOOD, 11, 0, 1, 0), (WOOD, 11, 0, 1, 1), (WOOD, 23, 0, 1, 1), (WOOD, 13, 1, 1, 1), ((168, 60, 26, 60, 14), 11, 0, 1, 1), ((58, 96, 26, 30, 16), 23, 0, 1, 1)]
CROWD = {"insects": 60., "frogs": 12., "birds": 24., "rabbits": 14., "deer": 6., "fish": 20.}
view, grown = 0, False
times, costs = [], []
call = ui.scene3d if hasattr(ui, "scene3d") else None


def draw(ui):
    global view, grown
    if ui.key("b") and view < len(VIEWS) - 1:
        view += 1
        times.clear()
    (x, z, away, yaw, pitch), hour, cover, wood, animals = VIEWS[view]
    if wood and not grown:
        grown = True
        flourish(town, count=240)
        lake.opened, lake.dug, lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
        lake.planted, lake.mud, lake.air = dict.fromkeys(range(BANKS), 9.), .1, 1.
        while len(town.agents) < 9:
            town.arrivals.add()
    town.animals.count.update(CROWD if animals else dict.fromkeys(CROWD, 0.))
    clock.paused, clock.tick = True, int(hour * 30)
    town.minutes = clock.minutes
    game.weather.update = lambda wanted, dt: cover
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = game.world.terrain.height(x, z)
    camera.distance = camera.wanted = away
    start = time.perf_counter()
    game.draw(ui)
    costs.append(time.perf_counter() - start)
    game.things.time += ui.dt()
    times.append(start)
    del times[:-90], costs[:-90]
    if len(times) > 2:
        gaps = sorted(b - a for a, b in zip(times, times[1:]))
        ui.shared["probe_pace_fps"], ui.shared["probe_pace_worst"] = (len(times) - 1) / (times[-1] - times[0]), 1000 * gaps[-1]
        ui.shared["probe_pace_card"] = ui.gpu_time()
        ui.shared["probe_pace_ms"] = 1000 * sorted(costs)[len(costs) // 2]
    ui.capture_keys(keys=["b"])
