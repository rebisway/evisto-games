"""Action on what the reticle points at."""
import math

from ..physics import cart
from ..physics.body import WORLD
from ..sim.aim import CALLS, CONTROLS, REACH, aimed, ray_box
from ..sim.clock import STEP
from ..sim.documents import NEAR, PAPERS
from .building import LESS, MORE, REMOVE, TURN

ACT = "e"               # interaction key; the left button does the same while the mouse is captured
LIFT = "f"              # request of the seated rider to the lift
NOTEBOOK = "c"
SHOE = LIFT             # the same key sets the brake of the hand cart, on foot
HANDS = 3.              # metres from a pushed part within which the push goes on
ZOOM = 1.8              # closest look at a paper
PULL = 2.1              # radians between look and cart beyond which it is pulled


def interact(game, ui):
    """Applies the action to what is aimed at. Returns the push on the wagon, -1, 0 or 1."""
    simulation, player, rail = game.simulation, game.simulation.player, game.simulation.rail
    held = ui.key_down(ACT) or game.button
    pressed = held and not game.acting
    game.acting = held
    asked, game.requesting = ui.key_down(LIFT) and not game.requesting, ui.key_down(LIFT)
    ride = simulation.ride
    if not held:
        game.pushing = None
    noting = ui.key_down(NOTEBOOK)
    game.notebook ^= noting and not game.noting
    game.noting, game.reading = noting, None
    if not simulation.paused and game.building.update(game, ui, pressed):
        game.target = ""        # the action places parts, levers and handles are left alone
        return 0
    # Nothing is aimed at while getting on or off
    busy = simulation.paused or (ride and not ride.seated)
    game.target = "" if busy else aimed(simulation.eye(), simulation.target(), rail, bool(ride))
    if game.paper:
        x, _, z = PAPERS[game.paper].at
        if math.hypot(player.position[0] - x, player.position[2] - z) > NEAR:
            game.paper = ""
    if game.paper:
        # The wheel brings a paper closer, as do the keys which adjust a part
        steps = ui.wheel() + ui.key_down(MORE) * 0.25 - ui.key_down(LESS) * 0.25
        game.zoom = min(ZOOM, max(1., game.zoom + 0.2 * steps))
    else:
        game.zoom = 1.
    if asked and ride and not busy:
        simulation.request_lift()
    if pressed and ride and not busy and not game.target:
        simulation.leave()
    elif pressed and game.target.startswith("drum_"):
        _, name, drum = game.target.split("_")
        rail.locks.turn(name, int(drum))
        rail.notice = ""
    elif pressed and game.target.startswith("paper_"):
        name = game.target[len("paper_"):]
        game.paper = "" if game.paper == name else name
        simulation.campaign.read.add(name)
    elif pressed and game.target == "step":
        simulation.board(simulation.alpha)
    elif pressed and game.target == "winch":
        tend(game, "fit")
    elif pressed and game.target == "chock":
        if rail.speed:
            rail.say("ride_rolling")
        else:
            rail.freight.chocked = not rail.freight.chocked
    elif pressed and game.target == "nacelle":
        why = rail.freight.handle_nacelle(rail.pose()[0], rail.speed, rail.cargo)
        rail.say(why) if why else None
    elif pressed and game.target == "tipper":
        rail.freight.tipper.start()
    elif pressed and game.target == "boiler":
        if not rail.lift.winch.boiler.shovel():
            rail.say("firebox_full")
    elif pressed and game.target == "lever":
        rail.throw()
    elif pressed and game.target == "brake":
        rail.toggle_brake()
    elif pressed and (game.target in CONTROLS or game.target in CALLS):
        simulation.operate(game.target)
    keys = {name for name, key in (("remove", REMOVE), ("falls", TURN), ("more", MORE), ("less", LESS))
            if ui.key_down(key)}
    for name in keys - game.winching if game.target == "winch" else ():
        tend(game, name)
    game.winching = keys
    tie = strapping(game, ui)
    if game.target == "boiler" and tie:
        rail.lift.winch.boiler.open = not rail.lift.winch.boiler.open
    if game.target == "nacelle" and tie:
        why = rail.freight.strap()
        rail.say(why) if why else None
    if not game.target and not ride and not busy:
        push_gauge(game, ui, held)
    if not simulation.paused:
        work_cart(game, ui, held, tie)
    return rail.push_side(player.position) if held and game.target == "wagon" and not ride else 0


def tend(game, order):
    """Work on the winch, refused while the platform moves."""
    rail = game.simulation.rail
    lift = rail.lift
    if not rail.locks.open("winch"):
        rail.say("latched")
        return
    if lift.motion:
        rail.say("winch_moving")
        return
    rail.notice = ""
    if order == "fit":
        lift.winch.fit()
    elif order == "remove":
        lift.winch.remove()
    elif order == "falls":
        lift.winch.change_falls()
    else:
        lift.winch.change_ratio(1 if order == "more" else -1)


def strapping(game, ui):
    """The strap key, once per press."""
    down = ui.key_down(TURN)
    pressed, game.strapping = down and not game.strapping, down
    return ("falls",) if pressed else ()


def work_cart(game, ui, held, tie):
    """The hand cart: holding the action pushes it where one looks, the strap key ties or frees its crate."""
    simulation, freight = game.simulation, game.simulation.rail.freight
    player, (x, z, yaw) = simulation.player, freight.cart
    eye = simulation.eye()
    way = tuple(t - e for e, t in zip(eye, simulation.target()))
    # A box about the cart and its crate
    seen = not game.target and not simulation.ride and ray_box((eye[0] - x, eye[1], eye[2] - z), way,
                                                                (-0.6, 0., -0.75), (0.6, 1.1, 0.75))
    seen = seen is not None and seen is not False and seen <= REACH
    if seen:
        game.target = "cart"
    down = ui.key_down(SHOE)
    if down and not game.shoeing and seen:
        freight.braked = not freight.braked
    game.shoeing = down
    if seen and held and freight.braked:
        simulation.rail.say("cart_braked")
    game.carting = not freight.braked and held and (seen or game.carting) and math.hypot(player.position[0] - x, player.position[2] - z) < HANDS
    # Looking back from its nose pulls it: too little room near the buffer to turn it round
    error = math.remainder(player.yaw - yaw, math.tau)
    way = 1.
    if abs(error) > PULL:
        way, error = -1., math.remainder(error - math.pi, math.tau)
    turn = way * max(-1., min(1., error * 1.5))
    cart.follow(ui, WORLD, freight, way * cart.GAS if game.carting else 0., turn if game.carting else 0.)
    if tie and seen:
        freight.tied = not freight.tied
        if freight.tied and freight.crate and math.dist((freight.crate[0], freight.crate[2]), (x, z)) > 0.5:
            freight.tied = False
            simulation.rail.say("crate_away")


def push_gauge(game, ui, held):
    """The gauge under the reticle: its reading is shown, and holding the action pushes it. A push under
    way goes on while the action is held near the gauge, wherever one looks."""
    simulation = game.simulation
    assembly, eye = simulation.assembly, simulation.eye()
    way = tuple(t - e for e, t in zip(eye, simulation.target()))
    ident = assembly.aimed(eye, way)
    if ident is None and held and game.pushing in assembly.instances:
        x, _, z, _ = assembly.instances[game.pushing].pose
        if math.hypot(eye[0] - x, eye[2] - z) < HANDS:
            ident = game.pushing
    game.pushing = ident if held else None
    if ident is None:
        return
    game.target, game.reading = "gauge", ident
    if held:
        # As many steps of the pace as the frame lasted, and no more than the simulation runs
        game.refusal = simulation.survey.push(assembly, simulation.player.position, min(ui.dt(), 5 * STEP))
    else:
        game.refusal = ""
