"""One frame of the game: player commands, simulation steps, then what is shown."""
import math

from ..physics.body import Body
from ..render.view import View
from ..sim.player import BACK, FORWARD, KEYS, LEFT, RIGHT, RUN_KEY, TURN_LEFT, TURN_RIGHT, axis
from ..sim.simulation import Simulation
from ..texts import translator
from . import channels, hud, session
from .controls import ACT, LIFT, interact

MOUSE = 2.2             # radians for a mouse move as wide as the view
TURN = 1.9              # radians per second with the keys
SAVE, LOAD = "k", "l"   # F5 and F6 are reserved by Evisto
VIEW_HEIGHT = 655       # height units of scene3d, what the widget leaves under the top line


class Game:
    def __init__(self):
        self.simulation = Simulation()
        self.view = View()
        self.captured = False       # the mouse turns the view
        self.button = False         # left button held while captured
        self.armed = False          # false until the click that captured the mouse is released
        self.acting = False         # the action was held on the last frame
        self.target = ""            # what the reticle points at
        self.requesting = False     # the lift key was held on the last frame
        self.eye, self.jump = None, 0.      # eye shown on the last frame, largest move seen
        self.status, self.version = "", 0   # outcome of the last save or load

    def draw(self, ui):
        simulation, player = self.simulation, self.simulation.player
        # Escape is only kept while it releases the mouse, so that it can still leave the talk
        ui.capture_keys(keys=[*KEYS, "p", ACT, LIFT, SAVE, LOAD, *(["escape"] if self.captured else [])])
        if ui.key("p"):
            simulation.paused = not simulation.paused
        if ui.key(SAVE):
            session.save(self, ui)
        if ui.key(LOAD):
            session.load(self, ui)
        dt = ui.dt()
        if not simulation.paused:
            player.look(TURN * dt * axis(ui.key_down, TURN_RIGHT, TURN_LEFT), 0.)
        ahead = axis(ui.key_down, FORWARD, BACK)
        velocity = (0., 0., 0.)
        if not simulation.ride:
            velocity = player.velocity(ahead, axis(ui.key_down, RIGHT, LEFT), ui.key_down(RUN_KEY))

        body = Body(ui, simulation.rail.lift)
        body.ensure(player.position, simulation.rail.pose())
        channels.obey(self, ui, body)
        push = interact(self, ui)
        if simulation.ride:
            # Forward works the wagon towards where the rider looks
            push = ahead if math.cos(player.yaw - simulation.rail.pose()[1]) >= 0 else -ahead
        simulation.advance(dt, body, velocity, push)

        tr = translator(ui.lang)
        clicked = hud.bar(ui, tr, simulation)
        if clicked == "pause":
            simulation.paused = not simulation.paused
        elif clicked == "save":
            session.save(self, ui)
        elif clicked == "load":
            session.load(self, ui)
        self.view.draw(ui, simulation, self.target, VIEW_HEIGHT)
        # Must follow the view: a click in it starts the capture
        moves = ui.capture_mouse(not simulation.paused)
        self.captured = moves is not None
        self.button = bool(moves) and self.armed and bool(moves[2])
        self.armed = bool(moves) and (self.armed or not moves[2])
        if moves:
            player.look(MOUSE * moves[0], MOUSE * moves[1])
        hud.overlay(ui, tr, simulation, self.captured, self.target)
        channels.publish(self, ui)
