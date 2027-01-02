"""Action on what the reticle points at."""
from ..sim.aim import CALLS, CONTROLS, aimed

ACT = "e"               # interaction key; the left button does the same while the mouse is captured
LIFT = "f"              # request of the seated rider to the lift


def interact(game, ui):
    """Applies the action to what is aimed at. Returns the push on the wagon, -1, 0 or 1."""
    simulation, player, rail = game.simulation, game.simulation.player, game.simulation.rail
    held = ui.key_down(ACT) or game.button
    pressed = held and not game.acting
    game.acting = held
    asked, game.requesting = ui.key_down(LIFT) and not game.requesting, ui.key_down(LIFT)
    ride = simulation.ride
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
    return rail.push_side(player.position) if held and game.target == "wagon" and not ride else 0
