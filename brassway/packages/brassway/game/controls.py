"""Action on what the reticle points at."""
import math

from ..sim.aim import CALLS, CONTROLS, aimed
from ..sim.clock import STEP

ACT = "e"               # interaction key; the left button does the same while the mouse is captured
LIFT = "f"              # request of the seated rider to the lift
NOTEBOOK = "c"
HANDS = 3.              # metres from a pushed part within which the push goes on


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
    if asked and ride and not busy:
        simulation.request_lift()
    if pressed and ride and not busy and not game.target:
        simulation.leave()
    elif pressed and game.target == "step":
        simulation.board(simulation.alpha)
    elif pressed and game.target == "lever":
        rail.throw()
    elif pressed and game.target == "brake":
        rail.toggle_brake()
    elif pressed and (game.target in CONTROLS or game.target in CALLS):
        simulation.operate(game.target)
    if not game.target and not ride and not busy:
        push_gauge(game, ui, held)
    return rail.push_side(player.position) if held and game.target == "wagon" and not ride else 0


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
