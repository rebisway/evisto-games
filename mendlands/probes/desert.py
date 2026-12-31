"""Probe: the desert of the first day, from far to near, with its dead trees. Key B goes to the next view."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda dt: None
VIEWS = [(66, 98, 300, 35, 38), (150, 70, 120, 40, 22), (168, 40, 50, 60, 14), (124, 52, 14, 120, 10), (40, 120, 60, 50, 16), (200, 260, 160, 20, 24)]
view = 0


def draw(ui):
    global view
    if ui.key("b") and view < len(VIEWS) - 1:
        view += 1
    x, z, away, yaw, pitch = VIEWS[view]
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = game.world.terrain.height(x, z)
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
