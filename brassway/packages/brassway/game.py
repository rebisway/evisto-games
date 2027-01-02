"""One frame of the game: player commands, simulation steps, then what is shown."""
import math

from . import hud, saving
from .aim import CALLS, CONTROLS, aimed
from .level import zone
from .player import BACK, FORWARD, KEYS, LEFT, RIGHT, RUN_KEY, TURN_LEFT, TURN_RIGHT, axis
from .ride import PARK
from .simulation import Simulation
from .texts import translator
from .view import View
from .world import Body

MOUSE = 2.2             # radians for a mouse move as wide as the view
TURN = 1.9              # radians per second with the keys
ACT = "e"               # interaction key; the left button does the same while the mouse is captured
LIFT = "f"              # request of the seated rider to the lift
SAVE, LOAD = "k", "l"   # F5 and F6 are reserved by Evisto
SLOT = "brassway.session"   # name of the saves, kept by Evisto beside the presentation
KEPT = 5                # versions of the save that are kept
VIEW_HEIGHT = 655       # height units of scene3d, what the widget leaves under the top line

# Channels read by the bridge test scripts
CHANNELS = {
    "test.sim.ticks": "number", "test.sim.paused": "switch",
    "test.player.x": "number", "test.player.y": "number", "test.player.z": "number", "test.player.yaw": "number",
    "test.player.grounded": "switch", "test.player.zone": "note",
    "test.switch.position": "note", "test.target": "note", "test.notice": "note",
    "test.wagon.x": "number", "test.wagon.y": "number", "test.wagon.z": "number", "test.wagon.speed": "number", "test.wagon.braked": "switch",
    "test.lift.floor": "note", "test.lift.state": "note", "test.lift.height": "number", "test.lift.locked": "switch",
    "test.cargo.location": "note",
    "test.player.vehicle": "note", "test.player.seat": "note",
    "test.camera.x": "number", "test.camera.y": "number", "test.camera.z": "number",
    "test.camera.jump": "number",       # largest move of the eye between two frames since the last placement
    "test.save.status": "note", "test.save.version": "number",     # outcome of the last save or load
}
# Written by test scripts to put the walker somewhere: "x y z yaw pitch", angles in degrees
PLACE = "test.player.place"
# Written by test scripts to turn the view without moving, also while riding: "yaw pitch", in degrees
LOOK = "test.player.look"


def register(ui):
    for name, kind in CHANNELS.items():
        ui.register(name, "out", kind=kind)
    ui.register(PLACE, "in", kind="note")
    ui.register(LOOK, "in", kind="note")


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
            self.save(ui)
        if ui.key(LOAD):
            self.load(ui)
        dt = ui.dt()
        if not simulation.paused:
            player.look(TURN * dt * axis(ui.key_down, TURN_RIGHT, TURN_LEFT), 0.)
        ahead = axis(ui.key_down, FORWARD, BACK)
        velocity = (0., 0., 0.)
        if not simulation.ride:
            velocity = player.velocity(ahead, axis(ui.key_down, RIGHT, LEFT), ui.key_down(RUN_KEY))

        body = Body(ui, simulation.rail.lift)
        body.ensure(player.position, simulation.rail.pose())
        self.obey(ui, body)
        push = self.interact(ui)
        if simulation.ride:
            # Forward works the wagon towards where the rider looks
            push = ahead if math.cos(player.yaw - simulation.rail.pose()[1]) >= 0 else -ahead
        simulation.advance(dt, body, velocity, push)

        tr = translator(ui.lang)
        clicked = hud.bar(ui, tr, simulation)
        if clicked == "pause":
            simulation.paused = not simulation.paused
        elif clicked == "save":
            self.save(ui)
        elif clicked == "load":
            self.load(ui)
        self.view.draw(ui, simulation, self.target, VIEW_HEIGHT)
        # Must follow the view: a click in it starts the capture
        moves = ui.capture_mouse(not simulation.paused)
        self.captured = moves is not None
        self.button = bool(moves) and self.armed and bool(moves[2])
        self.armed = bool(moves) and (self.armed or not moves[2])
        if moves:
            player.look(MOUSE * moves[0], MOUSE * moves[1])
        hud.overlay(ui, tr, simulation, self.captured, self.target)
        self.publish(ui)

    def save(self, ui):
        try:
            self.version = ui.save(SLOT, self.simulation.state(), keep=KEPT)
            self.status = "saved"
        except (OSError, ValueError):       # a presentation never saved, a full or protected disk
            self.status = "save_failed"
        self.simulation.rail.say(self.status)

    def load(self, ui):
        """Resumes the newest save and moves the physical body to where it left the walker."""
        try:
            state = ui.load(SLOT)
        except (OSError, ValueError):
            state = {}                      # unreadable: recovered like any state that does not restore
        if state is None:
            self.status = "no_save"
            self.simulation.rail.say(self.status)
            return
        self.status = saving.resume(self.simulation, state)
        simulation = self.simulation
        body = Body(ui, simulation.rail.lift)
        body.ensure(simulation.player.position, simulation.rail.pose())
        body.carry(simulation.rail.pose(), simulation.rail.lift.height)
        body.place(PARK if simulation.ride else simulation.player.position)
        simulation.rail.say(self.status, saving.SHOWN)
        # What was held or shown before the load does not carry over
        self.eye, self.jump, self.target = None, 0., ""

    def interact(self, ui):
        """Applies the action to what is aimed at. Returns the push on the wagon, -1, 0 or 1."""
        simulation, player, rail = self.simulation, self.simulation.player, self.simulation.rail
        held = ui.key_down(ACT) or self.button
        pressed = held and not self.acting
        self.acting = held
        asked, self.requesting = ui.key_down(LIFT) and not self.requesting, ui.key_down(LIFT)
        ride = simulation.ride
        # Nothing is aimed at while getting on or off
        busy = simulation.paused or (ride and not ride.seated)
        self.target = "" if busy else aimed(simulation.eye(), simulation.target(), rail, bool(ride))
        if asked and ride and not busy:
            simulation.request_lift()
        if pressed and ride and not busy and not self.target:
            simulation.leave()
        elif pressed and self.target == "step":
            simulation.board(simulation.alpha)
        elif pressed and self.target == "lever":
            rail.throw()
        elif pressed and self.target == "brake":
            rail.toggle_brake()
        elif pressed and (self.target in CONTROLS or self.target in CALLS):
            simulation.operate(self.target)
        return rail.push_side(player.position) if held and self.target == "wagon" and not ride else 0

    def obey(self, ui, body):
        """Applies each test order once."""
        turn = ui.shared.get(LOOK)
        if turn:
            ui.shared[LOOK] = ""
            self.turn_to(*map(float, str(turn).split()))
        order = ui.shared.get(PLACE)
        if not order:
            return
        ui.shared[PLACE] = ""
        x, y, z, yaw, pitch = map(float, str(order).split())
        player = self.simulation.player
        self.simulation.ride = None
        self.eye, self.jump = None, 0.
        body.place((x, y, z))
        player.place((x, y, z))
        self.turn_to(yaw, pitch)

    def turn_to(self, yaw, pitch):
        """Points the view, angles in degrees."""
        player = self.simulation.player
        player.yaw = player.pitch = 0.
        player.look(math.radians(yaw), math.radians(pitch))

    def publish(self, ui):
        simulation, player = self.simulation, self.simulation.player
        ui.shared["test.sim.ticks"] = simulation.ticks
        ui.shared["test.sim.paused"] = simulation.paused
        for name, value in zip("xyz", player.position):
            ui.shared[f"test.player.{name}"] = round(value, 2)
        ui.shared["test.player.yaw"] = round(player.yaw, 3)
        ui.shared["test.player.grounded"] = player.grounded
        ui.shared["test.player.zone"] = zone(player.position)
        rail = simulation.rail
        centre = rail.pose()[0]
        ui.shared["test.switch.position"] = rail.switches["points"]
        ui.shared["test.target"] = self.target
        ui.shared["test.notice"] = rail.notice
        ui.shared["test.wagon.x"] = round(centre[0], 2)
        ui.shared["test.wagon.y"] = round(centre[1], 2)
        ui.shared["test.wagon.z"] = round(centre[2], 2)
        ui.shared["test.wagon.speed"] = round(rail.speed, 2)
        ui.shared["test.wagon.braked"] = rail.braked
        ui.shared["test.lift.floor"] = rail.lift.floor
        ui.shared["test.lift.state"] = rail.lift.status
        ui.shared["test.lift.height"] = round(rail.lift.height, 2)
        ui.shared["test.lift.locked"] = rail.lift.locked
        ui.shared["test.cargo.location"] = rail.cargo
        ui.shared["test.save.status"] = self.status
        ui.shared["test.save.version"] = self.version
        ride = simulation.ride
        ui.shared["test.player.vehicle"] = "wagon" if ride else ""
        ui.shared["test.player.seat"] = ride.phase if ride else ""
        eye = simulation.eye(simulation.alpha)
        if self.eye:
            self.jump = max(self.jump, math.dist(eye, self.eye))
        self.eye = eye
        for name, value in zip("xyz", eye):
            ui.shared[f"test.camera.{name}"] = round(value, 3)
        ui.shared["test.camera.jump"] = round(self.jump, 3)
