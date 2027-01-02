"""Paints two pictures of what the land may become, for tools/make_vision.py: the wood and its lake, then the camp and its people. Key N goes to the second one."""
import math

from mendlands.game import Game, register
from mendlands.lake import BANKS, SOURCE
from mendlands.land import here
from mendlands.nature import flourish
from mendlands.sky import light

register(ui)
ui.register("probe_vision_left", "out", kind="number")
game = Game()
game.begun = True
game.quality.watch = lambda *_: None
game.quality.choose("extreme")
game.world.clock.paused = True
town, terrain, camera, lake = game.world.settlement, game.world.terrain, game.camera, game.world.settlement.lake
# x, z, height of the point looked at, yaw, pitch and distance, then the hour
VIEWS = [((172, 54, 35, 118, 9, 30), 8.5), ((82, 101, 38, 58, 11, 34), 17.6)]
PLACES = (("shelter", 84., 112., 3.6), ("shelter", 92., 104., 4.2), ("garden", 88., 92., .3), ("craft_shop", 74., 116., 3.1), ("water_tower", 62., 112., 0.), ("storage", 98., 112., .2))
view, seen = 0, 0


def settle():
    """An old wood, a clear lake, a camp which is built, and people at work."""
    flourish(town, count=420)
    lake.opened, lake.dug, lake.firm = set(range(SOURCE)), set(range(len(here.OUTLET))), set(range(len(here.OUTLET)))
    lake.planted, lake.mud, lake.taint, lake.air = dict.fromkeys(range(BANKS), 9.), .05, .05, 1.
    lake.changes += 1
    town.animals.count.update(insects=60., birds=24., fish=20., deer=6.)
    for kind, x, z, turn in PLACES:
        if (why := town.build(kind, x, z, turn)) is None:
            town.yard.places[-1].done = town.yard.places[-1].plan.effort
        else:
            print("VISION", kind, why)
    while len(town.agents) < 9:
        town.arrivals.add()
    for agent, (x, z, turn) in zip(town.agents, ((80, 101, 1), (81.5, 102, 4), (84, 97, 2.6), (77, 110, .4), (76, 112, 2.4), (89, 94.5, 2), (86, 96, 5), (90, 108, 1.2), (88, 102, 0))):
        agent.x, agent.z, agent.heading, agent.state, agent.moving = x, z, turn, "visit", False


def draw(ui):
    global view, seen
    seen += 1
    if seen == 60:
        settle()
    if ui.key("n"):
        view = 1
    (x, z, up, yaw, pitch, distance), hour = VIEWS[view]
    camera.x, camera.z, camera.y, camera.yaw, camera.pitch = x, z, up, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance
    camera.floor = -math.inf
    a, _, b = camera.eye
    camera.floor = terrain.ground(a, b) + 1.6
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt())
    things += game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 810, things, 0, game.nature.mirror, light(hour))
    ui.shared["probe_vision_left"] = len(game.nature.missing) + len(game.nature.wanted) + (game.nature.making is not None)
    ui.capture_keys(keys=["n"])
