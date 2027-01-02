"""Getting on the wagon, riding it and getting off, with the eye checked between successive frames."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages"), str(Path(__file__).parent)]

from brassway.sim.aim import CONTROLS, aimed
from brassway.sim.clock import STEP
from brassway.sim.level import EYE, HEIGHT, LANDING
from brassway.sim.rail import Rail
from brassway.sim.ride import DURATION, SEAT
from brassway.sim.simulation import Simulation
from brassway.sim.track import Location
from fakes import Body

FRAMES = (STEP * 0.4, STEP * 1.3, STEP, STEP * 2.6, STEP * 0.7)    # uneven frame lengths, in turn
BESIDE = (-1.05, HEIGHT / 2, 4.8)       # a walker next to the wagon at its start
# Bound of the move of the eye per second: the fastest part of getting on or off
FASTEST = 5.


class Session:
    """Plays frames of uneven length and checks the eye shown on each of them against the previous one."""

    def __init__(self, test, start=None, walker=BESIDE):
        self.test, self.simulation = test, Simulation()
        if start:
            self.simulation.rail = Rail(start=start)
        self.body = Body(walker)
        self.simulation.player.place(walker)
        self.frames, self.eye, self.worst = 0, self.simulation.eye(0.), 0.

    @property
    def rail(self):
        return self.simulation.rail

    def frame(self, push=0):
        dt = FRAMES[self.frames % len(FRAMES)]
        self.frames += 1
        self.simulation.advance(dt, self.body, push=push)
        self.check(dt)

    def check(self, dt=STEP):
        """The eye after a command or a frame of `dt` seconds."""
        eye = self.simulation.eye(self.simulation.alpha)
        move = math.dist(eye, self.eye)
        self.worst = max(self.worst, move)
        # A frame shows at most one step more than its length, because of the interpolation
        self.test.assertLessEqual(move, FASTEST * (dt + STEP), f"jump of {move:.3f} m at frame {self.frames}")
        self.eye = eye

    def play(self, seconds, push=0):
        for _ in range(round(seconds / STEP)):
            self.frame(push)

    def until(self, done, push=0, seconds=60.):
        for _ in range(round(seconds / STEP)):
            if done():
                return
            self.frame(push)
        self.test.fail("never happened")

    def command(self, name):
        result = getattr(self.simulation, name)(*([self.simulation.alpha] if name == "board" else []))
        before = self.eye
        self.check(0.)
        self.test.assertLess(math.dist(before, self.eye), 0.02, name)       # a command alone never moves the eye
        return result


class RideTest(unittest.TestCase):
    def test_round_trip_to_the_landing_without_a_jump(self):
        session = Session(self)
        simulation, rail, player = session.simulation, session.rail, session.simulation.player
        self.assertTrue(session.command("board"))
        session.until(lambda: simulation.ride.seated)
        self.assertEqual(SEAT, simulation.ride.eye())
        rail.toggle_brake()
        session.until(lambda: rail.notice == "bay_end" and not rail.speed, push=1)
        self.assertTrue(rail.aboard)
        rail.toggle_brake()

        self.assertEqual("up", simulation.lift_action())
        self.assertTrue(session.command("request_lift"))
        session.until(lambda: not rail.lift.motion)
        self.assertEqual("lock", simulation.lift_action())
        self.assertTrue(session.command("request_lift"))
        rail.toggle_brake()
        session.until(lambda: rail.notice == "buffer", push=1)
        self.assertEqual("high", rail.cargo)
        rail.toggle_brake()
        session.play(0.2)
        self.assertTrue(session.command("leave"))
        session.until(lambda: simulation.ride is None)
        self.assertAlmostEqual(LANDING + HEIGHT / 2, player.position[1])
        self.assertAlmostEqual(LANDING + HEIGHT / 2 + EYE, session.eye[1])

        # Back on board at the landing, down and off in the street
        self.assertTrue(session.command("board"))
        session.until(lambda: simulation.ride.seated)
        rail.toggle_brake()
        session.until(lambda: rail.aboard and rail.front.s < 2.5, push=-1)
        rail.toggle_brake()
        session.play(1.)
        self.assertEqual("down", simulation.lift_action())
        self.assertTrue(session.command("request_lift"))
        session.until(lambda: not rail.lift.motion)
        self.assertTrue(session.command("request_lift"))
        rail.toggle_brake()
        session.until(lambda: rail.cargo == "low", push=-1)
        rail.toggle_brake()
        session.play(0.5)
        self.assertTrue(session.command("leave"))
        session.until(lambda: simulation.ride is None)
        self.assertAlmostEqual(HEIGHT / 2, player.position[1])
        self.assertLess(session.worst, 0.5)

    def test_eye_stays_on_the_seat(self):
        session = Session(self)
        simulation, rail = session.simulation, session.rail
        rail.switches["points"] = "branch"
        session.command("board")
        session.until(lambda: simulation.ride.seated)
        rail.toggle_brake()
        yaw, heading = simulation.player.yaw, rail.pose()[1]
        for _ in range(900):                        # up to the factory buffer, through the curve
            session.frame(push=1)
            alpha = simulation.alpha
            for a, b in zip(SEAT, rail.to_wagon(simulation.eye(alpha), alpha)):
                self.assertAlmostEqual(a, b, 9)
        self.assertEqual("buffer", rail.notice)
        turned = rail.pose()[1] - heading
        self.assertGreater(turned, 1.)              # the view turned with the wagon
        self.assertAlmostEqual(0., math.remainder(simulation.player.yaw - yaw - turned, math.tau), 9)

    def test_boarding_starts_from_the_eye_of_the_walker(self):
        session = Session(self)
        before = session.simulation.eye()
        session.command("board")
        for a, b in zip(before, session.simulation.eye(0.)):
            self.assertAlmostEqual(a, b, 9)
        session.play(DURATION / 2)
        self.assertEqual("in", session.simulation.ride.phase)
        self.assertFalse(session.command("leave"))

    def test_no_boarding_of_a_fast_wagon(self):
        session = Session(self)
        session.rail.speed = 1.
        self.assertFalse(session.command("board"))
        self.assertEqual("ride_fast", session.rail.notice)

    def test_exit_needs_a_compatible_stop(self):
        session = Session(self, Location("deck", 2.), (-1.05, HEIGHT / 2, 30.))
        simulation, rail = session.simulation, session.rail
        session.command("board")
        session.until(lambda: simulation.ride.seated)
        rail.speed = 0.5
        self.assertFalse(simulation.leave())
        self.assertEqual("ride_rolling", rail.notice)
        rail.speed = 0.
        session.command("request_lift")
        session.play(2.)
        self.assertFalse(simulation.leave())
        self.assertEqual("ride_lift", rail.notice)
        self.assertEqual("stop", simulation.lift_action())
        session.command("request_lift")
        session.play(0.2)
        self.assertFalse(simulation.leave())
        self.assertEqual("ride_between", rail.notice)
        self.assertEqual("between", rail.lift.floor)
        self.assertEqual("back", simulation.lift_action())
        self.assertTrue(session.command("request_lift"))
        session.until(lambda: not rail.lift.motion)
        self.assertEqual("low", rail.lift.floor)        # the landing it had left
        self.assertTrue(session.command("leave"))

    def test_back_goes_to_the_high_landing_left_last(self):
        simulation = Simulation()
        simulation.rail = Rail(start=Location("deck", 2.))
        lift = simulation.rail.lift
        lift.height = lift.previous = LANDING
        simulation.operate("lock")
        simulation.operate("down")
        for _ in range(60):
            lift.step(STEP)
        simulation.operate("down")                      # stops it
        self.assertEqual("back", simulation.lift_action())
        simulation.request_lift()
        self.assertEqual(1, lift.motion)

    def test_lift_request_off_the_platform(self):
        simulation = Simulation()
        self.assertFalse(simulation.request_lift())
        self.assertEqual("ride_off_lift", simulation.rail.notice)

    def test_brake_and_lift_handles_are_reached_from_the_seat(self):
        rail = Rail(start=Location("deck", 2.))
        eye = rail.to_world(SEAT)
        for name, point in [("brake", rail.to_world((-0.4, 0.9, -0.72))),
                            *((n, tuple((a + b) / 2 for a, b in zip(*box))) for n, box in CONTROLS.items())]:
            length = math.dist(eye, point)
            target = tuple(e + (p - e) / length for e, p in zip(eye, point))
            self.assertEqual(name, aimed(eye, target, rail, True), name)

    def test_restore_while_riding(self):
        session = Session(self)
        session.command("board")
        session.play(0.3)
        other = Simulation()
        other.restore(json.loads(json.dumps(session.simulation.state())))
        self.assertEqual(session.simulation.ride.state(), other.ride.state())
        for a, b in zip(session.simulation.eye(), other.eye()):
            self.assertAlmostEqual(a, b, 9)


if __name__ == "__main__":
    unittest.main()
