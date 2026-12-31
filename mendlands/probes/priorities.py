"""Probe: the guided beginning on the bar, then the window of the order of work."""
from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None


def draw(ui):
    game.draw(ui)
