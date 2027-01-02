"""Probe: the window of the contracts, then a pipe with its valve in each position. Key B goes to the next view."""
import math

from mendlands.basins import EFFORT, Basin, refusal
from mendlands.contracts import DEALS
from mendlands.game import Game, register
from mendlands.land import here

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
for item in town.items:
    item.gone |= item.ruin is None
town.changes += 1
town.road.cleared, town.road.firm = set(range(len(here.ROAD_PIECES))), set(here.ROAD_SOFT)
town.open_ground()
for kind, x, z in (("market", 84., 100.), ("craft_shop", 96., 92.)):
    print(kind, town.build(kind, x, z, math.pi))
    town.yard.places[-1].done = 999
    town.yard.places[-1].held.clear()
town.yard.workshops[0].made.update(pipe=20, pump=2)
at = next((float(x), float(z)) for x in range(60, 120, 4) for z in range(66, 130, 4) if refusal(town, float(x), float(z)) is None)
basin = Basin(terrain, *at)
terrain.basins.append(basin)
basin.build(EFFORT)
basin.pour(20)
town.nature.dig(basin)
town.open_ground()
print(town.lay([at, (at[0] + 9, at[1] + 1), (at[0] + 9, at[1] + 1)]))
line = town.pipes.lines[0]
line.done = line.pieces
town.contracts.signed["glassworks"] = [25, 7]
STOPS = ["contracts", "market", "open", "half", "closed"]
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        game.clear()
        if stop == "contracts":
            game.open_page("contracts")
        elif stop == "market":
            game.open(town.trade.market)
        else:
            line.valve, game.chosen = stop, ("pipe", 0)
            town.pipes.changes += 1
    clock.paused, clock.pending_ticks = False, 0.
    x, z = line.at(1.4) if stop in ("open", "half", "closed") else (84., 100.)
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(205), math.radians(30)
    camera.y = terrain.height(x, z) + .1
    camera.distance = camera.wanted = 2.6 if stop in ("open", "half", "closed") else 24
    game.draw(ui)
    ui.capture_keys(keys=["b"])
