"""Probe: the marks on the trees to fell, one which falls, its stump and its wood, then the seeds. Key B goes to the next view."""
import math

from mendlands.game import Game, register
from mendlands.nature import flourish
from mendlands.plants import KINDS

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = game.draw_pause = lambda *_: None
town, clock, terrain = game.world.settlement, game.world.clock, game.world.terrain
flourish(town)
trees = [plant for plant in town.plants if plant.kind == "birch" and plant.ripe]
tree = min(trees, key=lambda plant: sum(math.dist((plant.x, plant.z), (other.x, other.z)) < 9 for other in town.plants))
STOPS = ["marked", "falls", "ground", "stump", "seeds"]
AT = {"falls": 1.25, "ground": 1.75}
step, shown = 0, None


def draw(ui):
    global step, shown
    if ui.key("b") and step < len(STOPS) - 1:
        step += 1
    stop = STOPS[step]
    if shown != step:
        shown = step
        game.clear()
        game.planting = {"marked": "fell", "seeds": "gather"}.get(stop)
        if stop == "marked":
            town.forest.mark("fell", (tree.x, tree.z), (tree.x, tree.z), 12)
        elif stop == "falls":
            town.forest.felled((tree.x, tree.z), 0.)
        elif stop == "seeds":
            town.forest.mark("fell", (tree.x, tree.z), (tree.x, tree.z), 12, False)
            town.forest.mark("gather", (tree.x, tree.z), (tree.x, tree.z), 14)
    clock.paused, clock.pending_ticks = False, 0.
    if stop in AT:                  # held at a moment of the fall
        view = game.nature
        begun = view.felled.begun.get((tree.x, tree.z))
        if begun is not None:
            view.time = begun + AT[stop]
    camera = game.camera
    away = 5 if stop == "stump" else 19
    camera.x, camera.z, camera.yaw, camera.pitch = tree.x, tree.z, math.radians(70), math.radians(26 if stop == "stump" else 14)
    camera.y = terrain.height(tree.x, tree.z) + (.3 if stop == "stump" else 3)
    camera.distance = camera.wanted = away
    game.draw(ui)
    ui.capture_keys(keys=["b"])
