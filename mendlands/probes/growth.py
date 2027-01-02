"""Probe: from the desert to the forest. A click plants a seed, key N orders the others then lets days pass until the next picture."""
import math

from mendlands.game import Game, register

register(ui)
ui.register("probe_growth_nature_left", "out", kind="number")
game = Game()
game.quality.watch = lambda *_: None
game.world.clock.paused = True
STOPS = [5, 16, 30, 45]     # day of each picture
step = 0


def order_all():
    """Seeds in loose rows on the south bank of the hollow."""
    town = game.world.settlement
    for n in range(400):
        kinds = [kind for kind, count in town.nature.seeds.items() if count]
        if not kinds:
            return
        a = n * 2.39996
        r = 17 + 1.1 * math.sqrt(n)
        town.sow(kinds[n % len(kinds)], 168 + 1.5 * r * math.cos(a), 56 + r * math.sin(a))


def draw(ui):
    global step
    game.begun = True           # no saved game instead
    town, clock, camera = game.world.settlement, game.world.clock, game.camera
    if ui.key("n") and step < len(STOPS):
        if not step:
            order_all()
            game.clear()
        while clock.minutes < STOPS[step] * 1440 + 11 * 60:
            clock.tick += 1
            town.step(clock.minutes)
        step += 1
    camera.x, camera.z, camera.yaw, camera.pitch = 158, 66, math.radians(20), math.radians(24)
    camera.y = 34
    camera.distance = camera.wanted = 85
    game.draw(ui)
    nature = game.nature
    ui.shared["probe_growth_nature_left"] = len(nature.missing) + len(nature.wanted) + (nature.making is not None)
    ui.capture_keys(keys=["n", "v", "b"])
