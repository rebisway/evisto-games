"""Channels of the bridge test scripts: what they read and the orders they write."""
import math

from ..sim.level import zone
from ..sim.mission import gauge

# Channels read by the bridge test scripts
CHANNELS = {
    "test.sim.ticks": "number", "test.sim.paused": "switch",
    "test.player.x": "number", "test.player.y": "number", "test.player.z": "number", "test.player.yaw": "number",
    "test.player.grounded": "switch", "test.player.zone": "note",
    "test.switch.position": "note", "test.target": "note", "test.notice": "note",
    "test.wagon.x": "number", "test.wagon.y": "number", "test.wagon.z": "number", "test.wagon.speed": "number", "test.wagon.braked": "switch",
    "test.lift.floor": "note", "test.lift.state": "note", "test.lift.height": "number", "test.lift.locked": "switch",
    "test.cargo.location": "note",
    "test.winch.parts": "number",
    "test.steam.pressure": "number", "test.steam.running": "switch",
    "test.cart.x": "number", "test.cart.z": "number", "test.nacelle": "note", "test.chocked": "switch", "test.cart.braked": "switch",
    "test.player.vehicle": "note", "test.player.seat": "note",
    "test.camera.x": "number", "test.camera.y": "number", "test.camera.z": "number",
    "test.camera.jump": "number",       # largest move of the eye between two frames since the last placement
    "test.menu": "note",
    "test.build.on": "switch", "test.build.part": "note", "test.build.count": "number",
    "test.build.reason": "note",
    "test.gauge.z": "number", "test.gauge.missing": "note", "test.notes": "number",
    "test.mission": "note",
    "test.save.status": "note", "test.save.version": "number",     # outcome of the last save or load
}
# Written by test scripts to put the walker somewhere: "x y z yaw pitch", angles in degrees
PLACE = "test.player.place"
# Written by test scripts to turn the view without moving, also while riding: "yaw pitch", in degrees
LOOK = "test.player.look"
# Written by test scripts to mount the whole winch
FIT = "test.winch.fit"
# Written by test scripts to do without firing the boiler
STEAM = "test.steam.ready"
# The same, to lift a wagon which is neither chocked nor strapped
FREIGHT = "test.freight.ready"


def register(ui):
    for name, kind in CHANNELS.items():
        ui.register(name, "out", kind=kind)
    ui.register(PLACE, "in", kind="note")
    ui.register(LOOK, "in", kind="note")
    ui.register(FIT, "in", kind="note")
    ui.register(STEAM, "in", kind="note")
    ui.register(FREIGHT, "in", kind="note")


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
    turn = ui.shared.get(LOOK)
    if turn:
        ui.shared[LOOK] = ""
        turn_to(game, *map(float, str(turn).split()))
    order = ui.shared.get(PLACE)
    if not order:
        return False
    ui.shared[PLACE] = ""
    x, y, z, yaw, pitch = map(float, str(order).split())
    player = game.simulation.player
    game.simulation.ride = None
    game.eye, game.jump = None, 0.
    body.place((x, y, z))
    player.place((x, y, z))
    turn_to(game, yaw, pitch)
    return True


def turn_to(game, yaw, pitch):
    """Points the view, angles in degrees."""
    player = game.simulation.player
    player.yaw = player.pitch = 0.
    player.look(math.radians(yaw), math.radians(pitch))


def publish(game, ui):
    simulation, player = game.simulation, game.simulation.player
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
    ui.shared["test.target"] = game.target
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
    ui.shared["test.winch.parts"] = len(rail.lift.winch.fitted)
    ui.shared["test.steam.pressure"] = round(rail.lift.winch.boiler.pressure, 2)
    ui.shared["test.steam.running"] = rail.lift.winch.boiler.running
    ui.shared["test.cart.x"], ui.shared["test.cart.z"] = (round(v, 2) for v in rail.freight.cart[:2])
    ui.shared["test.cart.braked"] = rail.freight.braked
    ui.shared["test.nacelle"] = rail.freight.nacelle
    ui.shared["test.chocked"] = rail.freight.chocked
    ui.shared["test.menu"] = game.menu.screen
    ui.shared["test.build.on"] = game.building.on
    ui.shared["test.build.part"] = game.building.part
    ui.shared["test.build.count"] = len(simulation.assembly.instances)
    ui.shared["test.gauge.z"] = round(next((i.pose[2] for i in simulation.assembly.instances.values()
                                           if i.part == "chassis"), 0.), 2)
    ui.shared["test.gauge.missing"] = gauge.missing(simulation.assembly)
    ui.shared["test.notes"] = len(simulation.survey.notes)
    ui.shared["test.build.reason"] = game.building.ghost.reason if game.building.ghost else ""
    ui.shared["test.mission"] = simulation.campaign.mission[0]
    ui.shared["test.save.status"] = game.status
    ui.shared["test.save.version"] = game.version
    ride = simulation.ride
    ui.shared["test.player.vehicle"] = "wagon" if ride else ""
    ui.shared["test.player.seat"] = ride.phase if ride else ""
    eye = simulation.eye(simulation.alpha)
    if game.eye:
        game.jump = max(game.jump, math.dist(eye, game.eye))
    game.eye = eye
    for name, value in zip("xyz", eye):
        ui.shared[f"test.camera.{name}"] = round(value, 3)
    ui.shared["test.camera.jump"] = round(game.jump, 3)
