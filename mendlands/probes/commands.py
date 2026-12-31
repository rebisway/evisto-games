"""Probe: the larger scene, the messages on the bar, and the window of the commands."""
from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda dt: None


def draw(ui):
    if ui.key("n"):
        game.world.opening.leave()
        game.world.settlement.drinking.cask = 0.
        game.world.settlement.agents[0].thirst = .03
    game.draw(ui)
    ui.capture_keys(keys=["n"])
