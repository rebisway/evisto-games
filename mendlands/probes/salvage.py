"""Probe: the dump truck taken apart. Key B chooses it, key N lets days pass until the next picture."""
import math

from mendlands.game import Game, register
from mendlands.land import here

register(ui)
game = Game()
game.quality.watch = lambda *_: None
game.world.clock.paused = True
TRUCK = next(n for n, ruin in enumerate(here.RUINS) if ruin.kind == "truck")
STOPS = [100, 30, 0]        # kg left on the truck at each picture


def draw(ui):
    town, clock, camera = game.world.settlement, game.world.clock, game.camera
    if ui.key("b"):
        game.chosen, game.selected = ("ruin", TRUCK), None
    if ui.key("n") and STOPS:
        wanted = STOPS.pop(0)
        for _ in range(5000):
            if town.holding[TRUCK] <= wanted:
                break
            clock.tick += 1
            town.step(clock.minutes)
    camera.x, camera.z, camera.yaw, camera.pitch = 418, 210, math.radians(340), math.radians(25)
    camera.y = game.world.terrain.height(camera.x, camera.z) + 1
    camera.distance = camera.wanted = 22
    game.draw(ui)
    ui.capture_keys(keys=["b", "n", "x"])
