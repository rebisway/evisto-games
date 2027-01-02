"""Probe: the game is played, begun again by a new script as on the next opening, then a new one is asked for."""
from mendlands.game import Game, register

register(ui)
ui.register("probe_saving_versions", "out", kind="number")
ui.register("probe_saving_failed", "out", kind="number")
game = Game()


def draw(ui):
    global game
    if ui.key("m"):
        game.world.settlement.brush((92, 122), (92, 122), 15)
    if ui.key("k"):
        game.saving.waited = 100
    if ui.key("o"):
        game = Game()
    if ui.key("n"):
        game.restart()
    game.draw(ui)
    ui.capture_keys(keys=["m", "k", "o", "n"])
    ui.shared["probe_saving_versions"] = len(ui.saves("mendlands"))
    ui.shared["probe_saving_failed"] = int(game.saving.failed)
