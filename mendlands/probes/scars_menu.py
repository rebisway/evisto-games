"""Probe: the scarred land chosen on the title, its opening scene, then the windows and the buttons it has of its own."""
from mendlands.game import Game, register
from mendlands.land import LANDS, here
from mendlands.missions_window import show
from mendlands.title import Title

register(ui)
for name in ("choosing", "film", "number"):
    ui.register("probe_scars_menu_land_" + name, "out", kind="number")
game, title = Game(played=True), Title()
game.sounds.on = False
game.quality.watch = lambda *_: None
GOALS = {"f7": "zones_known", "f8": "corridors", "f9": "memory_kept", "f10": "trail_laid", "f11": "forge"}      # keys of the probe


def draw(ui):
    wanted = next((goal for key, goal in GOALS.items() if ui.key(key)), None)
    if not title.draw(ui, game):
        game.draw(ui)
    ui.capture_keys(keys=list(GOALS))
    if wanted == "corridors":           # as if they had been mapped
        zones = game.world.settlement.zones
        zones.states[:] = ["known"] * len(zones.states)
        zones.changes += 1
    if wanted:
        show(game, wanted)
    ui.shared["probe_scars_menu_land_choosing"], ui.shared["probe_scars_menu_land_film"], ui.shared["probe_scars_menu_land_number"] = int(title.choosing), int(bool(game.film)), LANDS.index(here.name)
