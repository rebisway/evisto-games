"""Probe: the valley of seeds when a game begins, then alive: fields at each stage, mill, bakery, seed bank. The key N goes to the next view."""
import math
from random import Random

from mendlands.game import Game, register
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_vale import mill, stand, stream, valley
from mendlands.workshop import new_place

register(ui)
for name in ("shown", "left", "fps", "card"):
    ui.register("probe_vale_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("vale"))
town, terrain = game.world.settlement, game.world.terrain
VIEWS = (valley(150., 20., 16.), (*here.LOOK, 80., 30., 22.), mill(17., 60., 9.), stand(0, 13., 160., 9.), (*here.GAUGES[1], 11., 40., 12.),
         valley(150., 20., 16.), (232., 256., 46., 200., 20.), (222., 250., 15., 215., 10.), mill(15., 20., 9.), (200., 300., 12., 205., 11.), (188., 306., 10., 160., 10.), stream(20, 24.))
ALIVE = 5               # last view before the change
shown, done, times = 1, False, []


def alive():
    lake, rng = town.lake, Random(5)
    for n in range(len(here.OUTLET)):
        lake.dug.add(n)
        lake.did(town, "spread", 4 + n)
    for n in range(4):
        lake.did(town, "clear", n)
    for n in range(24):
        lake.did(town, "spread", 4 + len(here.OUTLET) + n)
    lake.changes += 1
    for tick in range(6 * 720):
        game.world.clock.tick += 1
        lake.step(game.world.clock.minutes, 1 / 720, 0)
    lake.mud = lake.taint = .1
    old = town.machines.halls[0]
    old.mend(old.effort)
    crops = (("einkorn", 5.), ("emmer", 2.6), ("lentils", 4.), ("einkorn", 1.), ("emmer", 4.2), (None, 0.))
    for (x, z), (crop, age) in zip(((222., 246.), (234., 246.), (222., 259.), (234., 259.), (276., 246.), (276., 259.)), crops):
        place = new_place("field", x, z, 0.)
        place.build(1000)
        place.crop, place.age, place.wet = crop, age, 1.
        town.yard.add(place)
    for kind, x, z, held in (("bakery", 200., 300., {"bread": 30, "flour": 20, "scrap_wood": 6}), ("seed_bank", 188., 306., {})):
        place = new_place(kind, x, z, 0.)
        place.build(1000)
        place.held.update(held)
        town.yard.add(place)
    next(place for place in town.yard.places if place.kind == "mill").held.update(grain=80, flour=48)
    for ruin, plan in enumerate(here.RUINS):
        if plan.kind == "dead_tree" and math.dist((plan.x, plan.z), (228., 252.)) < 14:
            for item in town.items:
                if item.ruin == ruin:
                    item.gone, item.ruin = True, None
    town.count_ruins()
    for _ in range(700):
        x, z = rng.uniform(150, 360), rng.uniform(110, 400)
        if terrain.alive(x, z) > .2 and rng.random() < .5 and terrain.cell(x, z) not in town.paths.closed and not town.nature.refusal(kind := rng.choice(("birch", "oak", "pine", "bush", "bush")), x, z):
            town.nature.plant(kind, x, z, rng, rng.uniform(3, 18))
    town.nature.settle()
    town.open_ground()


def draw(ui):
    global shown, done
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
    if shown > ALIVE and not done:
        done = True
        alive()
    ui.capture_keys(keys=["n"])
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.quality.watch(ui.dt(), ui.gpu_time())      # as in the game
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_vale_shown"], ui.shared["probe_vale_left"] = shown, len(game.nature.missing) + len(game.nature.wanted)
    ui.shared["probe_vale_fps"], ui.shared["probe_vale_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
