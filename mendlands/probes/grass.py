"""Probe: the meadow before and after it is mown, grass which grows again, then a fox. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.grass import TILE
from mendlands.nature import flourish

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
flourish(town)
town.animals.count.update(rabbits=12., deer=5., foxes=2., birds=10.)
full = {plot for plot, corners in town.grass.meadow() if len(corners) >= 16}
middle = max(full, key=lambda plot: (sum((plot[0] + i, plot[1] + j) in full for i in range(-2, 3) for j in range(-2, 3)), -math.dist(plot, (15, 10))))
STOPS = ["high", "mown", "half", "fox", "fox_near", "fox_rest"]
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        for plot in (middle, (middle[0] + 1, middle[1]), (middle[0], middle[1] + 1)):
            if stop == "mown":
                town.grass.shorten(plot)
            elif stop == "half":
                town.grass.change(plot, 1.4)
        game.chosen = ("animal", "foxes") if stop.startswith("fox") else None
    clock.paused, clock.pending_ticks = False, 0.
    camera, view = game.camera, game.things.animals
    x, z, away, yaw, pitch = (middle[0] + 1) * TILE, (middle[1] + 1) * TILE, 11, 20, 13
    if stop.startswith("fox"):
        at = view.whereabouts("foxes", 0)
        if at:
            if stop == "fox_rest" and view.state[5] is None or stop != "fox_rest" and view.state[5] is not None:
                game.things.time += .4
                view.time = game.things.time
                at = view.whereabouts("foxes", 0)
            x, z, away, yaw, pitch = at[0], at[2], 7 if stop == "fox" else 3.2, math.degrees(view.state[2]) + 100, 12
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(x, z) + .3
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
