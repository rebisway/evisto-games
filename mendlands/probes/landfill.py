"""Probe: the mountain of waste when a game begins, half taken away, then gone. The key N goes to the next view."""
import math
from random import Random

from mendlands.game import Game, register
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_landfill import brook, mountain, source
from mendlands.workshop import new_place

register(ui)
for name in ("shown", "left", "fps", "card"):
    ui.register("probe_landfill_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("landfill"))
game.world.clock.paused = True
town, terrain = game.world.settlement, game.world.terrain
VIEWS = (mountain(170., 60., 20.), (*here.LOOK, 80., 50., 22.), (240., 236., 20., 70., 7.), source(0, 24., 10., 20.), mountain(95., 75., 10.),
         mountain(170., 60., 20.), (214., 236., 34., 20., 18.), (196., 228., 20., 190., 16.), mountain(170., 60., 20.), brook(6, 26.))
HALF, GONE = 5, 8           # last views before each of the two changes
shown, step, times = 1, 0, []


def put(kind, x, z, turn=0., **held):
    place = new_place(kind, x, z, turn)
    place.build(10000)
    place.held.update(held)
    town.yard.add(place)


def half():
    """The sorting works, the lorry rolls, one ditch is finished."""
    ditches, machines = town.ditches, town.machines
    for engine in (machines.hauler, *machines.halls):
        engine.mend(engine.effort)
    machines.hauler.x, machines.hauler.z, machines.hauler.heading = 226., 240., 1.2
    for n in range(4):
        town.mountain.known.add(n)
    town.mountain.take(6000)
    for n in range(len(ditches.ways[0])):
        ditches.did(town, "dig_out", n)
        ditches.did(town, "spread", n)
    ditches.changes += 1
    put("vault", 196., 228., 0., soiled_earth=600, inert_residue=180)
    put("composter", 186., 234., 0., organic_waste=90, compost=50)
    put("storage", 206., 232., 0., scrap_metal=300, scrap_wood=200, scrap_glass=80)
    town.open_ground()


def gone():
    """What is left when all of it has gone: covered ground, water, plants and the lookout."""
    lake, ditches, hill, rng = town.lake, town.ditches, town.mountain, Random(3)
    hill.take(20000)
    for tile in range(len(hill.tiles)):
        hill.covered[tile] = 0.
    for n in range(len(ditches.spots)):
        ditches.dug.add(n)
        ditches.firm.add(n)
    for n in range(len(here.OUTLET)):
        lake.dug.add(n)
        lake.did(town, "spread", 4 + n)
    for n in range(4):
        lake.did(town, "clear", n)
    for n in range(24):
        lake.did(town, "spread", 4 + len(here.OUTLET) + n)
    lake.ran = 600.
    lake.changes += 1
    ditches.changes += 1
    lake.mud = lake.taint = .1
    for tick in range(6 * 720):
        game.world.clock.tick += 1
        lake.step(game.world.clock.minutes, 1 / 720, 0)
        hill.step(town, 1 / 720)
    put("lookout", 262., 236., 2.4)
    for _ in range(900):
        x, z = rng.uniform(215, 380), rng.uniform(170, 420)
        if rng.random() < .35 and terrain.alive(x, z) > .2 and terrain.cell(x, z) not in town.paths.closed and not town.nature.refusal(kind := rng.choice(("birch", "oak", "pine", "spruce", "bush", "bush")), x, z):
            town.nature.plant(kind, x, z, rng, rng.uniform(3, 18))
    town.nature.settle()
    town.open_ground()


def draw(ui):
    global shown, step
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
    if shown > HALF and step == 0:
        step = 1
        half()
    if shown > GONE and step == 1:
        step = 2
        gone()
    ui.capture_keys(keys=["n"])
    camera = PhotoCamera(terrain, *VIEWS[shown - 1])
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.quality.watch(ui.dt(), ui.gpu_time())      # as in the game
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_landfill_shown"], ui.shared["probe_landfill_left"] = shown, len(game.nature.missing) + len(game.nature.wanted)
    ui.shared["probe_landfill_fps"], ui.shared["probe_landfill_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
