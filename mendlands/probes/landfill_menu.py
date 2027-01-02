"""Probe: the mountain of waste chosen on the title, its opening scene, then the windows and the buttons it has of its own."""
from mendlands.game import Game, register
from mendlands.land import LANDS, here
from mendlands.missions_window import show
from mendlands.title import Title

register(ui)
for name in ("choosing", "film", "number"):
    ui.register("probe_landfill_menu_land_" + name, "out", kind="number")
game, title = Game(played=True), Title()
game.sounds.on = False
game.quality.watch = lambda *_: None
GOALS = {"f7": "sides", "f8": "ditches", "f9": "vault", "f10": "lookout", "f11": "hauler"}      # keys of the probe


def draw(ui):
    wanted = next((goal for key, goal in GOALS.items() if ui.key(key)), None)
    if not title.draw(ui, game):
        game.draw(ui)
    ui.capture_keys(keys=list(GOALS))
    if wanted:
        show(game, wanted)
    ui.shared["probe_landfill_menu_land_choosing"], ui.shared["probe_landfill_menu_land_film"], ui.shared["probe_landfill_menu_land_number"] = int(title.choosing), int(bool(game.film)), LANDS.index(here.name)
