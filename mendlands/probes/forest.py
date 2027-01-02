"""Probe: the burnt forest when a game begins, then once it has been looked after. The key N goes to the next view."""
import math
from random import Random

from mendlands.game import Game, register
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_forest import SNAGS, refuge, slope, stream
from mendlands.workshop import new_place

register(ui)
ui.register("probe_forest_shown", "out", kind="number")
ui.register("probe_forest_left", "out", kind="number")
ui.register("probe_forest_fps", "out", kind="number")
ui.register("probe_forest_card", "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("forest"))
game.world.clock.paused = True
town, terrain = game.world.settlement, game.world.terrain
VIEWS = ((232., 250., 260., 200., 24.), (*here.LOOK, 70., 30., 26.), (*SNAGS, 30., 40., 8.), slope(0), stream(20), refuge(0), (here.RUINS[0].x, here.RUINS[0].z, 15., 130., 16.),
         (232., 250., 260., 200., 24.), stream(14), (222., 268., 16., 205., 24.))
LATER = 7           # first view of the land once it has been looked after
shown, done, times = 1, False, []


def look_after():
    """What weeks of work give, all at once: the works, then plants along the water."""
    lake, slopes, rng = town.lake, town.slopes, Random(3)
    for n in range(len(here.OUTLET)):
        lake.dug.add(n)
        lake.did(town, "spread", 4 + n)
    for n in range(4):
        lake.did(town, "clear", n)
    for n in range(24):
        lake.did(town, "spread", 4 + len(here.OUTLET) + n)
    for n in range(len(slopes.spots)):
        slopes.did(town, "survey", n)
        if n < slopes.steep:
            slopes.did(town, "spread", n)
    nursery = new_place("nursery", 222., 268., 0.5)
    nursery.build(1000)
    nursery.trays = [["oak", .2], ["birch", 1.4], ["pine", 1.3], None, ["oak", 1.2], ["spruce", .1]]
    town.yard.add(nursery)
    for _ in range(500):
        x, z = rng.uniform(150, 350), rng.uniform(110, 370)
        near = min(math.dist((x, z), point[:2]) for point in here.OUTLET)
        if near < 45 and rng.random() < .8 - near / 70 and not town.nature.refusal(kind := rng.choice(("birch", "oak", "pine", "spruce", "bush")), x, z) and terrain.cell(x, z) not in town.paths.closed:
            town.nature.plant(kind, x, z, rng, rng.uniform(3, 18))
    lake.ran = 600.
    lake.changes += 1
    slopes.changes += 1
    lake.mud = lake.taint = .1
    for tick in range(6 * 720):
        game.world.clock.tick += 1
        lake.step(game.world.clock.minutes, 1 / 720, 0)
        slopes.step(1 / 720)
    town.nature.settle()
    town.open_ground()


def draw(ui):
    global shown, done
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
    if shown > LATER and not done:
        done = True
        look_after()
    ui.capture_keys(keys=["n"])
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.quality.watch(ui.dt(), ui.gpu_time())      # as in the game
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    ui.shared["probe_forest_shown"] = shown
    ui.shared["probe_forest_left"] = len(game.nature.missing) + len(game.nature.wanted)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_forest_fps"], ui.shared["probe_forest_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
