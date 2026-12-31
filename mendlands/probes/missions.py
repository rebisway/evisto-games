"""Probe: the goal on the bar, the window of the missions, its hint, and a mission done."""
from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
town = game.world.settlement


def draw(ui):
    if game.collecting:         # enough waste is taken away
        for item in town.items[:12]:
            item.gone = True
        town.records["water_found"] = 1
        game.world.missions.step()
    game.draw(ui)
