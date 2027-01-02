"""Saving and resuming through Evisto."""
from ..physics.body import Body
from ..sim import saving
from ..sim.ride import PARK

SLOT = "brassway.session"   # name of the saves, kept by Evisto beside the presentation
KEPT = 5                # versions of the save that are kept


def exists(ui):
    """Whether there is a saved game to resume."""
    try:
        return ui.load(SLOT) is not None
    except (OSError, ValueError):
        return False


def save(game, ui):
    try:
        game.version = ui.save(SLOT, game.simulation.state(), keep=KEPT)
        game.status = "saved"
    except (OSError, ValueError):       # a presentation never saved, a full or protected disk
        game.status = "save_failed"
    game.simulation.rail.say(game.status)


def load(game, ui):
    """Resumes the newest save and moves the physical body to where it left the walker."""
    try:
        state = ui.load(SLOT)
    except (OSError, ValueError):
        state = {}                      # unreadable: recovered like any state that does not restore
    if state is None:
        game.status = "no_save"
        game.simulation.rail.say(game.status)
        return
    game.status = saving.resume(game.simulation, state)
    simulation = game.simulation
    body = Body(ui, simulation.rail.lift)
    body.ensure(simulation.player.position, simulation.rail.pose())
    body.carry(simulation.rail.pose(), simulation.rail.lift.height)
    body.place(PARK if simulation.ride else simulation.player.position)
    simulation.rail.say(game.status, saving.SHOWN)
    # What was held or shown before the load does not carry over
    game.eye, game.jump, game.target = None, 0., ""
