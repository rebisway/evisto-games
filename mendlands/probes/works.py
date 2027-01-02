"""Probe: the rust works when a game begins, then once they have been looked after. The key N goes to the next view."""
import math
from random import Random

from mendlands.belts import Belt
from mendlands.game import Game, register
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_works import FOUNDRY, YARD, annex, canal
from mendlands.workshop import new_place

register(ui)
for name in ("shown", "left", "fps", "card"):
    ui.register("probe_works_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("works"))
game.world.clock.paused = True
town, terrain = game.world.settlement, game.world.terrain
VIEWS = ((*YARD, 190., 40., 22.), (*here.LOOK, 70., 30., 26.), (*FOUNDRY, 56., 300., 6.), (286., 256., 34., 82., 9.), (*here.SOILED, 44., 20., 24.), canal(20, 30.),
         (*YARD, 190., 40., 22.), annex("sorting_hall", 30., 20.), annex("lodging_hall", 18., 14.), canal(8, 26.))
LATER = 6           # last view of the land as it is at first
shown, done, times = 1, False, []


def look_after():
    """What weeks of work give, all at once: the halls, the conveyors, the canal, the soil and the plants."""
    lake, rng = town.lake, Random(3)
    for n in range(len(here.OUTLET)):
        lake.dug.add(n)
        lake.did(town, "spread", 4 + n)
    for n in range(4):
        lake.did(town, "clear", n)
    for n in range(24):
        lake.did(town, "spread", 4 + len(here.OUTLET) + n)
    for engine in (town.machines.panels, *town.machines.halls):
        engine.mend(engine.effort)
    centre = next(place for place in town.yard.places if place.kind == "recycler")
    centre.held.update(mixed_waste=320, scrap_metal=90, scrap_wood=70, scrap_glass=40)
    for x, z, kind in ((270., 252., "storage"), (318., 244., "storage"), (252., 262., "battery"), (262., 268., "solar"), (320., 378., "wheel")):
        place = new_place(kind, x, z, 0.)
        place.build(10000)
        town.yard.add(place)
        if kind == "storage":
            place.held.update(scrap_metal=300, scrap_wood=200, board=120)
            belt = Belt(centre, place, "scrap_metal" if x > 300 else "all")
            belt.done = belt.pieces
            belt.moving = "scrap_metal" if x > 300 else "scrap_wood"
            town.belts.lines.append(belt)
    for n in range(len(town.soil.risk)):
        town.soil.known.add(n)
        town.soil.risk[n] = .06
    for _ in range(700):
        x, z = rng.uniform(210, 430), rng.uniform(300, 420)
        if rng.random() < .5 and terrain.cell(x, z) not in town.paths.closed and not town.nature.refusal(kind := rng.choice(("birch", "oak", "pine", "spruce", "bush")), x, z):
            town.nature.plant(kind, x, z, rng, rng.uniform(3, 18))
    lake.ran = 600.
    lake.changes += 1
    lake.mud = lake.taint = .1
    for tick in range(6 * 720):
        game.world.clock.tick += 1
        lake.step(game.world.clock.minutes, 1 / 720, 0)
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
    game.world.clock.paused = not done
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.quality.watch(ui.dt(), ui.gpu_time())      # as in the game
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_works_shown"], ui.shared["probe_works_left"] = shown, len(game.nature.missing) + len(game.nature.wanted)
    ui.shared["probe_works_fps"], ui.shared["probe_works_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
