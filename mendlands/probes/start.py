"""Probe: the title, then the scene of the arrival and the first lesson as a player sees them, but silent."""
from mendlands.game import Game, register
from mendlands.title import Title

register(ui)
ui.register("probe_start_film", "out", kind="number")
game, title = Game(played=True), Title()
game.sounds.on = False


def draw(ui):
    if not title.draw(ui, game):
        game.draw(ui)
    ui.shared["probe_start_film"] = 0 if title.shown else 1 if game.film else 2
