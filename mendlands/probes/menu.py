"""Probe: the menu of the title before a first game, from the game, its list of saved games, then what quitting does to a talk begun by hand."""
from mendlands.game import Game, register
from mendlands.title import Title

register(ui)
for name in ("shown", "listed", "saved", "frames"):
    ui.register("probe_menu_" + name, "out", kind="number")
game, title = Game(), Title()
game.quality.watch = lambda *_: None
frames = 0


def draw(ui):
    global frames
    frames += 1
    if ui.key("n"):         # some games of other days
        for day in range(1, 4):
            game.saving.begin(game.world.clock.tick)
            game.world.clock.tick += 700 * day
            game.leave(ui)
    if not title.draw(ui, game):
        game.draw(ui)
    ui.capture_keys(keys=["n"])
    ui.shared["probe_menu_shown"], ui.shared["probe_menu_listed"], ui.shared["probe_menu_saved"], ui.shared["probe_menu_frames"] = int(title.shown), int(title.listed), len(title.versions or ()), frames
