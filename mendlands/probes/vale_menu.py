"""Probe: the valley of seeds chosen on the title, its opening scene, then the windows and the buttons it has of its own."""
from mendlands.game import Game, register
from mendlands.land import LANDS, here
from mendlands.missions_window import show
from mendlands.title import Title
from mendlands.workshop import new_place

register(ui)
for name in ("choosing", "film", "number"):
    ui.register("probe_vale_menu_land_" + name, "out", kind="number")
game, title = Game(played=True), Title()
game.sounds.on = False
game.quality.watch = lambda *_: None
GOALS = {"f7": "gauges", "f8": "harvest_limit", "f9": "fields", "f10": "selection", "f11": "flour"}      # keys of the probe


def draw(ui):
    wanted = next((goal for key, goal in GOALS.items() if ui.key(key)), None)
    if not title.draw(ui, game):
        game.draw(ui)
    ui.capture_keys(keys=list(GOALS))
    if wanted in ("selection", "flour"):        # something to look at
        town = game.world.settlement
        for kind, x, z in (("field", 226., 250.), ("mill", 264., 321.)):
            if not any(place.kind == kind for place in town.yard.places):
                place = new_place(kind, x, z, .32 if kind == "mill" else 0.)
                place.build(1000)
                town.yard.add(place)
        town.cereals.lots.update(einkorn=3, emmer=1)
        town.machines.halls[0].done = 300
    if wanted:
        show(game, wanted)
    ui.shared["probe_vale_menu_land_choosing"], ui.shared["probe_vale_menu_land_film"], ui.shared["probe_vale_menu_land_number"] = int(title.choosing), int(bool(game.film)), LANDS.index(here.name)
