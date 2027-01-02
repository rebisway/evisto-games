"""Probe: a filter ordered with the mouse, the charcoal made on the fire, the water filtered, boiled and drunk."""
import math

from mendlands.chores import Boil, Craft, Drink
from mendlands.game import Game, register
from mendlands.land import here

register(ui)
game = Game()
game.quality.watch = lambda *_: None
town, terrain, clock = game.world.settlement, game.world.terrain, game.world.clock
town.build("craft_shop", 72., 104., math.pi)
shop = town.yard.places[-1]
shop.done = 999
shop.held = {"scrap_metal": 10, "scrap_wood": 20, "gravel": 12}
town.open_ground()
town.drinking.cask = .06
clock.paused = True


def look(x, z, yaw, pitch, distance, up=.7):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(x, z) + up
    camera.distance = camera.wanted = distance


def until(test):
    """Let time pass until this happens."""
    for _ in range(4000):
        if found := test():
            clock.paused = True
            return found
        clock.tick += 1
        town.step(clock.minutes)


def works(kind, test=lambda item: True):
    return until(lambda: next((agent for agent in town.agents if isinstance(agent.item, kind) and agent.state == "work" and test(agent.item)), None))


look(62, 92, 20, 40, 45)


def draw(ui):
    if ui.key("j"):
        works(Craft, lambda craft: craft.by_fire)
        look(*here.FIRE, 150, 18, 6)
    if ui.key("k"):
        until(lambda: town.drinking.clear > .015)
        look(*here.FILTER, 30, 14, 5)
    if ui.key("l"):
        works(Boil)
        look(*here.FIRE, 150, 18, 6)
    if ui.key("m"):
        works(Drink)
        look(*here.CASK, 150, 12, 4.5)
    if ui.key("n"):
        end = clock.minutes + 3 * 1440
        until(lambda: clock.minutes >= end)
    game.draw(ui)
    ui.capture_keys(keys=["j", "k", "l", "m", "n"])
