"""Probe: the old pump and the excavator, as ruins then at work. Key B goes to the next view."""
import math

from mendlands.game import Game, register

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
digger, pump = town.machines.excavator, town.machines.pump
town.meals.portions = 900.
clock.paused = True
STOPS = ["old_pump", "ruin", "parked", "way", "drag", "lift", "dump", "basin", "motor"]
PART = {"drag": .2, "lift": .45, "dump": .75}
step, shown, line, basin = 0, None, None, None


def tick():
    clock.tick += 1
    town.drinking.cask = .3
    town.step(clock.minutes)


def repair():
    global basin
    digger.done, digger.x, digger.z, digger.heading = digger.effort, 100., 92., 2.4
    town.tools["spade"] = 99
    town.open_ground()
    x, z = min(((float(x), float(z)) for x in range(110, 160, 4) for z in range(80, 124, 4) if not town.refuses_basin(float(x), float(z))), key=lambda at: math.dist(at, (124, 100)))
    print(x, z, town.dig(x, z))
    basin = terrain.basins[-1]


def fit():
    global line
    pump.done = pump.effort
    town.open_ground()
    basin.pour(9)
    barrels = town.watering.barrels
    barrels.volume = .1
    line = town.pipes.drawn([(basin.x, basin.z), (basin.x - 2, basin.z + 16)], None)
    line.pumped = True
    town.pipes.add(line)
    line.done = line.pieces


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        if stop == "parked":
            repair()
        elif stop == "way":
            while digger.phase != "way":
                tick()
            for _ in range(4):
                tick()
        elif stop in PART:
            while digger.phase != "dig" or basin.stage < 1 or abs(1 - digger.wait / 12 - PART[stop]) > .1:
                tick()
        elif stop == "basin":
            while not basin.dug or clock.minutes % 1440 > 17 * 60 or clock.minutes % 1440 < 8 * 60:
                tick()
        elif stop == "motor":
            fit()
            digger.x -= 12
        game.chosen = ("ruin", (pump if stop == "old_pump" else digger).number) if stop in ("old_pump", "ruin") else ("machine", 1)
    x, z, away, yaw, pitch = {"old_pump": (pump.x, pump.z, 5, 60, 22), "ruin": (digger.x, digger.z, 14, 60, 14), "motor": (*(line.pump[:2] if line else (0, 0)), 4.5, 120, 24)}.get(
        stop, (digger.x, digger.z, 13, math.degrees(digger.heading) + 100, 12))
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(x, z) + (.4 if away < 6 else 1.6)
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
