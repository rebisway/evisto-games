"""Probe: the brook of a land is let out while the clock runs, then seen from near. The key N goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.lake import FAR
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera

register(ui)
for name in ("shown", "ran", "fps", "card"):
    ui.register("probe_river_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("landfill"))
town, terrain, lake = game.world.settlement, game.world.terrain, game.world.settlement.lake
for n in range(len(here.OUTLET)):
    lake.dug.add(n)
    lake.did(town, "spread", 4 + n)
for n in range(24):
    lake.did(town, "spread", 4 + len(here.OUTLET) + n)
lake.opened = {0, 1, 2, 3}
lake.changes += 1
for tick in range(6 * 720):
    game.world.clock.tick += 1
    lake.step(game.world.clock.minutes, 1 / 720, 0)
lake.mud = lake.taint = .1
lake.ran = 0.


def along(number, away, pitch, aside=0.):
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading) + aside, pitch


VIEWS = along(6, 34., 24.), along(8, 9., 22., 50.), along(8, 9., 22., 50.), along(3, 20., 30., 90.)
shown, times = 1, []


def draw(ui):
    global shown
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
        if shown == 2:
            lake.ran = FAR
    ui.capture_keys(keys=["n"])
    clock = game.world.clock
    for _ in range(clock.advance(ui.dt())):
        lake.step(clock.minutes, 1 / 720, 0)
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_river_shown"], ui.shared["probe_river_ran"] = shown, lake.ran
    ui.shared["probe_river_fps"], ui.shared["probe_river_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
