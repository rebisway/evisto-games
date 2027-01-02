"""Probe: the camp from near, then the first collection, at the pace of the game."""
import math
import time

from mendlands.game import Game, register

register(ui)
for name in ("agents_work", "reason", "ms"):
    ui.register("probe_town_" + name, "out", kind="number")
game = Game()
game.quality.watch = lambda *_: None
VIEWS = {"near": (56, 97, 200, 16, 14), "work": (88, 118, 40, 25, 45), "gather": (91, 119, 200, 18, 14), "tents": (56, 105, 200, 30, 17), "camp": (66, 98, 35, 38, 60)}


def show(name):
    x, z, yaw, pitch, distance = VIEWS[name]
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = x, z, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance

costs = []
show("near")


def draw(ui):
    for key, name in (("n", "near"), ("m", "work"), ("b", "camp"), ("h", "gather"), ("j", "tents")):
        if ui.key(key):
            show(name)
    start = time.perf_counter()
    game.draw(ui)
    costs.append(time.perf_counter() - start)
    del costs[:-60]
    ui.shared["probe_town_ms"] = 1000 * sorted(costs)[len(costs) // 2]
    ui.capture_keys(keys=["n", "m", "b", "h", "j"])
    town = game.world.settlement
    ui.shared["probe_town_agents_work"] = sum(agent.state == "work" for agent in town.agents)
    ui.shared["probe_town_reason"] = {"after_hours": 1, "no_way": 2, "full": 3}.get(town.reason, 0)
