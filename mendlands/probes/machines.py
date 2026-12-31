"""Probe: the loader at work, its garage, a mound. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.machines import REPAIR

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
town, clock = game.world.settlement, game.world.clock
machines = town.machines
town.meals.portions = 900.
machines.done = REPAIR
town.energy.stock = 900.
town.records["machines"] = 1
print(town.build("garage", 90., 80., math.pi))
town.yard.places[-1].done = 999
town.hoist.build()
town.hoist.gantry.done = 999
town.open_ground()
target = next((float(x), float(z)) for x in range(130, 180, 4) for z in range(90, 118, 4) if not machines.refusal(float(x), float(z)))
machines.x, machines.z, machines.heading = 90., 74., math.pi
machines.dump_at(target)
clock.paused = True
STOPS = ["parked", "heap", "load", "carry", "dump", "mound", "gantry"]
step, shown = 0, None


def tick():
    clock.tick += 1
    town.drinking.cask = .3
    town.step(clock.minutes)


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        if stop == "mound":
            while machines.moved < 30:
                tick()
        elif stop not in ("parked", "gantry"):
            while machines.phase != stop:
                tick()
            for _ in range({"heap": 6, "carry": 5, "load": 3, "dump": 1}[stop]):
                tick()
        while clock.minutes % 1440 > 17 * 60 or clock.minutes % 1440 < 8 * 60:
            tick()
    x, z, away, yaw, pitch = {"mound": (*target, 34, 40, 18), "gantry": (176, 135, 38, 212, 11)}.get(stop, (machines.x, machines.z, 11, 300 if stop != "parked" else 25, 15))
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = game.world.terrain.height(x, z) + 1
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
