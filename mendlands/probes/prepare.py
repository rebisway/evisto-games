"""Probe: how long the card takes to prepare the scene of a land, which shows as its longest frame, then what two views cost it at a fixed quality."""
import time

from mendlands.game import Game, register
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_vale import stand

register(ui)
for name in ("longest", "card", "fps", "shown"):
    ui.register("probe_prepare_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("vale"))
game.world.clock.paused = True
VIEWS = (200., 260., 60., 0., 20.), stand(0, 12., 150., 6.)
last, longest, shown, times = None, 0., 1, []


def draw(ui):
    global last, longest, shown
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
    ui.capture_keys(keys=["n"])
    town, terrain, now = game.world.settlement, game.world.terrain, time.perf_counter()
    if last:
        longest = max(longest, now - last)
        times.append(now - last)
    last = now
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, 1.)
    some = times[-120:]
    for name, value in (("longest", longest), ("card", ui.gpu_time()), ("fps", len(some) / max(1e-6, sum(some))), ("shown", shown)):
        ui.shared["probe_prepare_" + name] = value
