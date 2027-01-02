"""Saving and resuming: exact in transit, else back to the last safe landing."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages"), str(Path(__file__).parent)]

from brassway.sim import saving
from brassway.sim.clock import STEP
from brassway.sim.level import HEIGHT, LANDING, SPAWN
from brassway.sim.rail import Rail
from brassway.sim.simulation import Simulation
from brassway.sim.track import Location
from fakes import Body, Ui

ON_DECK = Location("deck", 2.)


def transit(seconds=2.):
    """A seated rider on the platform going up with the wagon."""
    simulation = Simulation()
    simulation.rail = Rail(start=ON_DECK)
    assert simulation.board()
    run(simulation, 1.)
    assert simulation.request_lift()        # releases the lock and starts
    run(simulation, seconds)
    return simulation


def run(simulation, seconds, body=None):
    body = body or Body(simulation.player.position)
    for _ in range(round(seconds / STEP)):
        simulation.advance(STEP, body)


def saved(simulation):
    return json.loads(json.dumps(simulation.state()))


class SavingTest(unittest.TestCase):
    def test_resume_in_transit(self):
        simulation = transit()
        other = Simulation()
        self.assertEqual("loaded", saving.resume(other, saved(simulation)))
        self.assertEqual(simulation.eye(), other.eye())
        self.assertEqual(("up", "lift", True), (other.rail.lift.status, other.rail.cargo, other.ride.seated))
        for each in (simulation, other):
            run(each, 6.)
        self.assertEqual(saved(simulation), saved(other))
        self.assertEqual("high", other.rail.lift.floor)

    def test_resume_on_foot_on_the_moving_platform(self):
        simulation = Simulation()
        simulation.player.place((1., HEIGHT / 2, 30.))
        self.assertTrue(simulation.operate("lock"))
        self.assertTrue(simulation.operate("up"))
        run(simulation, 2.)
        other, body = Simulation(), Body()
        self.assertEqual("loaded", saving.resume(other, saved(simulation)))
        body.place(other.player.position)
        run(other, 6., body)
        self.assertAlmostEqual(LANDING + HEIGHT / 2, other.player.position[1])

    def test_damaged_save_returns_the_wagon_to_the_last_landing(self):
        state = saved(transit())
        state["rail"]["axles"][0][1] = 99.
        other = Simulation()
        self.assertEqual("recovered_low", saving.resume(other, state))
        lift = other.rail.lift
        self.assertEqual((0., True, 0, "lift", True), (lift.height, lift.locked, lift.motion, other.rail.cargo,
                                                       other.rail.aboard))
        self.assertTrue(other.ride.seated)
        self.assertTrue(other.rail.braked)
        self.assertEqual("loaded", saving.resume(Simulation(), saved(other)))      # the recovered state is sound

    def test_unknown_schema_keeps_the_high_landing(self):
        simulation = transit(8.)
        state = {**saved(simulation), "schema": 99, "ride": None}
        state["player"]["position"] = [1., LANDING + HEIGHT / 2, 30.]
        other = Simulation()
        self.assertEqual("recovered_high", saving.resume(other, state))
        self.assertEqual(("high", "lift"), (other.rail.lift.floor, other.rail.cargo))
        self.assertEqual((1., LANDING + HEIGHT / 2, 30.), other.player.position)

    def test_nothing_readable(self):
        for state in ({}, [], "text", {"schema": 1, "rail": None}, {"schema": 1, "player": {"position": [math.nan] * 3}}):
            other = Simulation()
            self.assertEqual("recovered_low", saving.resume(other, state), state)
            self.assertEqual((SPAWN, "low", None), (other.player.position, other.rail.cargo, other.ride))

    def test_migration(self):
        simulation = Simulation()
        old = {**saved(simulation), "schema": 0}
        saving.MIGRATIONS[0] = lambda state: {**state, "schema": 1}
        self.addCleanup(saving.MIGRATIONS.clear)
        self.assertEqual("loaded", saving.resume(Simulation(), old))


class GameSaveTest(unittest.TestCase):
    def test_keys(self):
        from brassway.game import Game, register
        ui, game = Ui("fr-fr"), Game()
        register(ui)
        game.menu.open("")

        def press(key):
            ui.pressed = key
            game.draw(ui)
            ui.pressed = ""

        press("l")
        self.assertEqual("no_save", ui.shared["test.game.save.status"])
        ui.shared["test.game.player.place"] = "4.5 0.9 22 90 0"
        game.draw(ui)
        press("k")
        self.assertEqual(("saved", 1), (ui.shared["test.game.save.status"], ui.shared["test.game.save.version"]))
        ui.shared["test.game.player.place"] = "0 0.9 2 0 0"
        game.draw(ui)
        press("l")
        self.assertEqual("loaded", ui.shared["test.game.save.status"])
        self.assertEqual((4.5, 22.), (ui.shared["test.game.player.x"], ui.shared["test.game.player.z"]))
        self.assertEqual((4.5, 0.9, 22.), ui.body.position)


if __name__ == "__main__":
    unittest.main()
