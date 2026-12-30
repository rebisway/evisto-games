"""Probe: a pipe drawn with the mouse from a hollow to the barrels, laid, then its pump worked; another one waters young trees."""
import math

from mendlands import basins
from mendlands.chores import Lay, Pump
from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
town, terrain = game.world.settlement, game.world.terrain
town.build("craft_shop", 72., 104., math.pi)
shop = town.yard.places[-1]
shop.done = 999
shop.held = {"scrap_metal": 26, "scrap_plastic": 8}
shop.made.update(pipe=9, pump=1)
SPOT = min(((x, z) for x in range(20, 100, 2) for z in range(40, 130, 2) if basins.refusal(town, x, z) is None and math.dist((x, z), (50, 79)) > 22),
           key=lambda at: math.dist(at, (50, 79)))
hollow = basins.Basin(terrain, *SPOT)
terrain.basins.append(hollow)
hollow.build(basins.EFFORT)
hollow.pour(6)
town.nature.dig(hollow)
town.watering.barrels.volume = .1
town.open_ground()
MIDDLE = (SPOT[0] + 50) / 2, (SPOT[1] + 79) / 2


def look(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(x, z)
    camera.distance = camera.wanted = distance


def until(test):
    """Let time pass until this happens."""
    world = game.world
    for _ in range(3000):
        if found := test():
            world.clock.paused = True
            return found
        world.clock.tick += 1
        town.step(world.clock.minutes)


def works(kind):
    agent = until(lambda: next((agent for agent in town.agents if isinstance(agent.item, kind) and agent.state == "work"), None))
    if agent:
        look(agent.x, agent.z, math.degrees(agent.heading) + 65, 14, 6)
        game.camera.y += .8


look(*MIDDLE, 0, 89, 40)
game.world.clock.paused = True


def draw(ui):
    if ui.key("j"):
        works(Lay)
    if ui.key("k"):
        works(Pump)
    if ui.key("l"):
        until(lambda: town.watering.barrels.room < .25)
        look(*MIDDLE, 25, 30, 34)
    game.draw(ui)
    ui.capture_keys(keys=["j", "k", "l"])
