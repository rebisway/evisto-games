"""Probe: a storage and a sorting area, placed with the mouse, built, then filled, at the pace of the game."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
# x, z, yaw, pitch, distance
VIEWS = {"h": (78, 100, 20, 38, 24), "j": (86.5, 101, 200, 32, 9), "k": (72, 104, 20, 22, 9)}


def show(name):
    x, z, yaw, pitch, distance = VIEWS[name]
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance


def pass_time(hours):
    world = game.world
    for _ in range(hours * 30):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


show("h")


def draw(ui):
    for name in VIEWS:
        if ui.key(name):
            show(name)
    town = game.world.settlement
    if ui.key("m"):
        town.build("sorting", 72., 104., math.pi)
    if ui.key("l"):
        pass_time(4)
    if ui.key("b"):             # until somebody sorts
        while not any(agent.state == "work" and type(agent.item).__name__ == "Sort" for agent in town.agents):
            pass_time(1)
    if ui.key("n"):
        town.brush((0, 0), (512, 300), 200)
        pass_time(24 * 6 + 2)
    game.draw(ui)
    ui.capture_keys(keys=["b", "h", "j", "k", "l", "m", "n"])
