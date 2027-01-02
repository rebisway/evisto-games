"""Probe: the scene of the arrival, that of a mission, then the last one with its photographs. Key N ends one and begins the next, J goes to the next shot."""
from mendlands.film import Film, arrival, finale, mission
from mendlands.game import Game, register
from mendlands.lake import BANKS, SOURCE
from mendlands.land import here
from mendlands.nature import flourish

register(ui)
ui.register("probe_film_shot", "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
stage = 0


def draw(ui):
    global stage
    if ui.key("n"):
        stage += 1
        town, lake = game.world.settlement, game.world.settlement.lake
        if stage == 1:
            game.film = Film(arrival())
        elif stage == 2:
            flourish(town, count=240)
            lake.opened, lake.dug, lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
            lake.planted, lake.mud, lake.taint, lake.air = dict.fromkeys(range(BANKS), 9.), .1, .1, 1.
            lake.changes += 1
            town.animals.count.update(insects=40., birds=12., fish=12.)
            while len(town.agents) < 9:
                town.arrivals.add()
            game.film = Film(mission(town, "lake"))
        else:
            game.film = Film(finale(town, game.photos.taken, game.world.journal.entries))
    if ui.key("j") and game.film:
        game.film.skip()
    game.draw(ui)
    ui.shared["probe_film_shot"] = game.film.number if game.film else -1
    ui.capture_keys(keys=["n", "j"])
