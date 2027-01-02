"""Probe: a double click brings the camera close. Key B takes off from high above."""
import math

from mendlands.game import Game, register

register(ui)
ui.register("probe_flight_high", "out", kind="number")
game = Game()
game.quality.watch = lambda *_: None
game.world.clock.paused = True


def draw(ui):
    if ui.key("b"):
        camera = game.camera
        camera.distance = camera.wanted = 160.
        camera.x, camera.z, camera.pitch = 66., 98., math.radians(32)
        camera.update(game.world.terrain, 1)
        game.visit.take_off(camera)
    game.draw(ui)
    x, y, z = game.seen_by.eye
    ui.shared["probe_flight_high"] = y - game.world.terrain.ground(x, z)
    ui.capture_keys(keys=["b", "p"])
