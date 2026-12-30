"""Probe: rain sheets placed with the mouse beside the barrels, others around a hollow, then a water tower filled with the pump which waters young trees."""
import math
from random import Random

from mendlands import basins
from mendlands.chores import Pump
from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
town, terrain = game.world.settlement, game.world.terrain
barrels = town.watering.barrels
town.build("craft_shop", 72., 104., math.pi)
shop = town.yard.places[-1]
shop.done = 999
shop.made.update(pipe=20, pump=1)
town.open_ground()


def around(x, z, low, high):
    return [(x + away / 2 * math.sin(n / 4), z + away / 2 * math.cos(n / 4)) for away in range(int(2 * low), int(2 * high)) for n in range(25)]


def raised(kind, places):
    for x, z in places:
        if town.build(kind, x, z, math.pi / 4) is None:
            place = town.yard.places[-1]
            place.build(place.plan.effort)
            town.open_ground()
            return place


SPOT = next(place for place in sorted(((x, z) for x in range(20, 110, 2) for z in range(50, 150, 2)), key=lambda at: math.dist(at, (50, 79)))
            if math.dist(place, (50, 79)) > 25 and basins.refusal(town, *place) is None)
SHEET = next(place for place in around(barrels.x, barrels.z, 3.5, 6) if town.refuses(town.placed("rain_sheet", *place, 0.)) is None)


def look(x, z, yaw, pitch, distance, up=0.):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(x, z) + up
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


def hollow():
    basin = basins.Basin(terrain, *SPOT)
    terrain.basins.append(basin)
    basin.build(basins.EFFORT)
    basin.pour(5)
    town.nature.dig(basin)
    town.open_ground()
    for _ in range(4):
        raised("rain_sheet", around(*SPOT, 8, 11.5))
    look(*SPOT, 30, 28, 24)


def tower():
    """The pump lifts the water of the barrels, the open pipe waters the trees."""
    place = raised("water_tower", [(x, z) for x in range(36, 60, 2) for z in range(66, 76)])
    town.lay([(barrels.x, barrels.z), (place.x, place.z)], place.tank)
    place.tank.volume = .5
    for x, z in around(place.x, place.z, 11, 16):
        if town.lay([(place.x, place.z), (x, z)]) is None:
            for a, b in ((2, 0), (-2, 1), (0, -2.5), (1, 3)):
                town.nature.plant("birch", x + a, z + b, Random(a), wet=0.)
            break
    for line in town.pipes.lines:
        line.done = line.pieces
    town.pipes.changes += 1
    return place


look(*SHEET, 0, 70, 22)
game.world.clock.paused = True


def draw(ui):
    global built
    if ui.key("j"):
        until(lambda: town.yard.sheets)
        look(*SHEET, 35, 20, 11, 1)
    if ui.key("k"):
        hollow()
    if ui.key("l"):
        built = tower()
        look(built.x, built.z, 200, 14, 10, 2.2)
    if ui.key("m"):
        barrels.volume = .6
        until(lambda: any(isinstance(agent.item, Pump) and agent.state == "work" for agent in town.agents))
        look(built.x, built.z, 60, 24, 26, 1)
    game.draw(ui)
    ui.capture_keys(keys=["j", "k", "l", "m"])
