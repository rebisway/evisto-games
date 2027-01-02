"""Paints the picture of the title from the game itself, without its bar: the forest of the 20th day before the quarry, for tools/make_title.py."""
import math

from mendlands.game import Game, register

register(ui)
ui.register("probe_title_nature_left", "out", kind="number")
game = Game()
game.quality.watch = lambda *_: None
game.quality.choose("extreme")
game.begun = True
game.world.clock.paused = True
town, terrain, clock, camera = game.world.settlement, game.world.terrain, game.world.clock, game.camera
# x, z, height of the point looked at, yaw, pitch and distance
VIEW = 156, 74, 51, 50, 11, 100
grown, seen = False, 0


def grow():
    """Seeds in loose rows around the hollow, then twenty days."""
    for n in range(400):
        kinds = [kind for kind, count in town.nature.seeds.items() if count]
        if not kinds:
            break
        a, r = n * 2.39996, 17 + 1.1 * math.sqrt(n)
        town.sow(kinds[n % len(kinds)], 168 + 1.5 * r * math.cos(a), 56 + r * math.sin(a))
    while clock.minutes < 20 * 1440 + 11 * 60:
        clock.tick += 1
        town.step(clock.minutes)


def draw(ui):
    global grown, seen
    seen += 1
    if seen > 60 and not grown:
        grown = True
        grow()
    x, z, up, yaw, pitch, distance = VIEW
    camera.x, camera.z, camera.y, camera.yaw, camera.pitch = x, z, up, math.radians(yaw), math.radians(pitch)
    camera.distance = camera.wanted = distance
    camera.floor = terrain.ground(x, z) - 4
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt())
    things += game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 860, things, 0, game.nature.mirror)
    ui.shared["probe_title_nature_left"] = len(game.nature.missing) + len(game.nature.wanted) + (game.nature.making is not None)
