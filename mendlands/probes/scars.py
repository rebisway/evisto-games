"""Probe: the scarred land when a game begins, then alive: zones in each state, houses used again, path of memory. The key N goes to the next view."""
from random import Random

from mendlands.game import Game, register
from mendlands.journal import lake_view
from mendlands.land import here
from mendlands.model import World
from mendlands.photos import PhotoCamera
from mendlands.story_scars import ditch, plain, stone, village, zone
from mendlands.workshop import new_place

register(ui)
for name in ("shown", "left", "fps", "card"):
    ui.register("probe_scars_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
game.enter(World("scars"))
town, terrain = game.world.settlement, game.world.terrain
VIEWS = (plain(180., 30., 18.), village(44., 200., 13.), zone(1, 40., 30., 14.), stone(18., 20., 8.), (*here.CRATERS[1][:2], 24., 40., 18.),
         plain(180., 30., 18.), village(44., 200., 13.), zone(3, 50., 60., 14.), stone(40., 20., 14.), (224., 292., 14., 200., 13.), lake_view(), ditch(8, 24.))
ALIVE = 5               # last view before the change
shown, done, times = 1, False, []


def alive():
    lake, zones, trail, rng = town.lake, town.zones, town.trail, Random(5)
    zones.states[:] = ["open", "asked", "open", "known", "kept"]
    zones.fenced.add(4)
    zones.changes += 1
    for n in range(len(trail.spots)):
        trail.did(town, "spread", n)
    trail.changes += 1
    for hall in town.machines.halls:
        hall.mend(hall.effort)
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
    place = new_place("washer", 224., 292., 0.)
    place.build(1000)
    place.held.update(soiled_earth=300, gravel=200, inert_residue=60)
    town.yard.add(place)
    for _ in range(1400):
        x, z = rng.uniform(180, 420), rng.uniform(130, 420)
        if terrain.alive(x, z) > .2 and rng.random() < .5 and terrain.cell(x, z) not in town.paths.closed and not town.nature.refusal(kind := rng.choice(("birch", "oak", "pine", "spruce", "bush", "bush")), x, z):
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
    ui.shared["probe_scars_shown"], ui.shared["probe_scars_left"] = shown, len(game.nature.missing) + len(game.nature.wanted)
    ui.shared["probe_scars_fps"], ui.shared["probe_scars_card"] = len(last) / max(1e-6, sum(last)), ui.gpu_time()
