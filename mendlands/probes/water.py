"""Probe: hollows ordered with the mouse, dug, filled by the rain, and young trees watered with a bucket."""
import math

from mendlands import basins
from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
town, terrain = game.world.settlement, game.world.terrain
town.build("craft_shop", 72., 104., math.pi)
town.yard.places[-1].done = 999
town.yard.places[-1].held = {"scrap_metal": 6}
town.yard.order(town.yard.places[-1], "bucket")
town.open_ground()


def look(x, z, yaw, pitch, distance):
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


def until(test):
    """Let time pass until this happens."""
    world = game.world
    for _ in range(6000):
        if found := test():
            world.clock.paused = True
            return found
        world.clock.tick += 1
        town.step(world.clock.minutes)


def someone(test):
    agent = until(lambda: next((agent for agent in town.agents if test(agent)), None))
    if agent:
        look(agent.x, agent.z, math.degrees(agent.heading) + 130, 14, 6)


def carries(state):
    return lambda agent: agent.state == state and getattr(agent.item, "full", False) and (state == "work" or agent.along > 6)


SPOT = min(((x, z) for x in range(30, 160, 2) for z in range(60, 180, 2) if basins.refusal(town, x, z) is None), key=lambda at: math.dist(at, (84, 124)))
look(*SPOT, 25, 38, 26)


def draw(ui):
    if ui.key("j"):
        someone(lambda agent: agent.state == "work" and type(agent.item).__name__ == "Dig" and terrain.basins[0].stage > 1)
    if ui.key("k"):
        until(lambda: terrain.basins[0].dug and town.rain and terrain.basins[0].volume > 4)
        look(*SPOT, 25, 16, 17)
    if ui.key("l"):
        until(lambda: not town.rain)
        terrain.basins[0].pour(12)
        for n in range(8):
            a = n * math.tau / 8
            town.sow(("oak", "birch", "bush")[n % 3], SPOT[0] + 7.5 * math.sin(a), SPOT[1] + 7.5 * math.cos(a))
            town.sow("pine", SPOT[0] + 30 * math.sin(a), SPOT[1] + 30 * math.cos(a))
        someone(carries("walk"))
    if ui.key("m"):
        someone(carries("work"))
    if ui.key("n"):
        end = game.world.clock.minutes + 9 * 1440
        until(lambda: game.world.clock.minutes >= end and 10 * 60 <= game.world.clock.minutes % 1440 < 12 * 60 and not town.rain)
        look(*SPOT, 25, 18, 24)
    game.draw(ui)
    ui.capture_keys(keys=["j", "k", "l", "m", "n"])
