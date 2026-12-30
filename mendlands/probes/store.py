"""Probe: the window of the store, opened with the mouse, a tool in use and a seed taken to be planted."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.quality.watch = lambda dt: None
town = game.world.settlement
for kind, x, z in (("storage", 84., 98.), ("craft_shop", 72., 104.)):
    town.build(kind, x, z, math.pi)
    town.yard.places[-1].done = 999
town.yard.places[1].held = {"mixed_waste": 120, "scrap_wood": 90, "scrap_metal": 30, "scrap_glass": 24, "organic_waste": 36, "board": 16}
town.yard.places[2].made.update(wheelbarrow=1, bucket=2)
town.open_ground()
town.brush((92, 122), (92, 122), 18)
while not town.tools["tongs"] and not town.tools["rake"]:
    game.world.clock.tick += 1
    town.step(game.world.clock.minutes)
game.world.clock.paused = True


def draw(ui):
    game.draw(ui)
