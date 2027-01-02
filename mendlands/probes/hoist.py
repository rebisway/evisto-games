"""Probe: the old tank raised in the three ways, by a player who watches it. Key N goes to the next try; the last ones are bad on purpose."""
import math

from mendlands.game import Game, register
from mendlands.hoist_window import VIEW

register(ui)
for name in ("raised", "strain", "done"):
    ui.register("probe_hoist_" + name, "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
town, hoist = game.world.settlement, game.world.settlement.hoist
town.meals.portions = 900.
hoist.build()
hoist.gantry.done = 999
hoist.winch = hoist.tub = True
while len(town.agents) < 6:
    town.arrivals.add()
hoist.ratio = 6
town.open_ground()
# way, heaps, careful
TRIES = [("winch", 0, True), ("weight", 5, True), ("arms", 0, True), ("weight", 9, False), ("winch", 0, False)]
number, result, calm = -1, 0, 0.
succeed, fail = hoist.succeed, hoist.fail


def over(value):
    global result
    result = value


hoist.succeed, hoist.fail = lambda: over(1), lambda: over(-1)


def draw(ui):
    global number, result, calm
    view, window = game.things.hoist, game.windows["hoist"]
    if ui.key("n") or number < 0:
        number, result, calm = number + 1, 0, 0.
        way, heaps, careful = TRIES[number]
        hoist.heaps = heaps or 3
        game.chosen = "tank", 0
        game.stand(*VIEW)
        window.wanted = way
    way, _, careful = TRIES[number]
    fill = window.fill

    def held(*values):
        fill(*values)
        if view.busy:
            speed = view.seen["velocity"]
            swing = math.hypot(speed[0], speed[2])
            window.pull = way != "weight" and (not careful or swing < .45 or view.raised > .05 and swing < .8)
            window.brake = way == "weight" and careful and view.speed > .8
    window.fill = held
    game.draw(ui)
    window.fill = fill
    if view.busy:
        ui.shared["probe_hoist_raised"], ui.shared["probe_hoist_strain"] = 100 * view.raised, 100 * view.strain
    ui.shared["probe_hoist_done"] = result
    ui.capture_keys(keys=["n"])
