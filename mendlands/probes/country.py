"""Probe: the road, the market and its trader, the soiled terrace, then the animals of an old forest."""
import math

from mendlands.game import Game, register
from mendlands.land import here
from mendlands.nature import flourish
from mendlands.pollution import LEFT, WORST

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
town = game.world.settlement
for item in town.items:
    item.gone |= item.ruin is None and math.dist((item.x, item.z), (90, 105)) < 40
town.road.cleared, town.road.firm = set(range(20)), set(here.ROAD_SOFT)
town.build("market", 84., 104., math.pi)
market = town.yard.places[-1]
market.done = 999
market.held = {"board": 30, "scrap_metal": 20, "soiled_earth": 32}
town.trade.sell("scrap_metal", 2)
town.open_ground()
soil = town.soil
soil.known.update(range(20))
for number in (7, 13, 2, 3):
    if soil.risk[number] > WORST:
        soil.risk[number] *= LEFT
        town.drop("soiled_earth", 16, *here.SOILED_SPOTS[number])
    else:
        soil.fed.add(number)
game.world.clock.paused = True
trader = town.trade.visitor
trader.x, trader.z, trader.heading, trader.state = 84., 98.6, 0., "trade"
animals = None


def show(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


def beside(name, n, distance, pitch=24):
    """Look at an animal, from its side."""
    at = getattr(game.things.animals, name)(n)
    show(at[0], at[2], 40, pitch, distance)


show(72, 134, 200, 34, 52)


def draw(ui):
    global animals
    if ui.key("l"):
        show(83, 102, 200, 14, 11)
    if ui.key("b"):
        show(68, 150, 30, 30, 26)
    if ui.key("n"):
        game.open(market)
        show(84, 104, 200, 25, 20)
    if ui.key("5"):
        game.clear()
        flourish(town)
        for _ in range(25):
            town.animals.step(7 * 60)
        town.animals.news = None
        show(150, 80, 200, 20, 45)
    for key, name, n, distance in (("6", "deer", 0, 7), ("7", "rabbits", 0, 4), ("8", "birds", 1, 3), ("9", "frogs", 0, 3)):
        if ui.key(key):
            beside(name, n, distance)
    game.draw(ui)
