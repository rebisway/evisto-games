"""Probe: the models from very near, one view after the other with key V."""
import math

from mendlands.game import Game, register
from mendlands.land import here

register(ui)
game = Game()
game.quality.watch = lambda *_: None
# x, z, yaw, pitch, distance, height of the point looked at
VIEWS = [(here.FIRE[0], here.FIRE[1], 20, 10, 4.6, .8), (here.SEATS[0][0], here.SEATS[0][1], math.degrees(here.SEATS[0][2]) + 205, 6, 1.7, .95), (*here.HUT[:2], 245, 12, 8.5, 1.4),
         (*here.TENTS[1][:2], 345, 14, 5.5, .6), (*here.DEPOT, 185, 14, 8.5, 1.1), (90, 118, 200, 20, 6, .3)]
view = 0


def draw(ui):
    global view
    if ui.key("v"):
        view = (view + 1) % len(VIEWS)
        if view == 3:       # at night, to see them asleep
            game.world.clock.tick = 23 * 30
            for agent in game.world.settlement.agents:
                game.world.settlement.minutes = 23 * 60
                agent.x, agent.z = here.TENTS[agent.id][0], here.TENTS[agent.id][1]
    x, z, yaw, pitch, distance, high = VIEWS[view]
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance
    camera.y = game.world.terrain.height(x, z) + high
    camera.floor = camera.y - high + .3
    update, camera.update = camera.update, lambda *args, **more: None
    game.draw(ui)
    camera.update = update
    ui.capture_keys(keys=["v"])
