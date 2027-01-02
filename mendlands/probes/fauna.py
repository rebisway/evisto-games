"""Probe: the animals of each land in a row, as the game draws them. The key N goes to the next land."""
import math

from mendlands.game import Game, register
from mendlands.land import LANDS, here
from mendlands.model import World
from mendlands.photos import PhotoCamera

register(ui)
ui.register("probe_fauna_shown", "out", kind="number")
game = Game()
game.quality.choose("high")
shown, close = 1, False
SPOTS = {"quarry": (262., 262.), "forest": (196., 262.), "works": (170., 262.), "landfill": (150., 262.), "vale": (226., 262.), "scars": (172., 300.)}


def begin():
    game.enter(World(LANDS[shown - 1]))
    game.world.clock.paused = True


begin()


def draw(ui):
    global shown, close
    if ui.key("n"):
        shown = min(len(LANDS), shown + 1)
        begin()
    if ui.key("z"):
        close = not close
    ui.capture_keys(keys=["n", "z"])
    town, terrain = game.world.settlement, game.world.terrain
    x, z = SPOTS[here.name]
    camera = PhotoCamera(terrain, x + (.1 if close else 0.), z + (.15 if close else 0.), 1.9 if close else 4.0, 0., 5.)
    camera.horizon.update(terrain, camera.eye)
    view = game.things.animals
    view.town, view.terrain, view.time, view.groups, view.posed, view.ui, view.eye = town, terrain, 3., {}, [], ui, camera.eye
    row = (("deer", -1.45, -.5, 10.5, 1.15), ("deer", .55, -1.3, 1.5, .7), ("foxes", -.30, .35, .5, 1.0), ("rabbits", .55, .55, 3., .95), ("birds", 1.05, .75, .9, .8))
    if close:           # portraits, turned towards the eye
        row = ("deer", -.95, -.45, 4.5, 2.3), ("foxes", -.05, .10, .5, 2.5), ("rabbits", .42, .50, 3., 2.6), ("birds", .74, .72, .9, 2.0)
    for n, (name, aside, ahead, rest, heading) in enumerate(row):
        view.what = name
        view.at = x + aside, terrain.height(x + aside, z + ahead), z + ahead
        view.state = x + aside, z + ahead, heading, 0., 1., rest
        getattr(view, "draw_" + name)(3 if n != 1 or close else 0)
    view.what, view.at, view.state = "birds", (x + (.42 if close else 1.15), terrain.height(x, z) + (.62 if close else 1.15), z + .5), (0, 0, .9, 0., 1., None)
    view.time = 2.55
    view.draw_birds(3)
    view.meshes.work(ui)
    found = view.posed
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, found, 0, None, None, game.quality.resolution.value)
    ui.shared["probe_fauna_shown"] = shown
