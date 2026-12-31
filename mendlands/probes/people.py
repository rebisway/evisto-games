"""Probe: the inhabitants from very close, standing in a row, then in the poses of their works. Key B goes to the next view."""
import math

from mendlands import people
from mendlands.agents import Agent
from mendlands.game import Game, register
from mendlands.people import LOOKS

register(ui)
game = Game()
game.begun = True
game.world.opening.leave()
game.quality.watch = lambda dt: None
game.world.clock.paused = True
town, terrain = game.world.settlement, game.world.terrain
PLACE = 96., 92.
POSES = [people.STANDING, people.walking(.35, False), people.walking(.75, True), people.pushing(people.walking(.2, False)), people.working(.4), people.working(1.3), people.at_table(.5), people.pumping(.6), people.POURING, people.DRINKING, people.SITTING]
crew = [Agent(n, "", PLACE[0] - .75 * n, PLACE[1], state="visit") for n in range(len(LOOKS))]
# first one looked at, metres, height of the look, direction, slope, whether they show their poses
VIEWS = [(1., 2.3, 1.55, 180, 3, False), (4., 2.3, 1.55, 180, 3, False), (7., 2.3, 1.55, 180, 3, False), (0., .95, 1.60, 205, 2, False), (3., 6.5, .95, 200, 8, True), (8., 6.5, .95, 160, 8, True), (5., 7.5, .95, 95, 8, True)]
view = 0
draws, pose_of = game.things.draws, people.pose_of


def crowd(ui, *values, **more):
    found = draws(ui, *values, **more)
    for n, somebody in enumerate(crew):
        somebody.moving = False
        x, z = somebody.x, somebody.z
        found += people.draw_person(game.things, ui, town, somebody, (x, terrain.height(x, z), z), 0., 0., 1., False)
    return found


def posed(town, agent, part, time):
    return (POSES[agent.id] if VIEWS[view][5] else people.STANDING) if agent in crew else pose_of(town, agent, part, time)


people.pose_of, game.things.draws = posed, crowd


def draw(ui):
    global view
    if ui.key("b") and view < len(VIEWS) - 1:
        view += 1
    first, away, high, yaw, pitch, _ = VIEWS[view]
    camera = game.camera
    camera.x, camera.z, camera.yaw, camera.pitch = PLACE[0] - .75 * first, PLACE[1], math.radians(yaw), math.radians(pitch)
    camera.y = terrain.height(*PLACE) + high
    camera.distance = camera.wanted = away
    camera.update = lambda *_, **__: setattr(camera, "floor", terrain.height(*PLACE) + 1.)
    game.draw(ui)
    game.things.time += ui.dt()
    ui.capture_keys(keys=["b"])
