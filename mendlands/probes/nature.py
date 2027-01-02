"""Probe: an old forest around the pond, as a game becomes. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.nature import flourish
from mendlands.quality import LEVELS

register(ui)
ui.register("probe_nature_left", "out", kind="number")
game = Game()
flourish(game.world.settlement)
game.quality.watch = lambda *_: None
game.world.clock.paused = True
# x, z, metres above the ground, direction and slope of the look in degrees, None for the usual camera
VIEWS = [(128, 82, 9, 122, -12), (142, 70, 1.65, 118, -4), (150, 63, 1.65, 105, -14), (132, 74, 1.2, 100, -6), (196, 36, 1.65, 300, 2), (88, 92, 1.65, 112, 2),
         (190, 72, 1.65, -55, 0), (120, 95, 38, 125, -30)]
view = 0


def draw(ui):
    global view
    game.begun = True           # no saved game instead
    if ui.key("b"):
        view += 1
    x, z, high, yaw, rise = VIEWS[min(view, len(VIEWS) - 1)]
    visit, terrain = game.visit, game.world.terrain
    if visit.walker is None:
        visit.next_view(game.world.settlement, game.camera, None)
    visit.camera.near = .1

    def update(*_):
        visit.camera.place = x, terrain.height(x, z) + high, z
        visit.camera.yaw, visit.camera.rise = math.radians(yaw), math.radians(rise)
    visit.update = update
    visit.walker.x, visit.walker.z = 20, 20
    game.draw(ui)
    nature = game.nature
    ui.shared["probe_nature_left"] = len(nature.missing) + len(nature.wanted) + (nature.making is not None)
    ui.capture_keys(keys=["b"])
