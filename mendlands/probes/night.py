"""Probe: the camp and the lake through a day, a shower and sand. Key B goes to the next picture."""
import math

from mendlands.game import Game, register
from mendlands.nature import flourish

register(ui)
ui.register("probe_night_nature_left", "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
town, clock = game.world.settlement, game.world.clock
flourish(town)
clock.paused = True
# hour, weather, then the view: x, z, metres, direction and slope
CAMP, LAKE, FAR = (58, 96, 26, 30, 16), (164, 60, 50, 60, 14), (100, 120, 190, 35, 14)
SHOTS = [(12, 0, *CAMP), (18.6, 0, *CAMP), (20.4, 0, *CAMP), (23, 0, *CAMP), (18.9, 0, *LAKE), (23, 0, *LAKE), (5.9, 0, *FAR), (13, 1, *LAKE), (13, 2, *CAMP)]
shot = 0


def draw(ui):
    global shot
    if ui.key("b") and shot < len(SHOTS) - 1:
        shot += 1
    hour, cover, x, z, away, yaw, pitch = SHOTS[shot]
    clock.tick = int(hour * 30)
    town.minutes = clock.minutes
    game.weather.update = lambda wanted, dt: cover
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = game.world.terrain.height(x, z)
    camera.distance = camera.wanted = away
    game.draw(ui)
    game.things.time += ui.dt()
    ui.capture_keys(keys=["b"])
