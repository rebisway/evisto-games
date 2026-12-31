"""Probe: a workshop which stands already, its orders given with the mouse, then the collection with a wheelbarrow."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda *_: None
town = game.world.settlement
for kind, x, z in (("storage", 84., 98.), ("craft_shop", 72., 104.)):
    town.build(kind, x, z, math.pi)
    town.yard.places[-1].done = 999
town.yard.places[1].held = {"scrap_wood": 90, "scrap_metal": 30, "scrap_rubber": 6}
town.open_ground()


def look(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


def someone(test):
    """Let time pass until somebody does this, and look at them."""
    world = game.world
    for _ in range(4000):
        for agent in town.agents:
            if test(agent):
                world.clock.paused = True
                return look(agent.x, agent.z, math.degrees(agent.heading) + 130, 14, 6)
        world.clock.tick += 1
        town.step(world.clock.minutes)


look(72, 104, 25, 20, 11)


def draw(ui):
    if ui.key("j"):
        someone(lambda agent: agent.state == "work" and type(agent.item).__name__ == "Craft")
        look(72, 103, 330, 12, 7)
    if ui.key("k"):
        game.clear()
        town.brush((92, 122), (92, 122), 18)
        someone(lambda agent: agent.barrow and agent.carried > 25 and agent.state == "deliver" and agent.along > 8)
    if ui.key("l"):
        someone(lambda agent: agent.barrow and agent.state == "work" and agent.done > 3)
    if ui.key("m"):
        for _ in range(600):
            game.world.clock.tick += 1
            town.step(game.world.clock.minutes)
        look(76, 86, 200, 24, 11)
    game.draw(ui)
    ui.capture_keys(keys=["j", "k", "l", "m"])
