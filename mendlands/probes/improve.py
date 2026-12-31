"""Probe: the improved buildings, seen from both sides, the window of the knowledge, then an improvement ordered with its key."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
town = game.world.settlement
for item in town.items:
    item.gone |= item.ruin is None and math.dist((item.x, item.z), (90, 115)) < 40
PLACES = (("storage", 84., 112.), ("craft_shop", 76., 112.), ("sorting", 68., 112.), ("shelter", 92., 112.), ("water_tower", 99., 112.))
for kind, x, z in PLACES:
    town.build(kind, x, z, math.pi)
    town.yard.places[-1].done = 999
for name in ("crafts", "building"):
    town.learned.known.add(name)
town.learned.known.add("water_lore")
for place in town.yard.places[1:]:
    town.improve(place)
    town.works_on(place).build(999)
town.yard.places[1].held = {"scrap_wood": 700, "scrap_metal": 500, "gravel": 400, "board": 300, "mixed_waste": 300}
town.yard.places[2].held = {"board": 60, "scrap_metal": 30}
town.yard.places[3].held = {"mixed_waste": 120, "scrap_wood": 30, "scrap_metal": 30}
town.build("storage", 84., 98., math.pi)
town.yard.places[-1].done = 999
town.open_ground()
town.learned.known.discard("water_lore")
game.world.clock.paused = True


def show(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


show(83, 112, 20, 16, 21)


def draw(ui):
    if ui.key("l"):
        show(83, 112, 200, 24, 21)
    if ui.key("b"):
        game.open(town.yard.places[len(PLACES) + 1 + len(PLACES)])
        show(84, 98, 20, 25, 14)
    game.draw(ui)
