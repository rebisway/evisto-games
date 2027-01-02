"""Probe: the question before a new game, and what each answer does; a window over the scene."""
from mendlands.game import Game, register
from mendlands.title import Title

register(ui)
ui.register("probe_new_game_worlds", "out", kind="number")
ui.register("probe_new_game_asking", "out", kind="number")
game, title = Game(), Title()
title.shown = False
game.begun = True
game.quality.watch = lambda *_: None
first = game.world


def draw(ui):
    if not title.draw(ui, game):
        game.draw(ui)
    ui.shared["probe_new_game_worlds"], ui.shared["probe_new_game_asking"] = 1 + (game.world is not first), int(game.asking)
