"""Probe: kitchen gardens at three ages of their crops, near and from the side, then the store and a meal around the fire."""
import math

from mendlands.game import Game, register
from mendlands.garden import DAYS

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
town = game.world.settlement
for item in town.items:
    item.gone |= item.ruin is None and math.dist((item.x, item.z), (90, 105)) < 40
for x, z, ages in ((84., 98., (DAYS, DAYS)), (72., 108., (1.9, 1.1)), (84., 107., (.3, -1.))):
    town.build("garden", x, z, math.pi)
    garden = town.yard.places[-1]
    garden.done = 999
    for bed, age in zip(garden.beds, ages):
        bed.age, bed.wet = age, 1. if age >= 0 else -1.
town.yard.places[1].held = {"vegetables": 10}
town.meals.portions = 7.
game.world.clock.paused = True


def show(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


show(81, 102, 25, 30, 20)


def draw(ui):
    if ui.key("l"):
        show(84, 98, 200, 16, 7)
    if ui.key("b"):
        game.chosen = "place", 2
        game.open(town.yard.depot)
        show(90, 100, 205, 30, 18)
    game.draw(ui)
