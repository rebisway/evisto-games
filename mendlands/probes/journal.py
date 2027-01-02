"""Probe: the photographs of the journal, on the first day then once life has come back. Key N lets it come back."""
from mendlands.game import Game, register
from mendlands.lake import BANKS, SOURCE
from mendlands.land import here
from mendlands.nature import flourish

register(ui)
ui.register("probe_journal_photos", "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None


def draw(ui):
    if ui.key("n"):
        town, lake = game.world.settlement, game.world.settlement.lake
        flourish(town, count=260)
        lake.opened, lake.dug, lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
        lake.planted, lake.mud, lake.taint, lake.air, lake.good = dict.fromkeys(range(BANKS), 9.), .1, .1, 1., 4.
        lake.changes += 1
        town.animals.count.update(insects=40., birds=12., fish=12.)
        game.world.clock.tick += 720 * 40
        town.minutes = game.world.clock.minutes
        game.world.journal.watch(game.world)
    game.draw(ui)
    ui.shared["probe_journal_photos"] = len(game.photos.taken)
    ui.capture_keys(keys=["n"])
