"""Probe: a shelter, its window, newcomers on their way, then around the fire, and the camp at night."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
town, clock = game.world.settlement, game.world.clock


def show(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


def until(minutes):
    while clock.minutes < minutes:
        clock.tick += 1
        town.step(clock.minutes)


for x, z, turn in ((84., 98., math.pi), (72., 104., math.pi)):
    town.build("shelter", x, z, turn)
    town.yard.places[-1].done = 999 if x > 80 else 100
town.open_ground()
show(83, 98, 35, 14, 10)
clock.paused = True


def draw(ui):
    if ui.key("k"):             # they come
        town.drinking.media = town.watering.barrels.volume = .6
        town.brush((92, 122), (92, 122), 18)
        until(2 * 1440 + 9 * 60 - 2)
        town.drinking.media = town.watering.barrels.volume = town.drinking.cask = .3
        town.brush((66, 110), (110, 160), 18)
        until(2 * 1440 + 9 * 60 + 4)
        game.clear()
        who = town.agents[-1]
        show(who.x + 2, who.z - .5, 250, 14, 7)
    if ui.key("l"):             # the break of midday, all of them there
        while len(town.agents) < 9:
            town.arrivals.enter(len(town.agents) - 3)
        until(2 * 1440 + 12 * 60 + 44)
        show(55, 97, 200, 26, 9)
    game.draw(ui)
