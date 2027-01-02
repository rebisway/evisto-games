"""Probe: the plants of each climate side by side, grown up, over their meadow. The key N goes to the next land."""
import math
from random import Random

from mendlands.game import Game, register
from mendlands.land import LANDS, here
from mendlands.model import World
from mendlands.photos import PhotoCamera

register(ui)
for name in ("shown", "left", "fps"):
    ui.register("probe_flora_" + name, "out", kind="number")
game = Game()
game.quality.choose("high")
VIEWS = tuple((land, near) for land in LANDS for near in (False, True))
shown, times, at = 1, [], None


def begin(land):
    """A row of plants on a flat place, and grown ones behind for the meadow."""
    global at
    game.enter(World(land))
    game.world.clock.paused = True
    town, terrain = game.world.settlement, game.world.terrain
    rng = Random(4)
    spots = [(x, z) for x in range(120, 400, 6) for z in range(120, 400, 6)]

    def flat(x, z):
        return max(abs(terrain.height(x + a, z + b) - terrain.height(x, z)) for a in range(-24, 25, 6) for b in range(-16, 17, 8))
    at = min(spots, key=lambda spot: flat(*spot) + (9 if math.dist(spot, here.FIRE) < 50 or math.dist(spot, here.POND) < 60 else 0))
    town.nature.plants[:] = [plant for plant in town.nature.plants if math.dist((plant.x, plant.z), at) > 40]
    for n, role in enumerate(("bush", "birch", "oak", "pine", "spruce", "bush")):
        plant = town.nature.plant(role, at[0] - 21 + 8.4 * n, at[1] + 1.5 * (n % 2), rng, 30.)
        plant.look, plant.full = n % 3, 1.
        plant.follow_age()
    for n in range(8):
        plant = town.nature.plant("bush", at[0] - 24 + 6.6 * n, at[1] + 7. + (n % 3), rng, 30.)
        plant.look, plant.full = n % 3, .8
        plant.follow_age()
    town.nature.settle()


begin(VIEWS[0][0])


def draw(ui):
    global shown
    if ui.key("n"):
        shown = min(len(VIEWS), shown + 1)
        times.clear()
        if VIEWS[shown - 1][0] != here.name:
            begin(VIEWS[shown - 1][0])
    ui.capture_keys(keys=["n"])
    town, terrain = game.world.settlement, game.world.terrain
    camera = PhotoCamera(terrain, *((at[0] - 14, at[1] + 6, 7., 0., 9.) if VIEWS[shown - 1][1] else (at[0], at[1] + 4, 32., 0., 8.)))
    camera.horizon.update(terrain, camera.eye)
    things = game.things.draws(ui, game.world, camera, None, ui.dt()) + game.nature.draws(ui, town, camera, game.quality.level, ui.dt())
    game.renderer.draw(ui, terrain, camera, game.quality.level, None, None, 594, things, 0, game.nature.mirror, None, game.quality.resolution.value)
    times.append(ui.dt())
    last = times[-120:]
    ui.shared["probe_flora_shown"], ui.shared["probe_flora_left"], ui.shared["probe_flora_fps"] = shown, len(game.nature.missing) + len(game.nature.wanted), len(last) / max(1e-6, sum(last))
