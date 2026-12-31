"""Probe: the question before a new game, and what each answer does; a window over the scene."""
from mendlands.game import Game, register

register(ui)
ui.register("worlds", "out", kind="number")
ui.register("asking", "out", kind="number")
game = Game()
game.begun = True
game.quality.watch = lambda dt: None
first = game.world


def draw(ui):
    game.draw(ui)
    ui.shared["worlds"], ui.shared["asking"] = 1 + (game.world is not first), int(game.asking)
