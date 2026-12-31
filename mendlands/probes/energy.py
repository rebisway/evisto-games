"""Probe: the solar roof, an engine in its garage, the motor pump, then the market which sells energy. Key B goes to the next view."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
machines = town.machines
for item in town.items:
    item.gone |= item.ruin is None
town.changes += 1
town.open_ground()


def place(kind):
    print(kind, next(at for at in ((float(x), float(z)) for x in range(76, 130, 4) for z in range(84, 120, 4)) if town.build(kind, *at, math.pi) is None))
    found = town.yard.places[-1]
    found.done = found.plan.effort
    found.held.clear()
    town.open_ground()
    return found


roof, garage, market = place("solar"), place("garage"), place("market")
machines.done = machines.effort
machines.excavator.done = machines.excavator.effort
machines.x, machines.z, machines.heading = *garage.at(0, .6), garage.turn
machines.energy, machines.state, machines.kits = 34., 17., 1
machines.pump.done = machines.pump.effort
town.open_ground()
clock.tick += 120
town.minutes = clock.minutes
STOPS = ["solar", "back", "garage", "market", "build"]
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        game.clear()
        game.placing = "solar" if stop == "build" else None
        game.chosen = {"garage": ("machine", 0), "build": None, "market": ("place", town.yard.places.index(market))}.get(stop, ("place", town.yard.places.index(roof)))
        if stop == "market":
            game.open(market)
    clock.paused = False
    clock.pending_ticks = 0.
    at, away, turn = (garage, 13, 25) if stop == "garage" else (roof, 9, 200 if stop == "back" else 25)
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = at.x, at.z, at.turn + math.radians(turn + 180), math.radians(20)
    camera.y = terrain.height(at.x, at.z) + 1
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
