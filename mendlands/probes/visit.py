"""Probe: the map on foot. Key P goes in at the camp, key B goes to the next view."""
import math

from mendlands.game import Game, register

register(ui)
ui.register("probe_visit_mouse", "out", kind="number")
game = Game()
game.quality.watch = lambda *_: None
game.world.clock.paused = True


def stand(x, z, yaw, rise=0., view="eyes"):
    visit = game.visit
    visit.view, visit.followed = view, None
    visit.walker.x, visit.walker.z, visit.walker.heading = x, z, math.radians(yaw)
    visit.walker.settle(game.world.settlement.paths)
    visit.camera.yaw, visit.camera.rise = math.radians(yaw), rise


def work(view):
    """Somebody at work, seen from behind or through the eyes."""
    town, clock, visit = game.world.settlement, game.world.clock, game.visit
    town.brush((90, 110), (90, 110), 60)
    for _ in range(3000):
        busy = [agent.id for agent in town.agents if agent.state == "work" and agent.done > 1]
        if busy:
            break
        clock.tick += 1
        town.step(clock.minutes)
    visit.view = view
    visit.follow(town, busy[0])
    visit.camera.rise = -.45 if view == "eyes" else -.15


def leave():
    while game.visit.view:
        game.visit.next_view(game.world.settlement, game.camera, None)


STOPS = [lambda: stand(412, 200, -20, .1), lambda: stand(420, 200, 20, -.12, "behind"), lambda: stand(442, 119, 0), lambda: work("behind"), lambda: work("eyes"),
         lambda: stand(150, 380, 145, .1), leave]


def draw(ui):
    if ui.key("b") and STOPS:
        STOPS.pop(0)()
    game.draw(ui)
    ui.shared["probe_visit_mouse"] = int(game.visit.captured)
    ui.capture_keys(keys=["b", "p"])
