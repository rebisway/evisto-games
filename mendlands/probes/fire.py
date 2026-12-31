"""Probe: the fire of the camp at dusk, from near, to compare several moments."""
import math

from mendlands.camp import FIRE
from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda *_: None
camera = game.camera
camera.x, camera.z, camera.yaw, camera.pitch = *FIRE, math.radians(20), math.radians(12)
camera.distance = camera.wanted = 4.
camera.y = game.world.terrain.height(*FIRE) + .8
camera.floor = camera.y - .5
camera.update = lambda *args, **more: None
game.world.settlement.minutes = 20 * 60
game.world.clock.tick = 20 * 30
game.world.settlement.step(20 * 60)


def draw(ui):
    game.draw(ui)
