"""Probe: the hill across the quarry, from the camp, from above and from the bottom of the quarry."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda *_: None
game.quality.choose("high")
game.world.clock.paused = True
VIEWS = [(80, 110, 36, 38, 9, 75), (330, 340, 20, 25, 16, 190), (380, 330, 16, 40, 10, 55), (256, 256, 20, 0, 40, 520)]
view = 0


def draw(ui):
    global view
    game.begun = True           # no saved game instead
    if ui.key("n"):
        view = (view + 1) % len(VIEWS)
    camera = game.camera
    camera.x, camera.z, camera.y, yaw, pitch, camera.distance = VIEWS[view]
    camera.yaw, camera.pitch, camera.wanted = math.radians(yaw), math.radians(pitch), camera.distance
    game.draw(ui)
    ui.capture_keys(keys=["n"])
