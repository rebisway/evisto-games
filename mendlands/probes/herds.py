"""Probe: a pen with each kind of animals, from near and from the camp. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.herds import KINDS, RACK, TROUGH
from mendlands.nature import flourish

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
flourish(town)
for item in town.items:
    item.gone |= item.ruin is None
town.changes += 1
town.animals.count.update(rabbits=9., birds=12., deer=5.)
town.open_ground()
spots = sorted(((float(x), float(z)) for x in range(60, 180, 4) for z in range(40, 130, 4)), key=lambda at: math.dist(at, (120, 80)))
print(next(at for at in spots if town.build("pen", *at, math.pi) is None))
pen = town.yard.places[-1]
pen.done = pen.plan.effort
pen.held.clear()
town.open_ground()
STOPS = ["empty", "rabbits", "birds", "deer", "above", "build"]
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        if stop in KINDS:
            town.herds.tame(pen, None)
            town.herds.tame(pen, stop)
            for _ in range(720 * 9):
                pen.hay, pen.water = RACK - 5, TROUGH
                town.herds.step()
        game.placing, game.chosen = ("pen", None) if stop == "build" else (None, ("place", len(town.yard.places) - 1))
    clock.paused = False
    clock.pending_ticks = 0.
    x, z, away, turn, pitch = (pen.x, pen.z, 24, 25, 30) if stop in ("above", "build") else (pen.x, pen.z, 8.5, 20, 17)
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, pen.turn + math.radians(turn + 180), math.radians(pitch)
    camera.y = terrain.height(x, z) + .8
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
