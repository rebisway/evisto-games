"""One frame of the game: player commands, simulation steps, then what is shown."""
import math

from ..physics import guide, tipper
from ..physics.body import WORLD, Body
from ..render.view import View
from ..sim.level import SPAWN
from ..sim.player import BACK, FORWARD, KEYS, LEFT, RIGHT, RUN_KEY, TURN_LEFT, TURN_RIGHT, axis
from ..sim.simulation import Simulation
from ..texts import translator
from . import building, channels, hud, session, title
from .menu import Menu, SUBSCREENS
from .settings import CHOICES
from .sounds import Sounds
from .controls import ACT, LIFT, NOTEBOOK, interact

MOUSE = 2.2             # radians for a mouse move as wide as the view
TURN = 1.9              # radians per second with the keys
SAVE, LOAD = "k", "l"   # F5 and F6 are reserved by Evisto
VIEW_HEIGHT = 695       # height units of scene3d, the whole widget


def new_game():
    """A new campaign: the goods lift is out of service, its winch is to be fitted."""
    simulation = Simulation()
    simulation.rail.lift.winch.fitted.clear()
    simulation.rail.freight.required = True
    simulation.rail.locks.required = True
    simulation.rail.lift.winch.boiler.required = True
    return simulation


class Game:
    def __init__(self):
        self.simulation = new_game()
        self.building = building.Building()
        self.view = View()
        self.captured = False       # the mouse turns the view
        self.button = False         # left button held while captured
        self.armed = False          # false until the click that captured the mouse is released
        self.acting = False         # the action was held on the last frame
        self.target = ""            # what the reticle points at
        self.requesting = False     # the lift key was held on the last frame
        self.eye, self.jump = None, 0.      # eye shown on the last frame, largest move seen
        self.status, self.version = "", 0   # outcome of the last save or load
        self.menu = Menu()
        self.sounds = Sounds()
        self.notebook = self.noting = False     # the notebook is open, its key held
        self.paper = ""                          # the paper held up to be read
        self.zoom = 1.                           # of that paper
        self.reading, self.refusal = None, ""    # part of the gauge aimed at, why it does not move
        self.pushing = None                     # part the gauge is pushed by
        self.winching = set()                   # keys of the winch held on the last frame
        self.goal = ""                           # of the push a test script asked for
        self.guided = None                      # top of the guide pennant
        self.strapping = self.carting = False   # strap key held, cart being pushed
        self.shoeing = False                    # brake key of the cart held
        self.asked = False          # whether a saved game was looked for since the title opened

    def draw(self, ui):
        simulation, player, menu = self.simulation, self.simulation.player, self.menu
        menu.settings.read(ui)
        if menu.screen == "title" and not self.asked:
            menu.saved, self.asked = session.exists(ui), True
        # Escape is only kept while it has a use here, so that it can still leave the talk
        ui.capture_keys(keys=menu.keys() if menu.screen else
                        [*KEYS, "p", ACT, LIFT, SAVE, LOAD, *building.KEYS, NOTEBOOK, *(["escape"] if self.captured else [])])
        if not menu.screen:
            if ui.key("p") or ui.key("escape"):
                menu.open("pause")
            if ui.key(SAVE):
                session.save(self, ui)
            if ui.key(LOAD):
                session.load(self, ui)
        elif ui.key("p") and menu.screen == "pause":
            menu.open("")
        simulation.paused = bool(menu.screen)
        dt = ui.dt()
        velocity, ahead = (0., 0., 0.), 0
        if not menu.screen:
            player.look(TURN * dt * axis(ui.key_down, TURN_RIGHT, TURN_LEFT), 0.)
            ahead = axis(ui.key_down, FORWARD, BACK)
            if not simulation.ride:
                velocity = player.velocity(ahead, axis(ui.key_down, RIGHT, LEFT), ui.key_down(RUN_KEY))

        body = Body(ui, simulation.rail.lift)
        body.ensure(player.position, simulation.rail.pose())
        if channels.obey(self, ui, body):       # a test script put the walker somewhere: play
            menu.open("")
            simulation.paused = False
        push = 0 if menu.screen else interact(self, ui)
        if simulation.ride:
            # Forward works the wagon towards where the rider looks
            push = ahead if math.cos(player.yaw - simulation.rail.pose()[1]) >= 0 else -ahead
        if self.pushing and not self.refusal:
            # The push carries the walker along: no key but the action is needed
            velocity = simulation.survey.follow(simulation.assembly, player.position)
        if self.carting:
            # The one pushing keeps behind the handle
            x, z, yaw = simulation.rail.freight.cart
            dx = x - 1.15 * math.sin(yaw) - player.position[0]
            dz = z - 1.15 * math.cos(yaw) - player.position[2]
            share = min(3., 2.4 / math.hypot(dx, dz)) if dx or dz else 0.
            velocity = dx * share, 0., dz * share
        body.built(simulation.assembly)
        tipper.follow(ui, WORLD, simulation.rail.freight.tipper)
        simulation.advance(dt, body, velocity, push)

        step = simulation.campaign.next
        self.guided = guide.move(ui, WORLD, step and step.goal, self.guided, dt)
        if simulation.completed:
            simulation.rail.say("done_" + simulation.completed, 600)
            simulation.completed = ""
        tr = translator(ui.lang)
        camera = title.camera(ui.time()) if "title" in (menu.screen, menu.screen in SUBSCREENS and menu.back) else None
        self.view.draw(ui, simulation, self.target, VIEW_HEIGHT, camera, bool(menu.screen), self.building.ghost)
        # Must follow the view: a click in it starts the capture
        moves = ui.capture_mouse(not menu.screen)
        lost = self.captured and moves is None
        self.captured = moves is not None
        self.button = bool(moves) and self.armed and bool(moves[2])
        self.armed = bool(moves) and (self.armed or not moves[2])
        if moves:
            player.look(*menu.settings.look(MOUSE * moves[0], MOUSE * moves[1]))
        if menu.screen:
            self.choose(ui, menu.draw(ui, tr, hud.SHAPE))
        else:
            if lost:                    # Escape or another window took the mouse back
                menu.open("pause")
            hud.overlay(ui, tr, simulation, self.captured, self.target, self.building, self)
        self.sounds.update(ui, self.simulation, self.carting, bool(menu.screen), menu.settings["effects"] / 100,
                           menu.settings["music"] / 100)
        channels.publish(self, ui)

    def choose(self, ui, name):
        """Does what was chosen in the menu."""
        menu = self.menu
        if name:
            self.sounds.click(ui, menu.settings["effects"] / 100)
        if name == "resume":
            menu.open("")
        elif name == "new":
            self.restart(ui)
            menu.open("")
        elif name in ("continue", "load"):
            session.load(self, ui)
            menu.open("")
        elif name == "save":
            session.save(self, ui)
            menu.note = translator(ui.lang)("notice_" + self.status)
        elif name in SUBSCREENS:
            menu.sub(name)
        elif name in CHOICES:
            menu.settings.cycle(ui, name)
        elif name == "back":
            menu.open(menu.back)
        elif name == "title":
            menu.open("title")
            self.asked = False
        elif name == "quit":
            ui.quit()

    def restart(self, ui):
        """A new game from the spawn point."""
        self.simulation = simulation = new_game()
        self.building = building.Building()
        body = Body(ui, simulation.rail.lift)
        body.ensure(SPAWN, simulation.rail.pose())
        body.carry(simulation.rail.pose(), simulation.rail.lift.height)
        body.place(SPAWN)
        self.eye, self.jump, self.target, self.status = None, 0., "", ""
        self.notebook, self.reading, self.refusal = False, None, ""
        self.paper = ""
        self.pushing = None
