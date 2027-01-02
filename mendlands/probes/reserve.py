"""Probe: the rock to protect, the circle in the hand then its flags. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.missions_window import WALLS, show

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
STOPS = ["hand", "chosen", "missions"]
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    if shown != step:
        shown = step
        if STOPS[step] == "hand":
            show(game, "rocks")
        elif STOPS[step] == "chosen":
            print(town.reserve.choose(WALLS), town.reserve.area)
            game.clear()
        else:
            game.open_page("missions")
            game.windows["missions"].chosen = next(mission for mission in type(game.world.missions).step.__globals__["PLAYABLE"] if mission.name == "life")
    clock.paused, clock.pending_ticks = False, 0.
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = *WALLS, math.radians(60), math.radians(38)
    camera.y = terrain.height(*WALLS)
    camera.distance = camera.wanted = 62
    game.draw(ui)
    ui.capture_keys(keys=["b"])
