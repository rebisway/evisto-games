"""Probe: the ruins of the quarry, one view after the other with key V."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
game.world.clock.paused = True
# x, z, yaw, pitch, distance
VIEWS = ((396, 200, 60, 24, 75), (194, 312, 115, 14, 62), (196, 290, 60, 10, 24), (398, 222, 30, 14, 22), (418, 210, 340, 35, 24), (202, 209, 240, 30, 20),
         (398, 343, 290, 35, 15), (446, 121, 20, 18, 32), (236, 78, 190, 16, 24), (216, 283, 200, 16, 18), (200, 250, 300, 20, 24), (262, 262, 60, 30, 260))
view = 0


def draw(ui):
    global view
    if ui.key("v"):
        view = (view + 1) % len(VIEWS)
    camera = game.camera
    camera.x, camera.z, yaw, pitch, distance = VIEWS[view]
    camera.y = game.world.terrain.height(camera.x, camera.z) + min(5, distance / 12)
    camera.yaw, camera.pitch, camera.distance, camera.wanted = math.radians(yaw), math.radians(pitch), distance, distance
    game.draw(ui)
    ui.capture_keys(keys=["v"])
