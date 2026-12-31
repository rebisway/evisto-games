"""Probe: the four families of what is built, clicked one after the other on the bar."""
from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None


def draw(ui):
    game.world.clock.pending_ticks = 0.
    game.draw(ui)
