"""Probe: what the forest costs in high quality, one part of it left out at a time. Key B goes to the next variant."""
import dataclasses
import math
import time

from mendlands import game as module, nature_view, quality, render
from mendlands.game import Game, register
from mendlands.nature import flourish
from mendlands.quality import LEVELS

register(ui)
for name in ("fps", "left", "triangles"):
    ui.register("probe_woods_" + name, "out", kind="number")
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda *_: None
game.quality.choose("high")
town, clock, nature = game.world.settlement, game.world.clock, game.nature
flourish(town, count=420)
clock.paused, clock.tick = True, 11 * 30
town.minutes = clock.minutes
LEVELS_SEEN = quality.LEVELS = module.LEVELS = list(LEVELS)
HIGH, NEARER = LEVELS[2], nature_view.NEARER
# name, distances of the simpler trees against the usual ones, without: trees, covers, mirror, or fewer samples
VARIANTS = ["usual", "mirror_off"]
variant = 0
times, sizes = [], {}
upload = nature.work


def counted(ui, terrain):
    upload(Counting(ui), terrain)


class Counting:
    def __init__(self, ui):
        self.ui = ui

    def mesh_upload(self, vertices, indices):
        handle = self.ui.mesh_upload(vertices, indices)
        sizes[handle] = len(indices) // 3
        return handle


nature.work = counted
trees, covers, picture = nature.trees, nature.covers, game.renderer.draw


def simple_trees(ui, camera, sees, level, simpler=0, near=None):
    return trees(ui, camera, sees, level, 3 if near and VARIANTS[variant] == "mirror_simple" else simpler, near)


def draw(ui):
    global variant
    if ui.key("b") and variant < len(VARIANTS) - 1:
        variant += 1
        times.clear()
    name = VARIANTS[variant]
    render.REFLECTED = .42 if name == "small_mirror" else .6
    part = {"half": .5, "quarter": .25}.get(name, 1.)
    nature_view.NEARER = tuple(v * part for v in NEARER)
    if len(times) < 2:
        nature.groves.clear()
        nature.shown = None
    if name == "sorted":
        eye = game.camera.eye
        for plants in nature.woods.values():
            plants.sort(key=lambda plant: math.dist((plant.x, plant.z), (eye[0], eye[2])))
        nature.woods = dict(sorted(nature.woods.items(), key=lambda pair: math.dist(((pair[0][0] + .5) * 32, (pair[0][1] + .5) * 32), (eye[0], eye[2]))))
    nature.trees = (lambda *_: []) if name == "no_trees" else simple_trees
    nature.covers = (lambda *_: setattr(nature, "missing", []) or []) if name == "no_covers" else covers
    LEVELS_SEEN[2] = dataclasses.replace(HIGH, samples={"one_sample": 1, "two_samples": 2}.get(name, 4), close=name != "not_close")
    game.renderer.draw = lambda *values, **more: picture(*(v if k != 9 or name != "mirror_off" else None for k, v in enumerate(values)), **more)
    nature.simple = name == "mirror_simple"
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch, camera.y = 158, 66, math.radians(20), math.radians(24), 34
    camera.distance = camera.wanted = 85
    game.draw(ui)
    times.append(time.perf_counter())
    del times[:-90]
    if len(times) > 2:
        ui.shared["probe_woods_fps"] = (len(times) - 1) / (times[-1] - times[0])
    ui.shared["probe_woods_left"] = len(nature.missing) + len(nature.wanted) + (nature.making is not None)
    ui.shared["probe_woods_triangles"] = sum(sizes.get(draw["mesh"], 0) * len(nature.copies.kept[key][1]) // 8 for near in (None, nature_view.POND) if near in nature.groves and nature.groves[near][1]
                                       for draw in nature.groves[near][1] for key in nature.copies.kept if nature.copies.kept[key][0] == draw["transforms"])
    ui.capture_keys(keys=["b"])
