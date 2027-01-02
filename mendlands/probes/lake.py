"""Probe: the lake, muddy then clean, its spring, its banks, its outlet in the wall of the pit, its fish. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.lake import BANKS, SOURCE
from mendlands.land import here

register(ui)
ui.register("probe_lake_nature_left", "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
town, clock = game.world.settlement, game.world.clock
clock.paused = True
lake = town.lake
# x, z of the point looked at, metres of the eye, direction and slope in degrees, then days which have gone by and mud of the water
VIEWS = [(168, 58, 85, 20, 32, 0, None), (164, 44, 14, 160, 22, 0, None), (168, 58, 70, 20, 30, 4, .9), (164, 44, 16, 160, 22, 0, .9), (168, 72, 22, 200, 28, 3, .4),
         (168, 58, 70, 20, 30, 6, .1), (160, 60, 9, 60, 40, 0, .1), (192, 124, 24, 215, 14, 0, .1), (164, 80, 12, 190, 26, 0, .1)]
view, shown = 0, None


def draw(ui):
    global view, shown
    if ui.key("b") and view < len(VIEWS) - 1:
        view += 1
    x, z, away, yaw, pitch, days, mud = VIEWS[view]
    if shown != view:
        shown = view
        if days and not lake.opened:
            lake.ordered, lake.opened = True, set(range(SOURCE))
            lake.dug = lake.firm = set(range(len(here.OUTLET)))
            lake.planted = dict.fromkeys(range(BANKS), 0.)
            lake.changes += 1
            print(town.build("filter_bed", 162., 83., math.pi))
            town.yard.places[-1].done = 999
        town.meals.portions = 900.
        for _ in range(720 * days):
            clock.tick += 1
            town.drinking.cask = .3
            town.step(clock.minutes)
        while clock.minutes % 1440 != 11 * 60:
            clock.tick += 1
            town.step(clock.minutes)
        if mud is not None:
            lake.mud = mud
        town.animals.count["fish"] = 14. if mud == .1 else 0.
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = game.world.terrain.height(x, z)
    camera.distance = camera.wanted = away
    game.draw(ui)
    game.things.time += ui.dt()
    nature = game.nature
    ui.shared["probe_lake_nature_left"] = len(nature.missing) + len(nature.wanted) + (nature.making is not None)
    ui.capture_keys(keys=["b"])
