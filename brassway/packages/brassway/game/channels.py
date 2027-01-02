"""Channels of the bridge test scripts: what they read and the orders they write."""
import math

from ..sim.level import zone
from ..sim.mission import gauge
from . import probing

# Channels read by the bridge test scripts
CHANNELS = {
    "test.game.sim.ticks": "number", "test.game.sim.paused": "switch",
    "test.game.player.x": "number", "test.game.player.y": "number", "test.game.player.z": "number", "test.game.player.yaw": "number",
    "test.game.player.grounded": "switch", "test.game.player.zone": "note",
    "test.s1.switch.position": "note", "test.game.target": "note", "test.game.notice": "note",
    "test.s1.wagon.x": "number", "test.s1.wagon.y": "number", "test.s1.wagon.z": "number", "test.s1.wagon.speed": "number", "test.s1.wagon.braked": "switch",
    "test.s1.lift.floor": "note", "test.s1.lift.state": "note", "test.s1.lift.height": "number", "test.s1.lift.locked": "switch",
    "test.s1.cargo.location": "note",
    "test.s1.winch.parts": "number",
    "test.s1.steam.pressure": "number", "test.s1.steam.running": "switch",
    "test.s1.cart.x": "number", "test.s1.cart.z": "number", "test.s1.nacelle": "note", "test.s1.chocked": "switch", "test.s1.cart.braked": "switch",
    "test.game.player.vehicle": "note", "test.game.player.seat": "note",
    "test.game.camera.x": "number", "test.game.camera.y": "number", "test.game.camera.z": "number",
    "test.game.camera.jump": "number",       # largest move of the eye between two frames since the last placement
    "test.game.menu": "note",
    "test.s1.build.on": "switch", "test.s1.build.part": "note", "test.s1.build.count": "number",
    "test.s1.build.reason": "note",
    "test.s1.gauge.z": "number", "test.s1.gauge.missing": "note", "test.s1.notes": "number",
    "test.s1.mission": "note",
    "test.s1.pushed": "switch",
    "test.game.save.status": "note", "test.game.save.version": "number",     # outcome of the last save or load
}
# Written by test scripts to put the walker somewhere: "x y z yaw pitch", angles in degrees
PLACE = "test.game.player.place"
# Written by test scripts to turn the view without moving, also while riding: "yaw pitch", in degrees
LOOK = "test.game.player.look"
# Written by test scripts to mount the whole winch
FIT = "test.s1.winch.fit"
# Written by test scripts to do without firing the boiler
STEAM = "test.s1.steam.ready"
# The same, to lift a wagon which is neither chocked nor strapped
FREIGHT = "test.s1.freight.ready"


# The same, for the drum locks
LOCKS = "test.s1.locks.open"
# Written by test scripts to face a command, and to push until a goal of probing.GOALS is met
AIM = "test.s1.aim"
PUSH = "test.s1.push"


def register(ui):
    for name, kind in CHANNELS.items():
        ui.register(name, "out", kind=kind)
    ui.register(PLACE, "in", kind="note")
    ui.register(LOOK, "in", kind="note")
    ui.register(FIT, "in", kind="note")
    ui.register(STEAM, "in", kind="note")
    ui.register(FREIGHT, "in", kind="note")
    ui.register(AIM, "in", kind="note")
    ui.register(LOCKS, "in", kind="note")
    ui.register(PUSH, "in", kind="note")


def obey(game, ui, body):
    """Applies each test order once. True if the walker was put somewhere."""
    if ui.shared.get(FIT):
        ui.shared[FIT] = ""
        while game.simulation.rail.lift.winch.fit():
            pass
    if ui.shared.get(STEAM):
        ui.shared[STEAM] = ""
        game.simulation.rail.lift.winch.boiler.required = False
    if ui.shared.get(FREIGHT):
        ui.shared[FREIGHT] = ""
        game.simulation.rail.freight.required = False
    if ui.shared.get(LOCKS):
        ui.shared[LOCKS] = ""
        game.simulation.rail.locks.required = False
    turn = ui.shared.get(LOOK)
    if turn:
        ui.shared[LOOK] = ""
        turn_to(game, *map(float, str(turn).split()))
    order = _wanted(game, ui)
    if not order:
        return False
    x, y, z, yaw, pitch = order
    player = game.simulation.player
    game.simulation.ride = None
    game.eye, game.jump = None, 0.
    body.place((x, y, z))
    player.place((x, y, z))
    turn_to(game, yaw, pitch)
    return True


def _wanted(game, ui):
    """(x, y, z, yaw, pitch) the walker has to be put at on this frame, or None."""
    simulation = game.simulation
    order = ui.shared.get(PLACE)
    if order:
        ui.shared[PLACE] = ""
        return tuple(map(float, str(order).split()))
    name = ui.shared.get(AIM)
    if name:
        ui.shared[AIM] = ""
        return probing.find(simulation, str(name))
    goal = ui.shared.get(PUSH)
    if goal:
        ui.shared[PUSH] = ""
        game.goal = str(goal)
    if not game.goal:
        return None
    way, met = probing.GOALS[game.goal]
    if met(simulation):
        game.goal = ""
        # The cart is let go by the script; the wagon by looking up
        return (*simulation.player.position, math.degrees(simulation.player.yaw), 60.) if way else None
    return probing.behind(simulation, way) if way else None


def turn_to(game, yaw, pitch):
    """Points the view, angles in degrees."""
    player = game.simulation.player
    player.yaw = player.pitch = 0.
    player.look(math.radians(yaw), math.radians(pitch))


def publish(game, ui):
    simulation, player = game.simulation, game.simulation.player
    ui.shared["test.game.sim.ticks"] = simulation.ticks
    ui.shared["test.game.sim.paused"] = simulation.paused
    for name, value in zip("xyz", player.position):
        ui.shared[f"test.game.player.{name}"] = round(value, 2)
    ui.shared["test.game.player.yaw"] = round(player.yaw, 3)
    ui.shared["test.game.player.grounded"] = player.grounded
    ui.shared["test.game.player.zone"] = zone(player.position)
    rail = simulation.rail
    centre = rail.pose()[0]
    ui.shared["test.s1.switch.position"] = rail.switches["points"]
    ui.shared["test.game.target"] = game.target
    ui.shared["test.game.notice"] = rail.notice
    ui.shared["test.s1.wagon.x"] = round(centre[0], 2)
    ui.shared["test.s1.wagon.y"] = round(centre[1], 2)
    ui.shared["test.s1.wagon.z"] = round(centre[2], 2)
    ui.shared["test.s1.wagon.speed"] = round(rail.speed, 2)
    ui.shared["test.s1.wagon.braked"] = rail.braked
    ui.shared["test.s1.lift.floor"] = rail.lift.floor
    ui.shared["test.s1.lift.state"] = rail.lift.status
    ui.shared["test.s1.lift.height"] = round(rail.lift.height, 2)
    ui.shared["test.s1.lift.locked"] = rail.lift.locked
    ui.shared["test.s1.cargo.location"] = rail.cargo
    ui.shared["test.s1.winch.parts"] = len(rail.lift.winch.fitted)
    ui.shared["test.s1.steam.pressure"] = round(rail.lift.winch.boiler.pressure, 2)
    ui.shared["test.s1.steam.running"] = rail.lift.winch.boiler.running
    ui.shared["test.s1.cart.x"], ui.shared["test.s1.cart.z"] = (round(v, 2) for v in rail.freight.cart[:2])
    ui.shared["test.s1.cart.braked"] = rail.freight.braked
    ui.shared["test.s1.nacelle"] = rail.freight.nacelle
    ui.shared["test.s1.chocked"] = rail.freight.chocked
    ui.shared["test.game.menu"] = game.menu.screen
    ui.shared["test.s1.build.on"] = game.building.on
    ui.shared["test.s1.build.part"] = game.building.part
    ui.shared["test.s1.build.count"] = len(simulation.assembly.instances)
    ui.shared["test.s1.gauge.z"] = round(next((i.pose[2] for i in simulation.assembly.instances.values()
                                           if i.part == "chassis"), 0.), 2)
    ui.shared["test.s1.gauge.missing"] = gauge.missing(simulation.assembly)
    ui.shared["test.s1.notes"] = len(simulation.survey.notes)
    ui.shared["test.s1.build.reason"] = game.building.ghost.reason if game.building.ghost else ""
    ui.shared["test.s1.mission"] = simulation.campaign.mission[0]
    ui.shared["test.s1.pushed"] = not game.goal
    ui.shared["test.game.save.status"] = game.status
    ui.shared["test.game.save.version"] = game.version
    ride = simulation.ride
    ui.shared["test.game.player.vehicle"] = "wagon" if ride else ""
    ui.shared["test.game.player.seat"] = ride.phase if ride else ""
    eye = simulation.eye(simulation.alpha)
    if game.eye:
        game.jump = max(game.jump, math.dist(eye, game.eye))
    game.eye = eye
    for name, value in zip("xyz", eye):
        ui.shared[f"test.game.camera.{name}"] = round(value, 3)
    ui.shared["test.game.camera.jump"] = round(game.jump, 3)
