"""State machine of the goods lift and transfer of the wagon between the rails and the platform."""
from pathlib import Path
import json
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages"), str(Path(__file__).parent)]

from brassway.sim.aim import CALLS, CONTROLS, aimed
from brassway.sim.clock import STEP
from brassway.sim.level import BOXES, HEIGHT, LANDING, LIFT_BAY
from brassway.sim.lift import GATES, SPEED, Lift
from brassway.sim.rail import MARGIN, WHEELBASE, Rail
from brassway.sim.simulation import Simulation
from brassway.texts import TEXTS
from brassway.sim.track import Location
from brassway.physics.platform import platform
from fakes import Body

CLIMB = LANDING / SPEED + 1             # seconds, more than a whole travel
ABOARD = (-1.1, HEIGHT / 2, 29.5)       # a walker on the platform, beside the wagon


def run(lift, seconds):
    for _ in range(round(seconds / STEP)):
        lift.step(STEP)


def towards(eye, point):
    length = sum((p - e) ** 2 for e, p in zip(eye, point)) ** 0.5
    return tuple(e + (p - e) / length for e, p in zip(eye, point))


class LiftTest(unittest.TestCase):
    def test_round_trip(self):
        lift = Lift()
        self.assertEqual(("low", "locked"), (lift.floor, lift.status))
        self.assertEqual("locked", lift.drive(1))
        self.assertEqual("", lift.toggle_lock())
        self.assertEqual("", lift.drive(1))
        self.assertEqual("up", lift.status)
        run(lift, CLIMB)
        self.assertEqual((LANDING, "high", "unlocked"), (lift.height, lift.floor, lift.status))
        self.assertEqual("there", lift.drive(1))
        self.assertEqual("", lift.toggle_lock())
        self.assertEqual({"sill": False, "head": True}, lift.joints())
        lift.toggle_lock()
        lift.drive(-1)
        run(lift, CLIMB)
        self.assertEqual((0., "low"), (lift.height, lift.floor))

    def test_stop_between_landings(self):
        lift = Lift()
        lift.toggle_lock()
        lift.drive(1)
        run(lift, 2.)
        self.assertEqual("lock_unaligned", lift.toggle_lock())
        self.assertEqual("", lift.drive(1))         # any command stops it
        self.assertEqual(("between", "stopped"), (lift.floor, lift.status))
        self.assertAlmostEqual(2 * SPEED, lift.height, 2)
        self.assertEqual("lock_unaligned", lift.toggle_lock())
        self.assertEqual({"sill": False, "head": False}, lift.joints())
        self.assertEqual("", lift.drive(-1))
        run(lift, CLIMB)
        self.assertEqual("low", lift.floor)

    def test_call(self):
        lift = Lift()
        self.assertEqual("there", lift.call("low"))
        self.assertEqual("", lift.call("high"))     # releases the lock itself
        self.assertEqual("moving", lift.call("low"))
        run(lift, CLIMB)
        self.assertEqual("high", lift.floor)

    def test_refusals_keep_the_platform_locked(self):
        lift = Lift()
        in_gate = (0., HEIGHT / 2, GATES["low"])
        self.assertEqual("in_gate", lift.toggle_lock(in_gate))
        self.assertEqual("straddle", lift.toggle_lock(straddled=True))
        self.assertEqual("straddle", lift.call("high", straddled=True))
        self.assertEqual("loose", lift.call("high", loose=True))
        self.assertTrue(lift.locked)
        lift.toggle_lock()
        self.assertEqual("loose", lift.drive(1, loose=True))
        self.assertEqual(0, lift.motion)

    def test_gates(self):
        lift = Lift()
        raised = lambda name: platform(lift, lift.height)[name][1][1] > lift.height + 2
        self.assertTrue(raised("gate_low") and raised("end_low"))
        self.assertFalse(raised("end_high"))
        lift.toggle_lock()
        run(lift, 1.)                               # the time to come down
        self.assertFalse(raised("gate_low") or raised("end_low"))
        lift.drive(1)
        run(lift, CLIMB)
        lift.toggle_lock()
        run(lift, 1.)
        parts = platform(lift, lift.height)
        self.assertGreater(parts["gate_high"][1][1], LANDING + 2)
        self.assertLess(parts["gate_low"][1][1], 1)     # the empty pit stays closed

    def test_no_static_box_in_the_way_of_the_platform(self):
        x0, x1, z0, z1 = LIFT_BAY
        inside = [b.id for b in BOXES if b.solid and b.low[0] < x1 and x0 < b.high[0]
                  and b.low[2] < z1 and z0 < b.high[2] and b.low[1] < LANDING and b.high[1] > 0.05]
        self.assertEqual([], inside)

    def test_restore(self):
        lift = Lift()
        lift.toggle_lock()
        lift.drive(1)
        run(lift, 1.)
        other = Lift()
        other.restore(json.loads(json.dumps(lift.state())))
        self.assertEqual(lift.state(), other.state())
        with self.assertRaises(ValueError):
            other.restore({"height": 2., "locked": True, "motion": 0})


class TransferTest(unittest.TestCase):
    def setUp(self):
        self.rail = Rail(start=Location("north", 16.))
        self.rail.braked = False

    def push(self, way, seconds=20.):
        for _ in range(round(seconds / STEP)):
            self.rail.step(STEP, way)

    def travel(self, way):
        lift = self.rail.lift
        lift.toggle_lock()
        lift.drive(way)
        run(lift, CLIMB)
        lift.toggle_lock()

    def test_up_and_down_with_the_wagon(self):
        rail = self.rail
        self.push(1)
        self.assertEqual(("lift", True, "bay_end"), (rail.cargo, rail.aboard, rail.notice))
        aboard = rail.state()["axles"]
        below = rail.pose()[0]
        self.travel(1)
        self.assertEqual(aboard, rail.state()["axles"])         # a child of the platform: unchanged in it
        self.assertEqual((below[0], LANDING, below[2]), rail.pose()[0])
        self.push(1)
        self.assertEqual(("high", "buffer"), (rail.cargo, rail.notice))
        self.assertAlmostEqual(38 - MARGIN - WHEELBASE / 2, rail.pose()[0][2], 2)
        self.push(-1, 30.)
        self.assertEqual(("lift", "bay_end"), (rail.cargo, rail.notice))
        self.travel(-1)
        self.push(-1)
        self.assertEqual("low", rail.cargo)

    def test_pose_is_continuous_across_both_joints(self):
        rail = self.rail

        def cross(way):
            last = rail.pose()[0]
            for _ in range(round(12. / STEP)):
                rail.step(STEP, way)
                now = rail.pose()[0]
                self.assertLess(max(abs(a - b) for a, b in zip(now, last)), 0.03)
                last = now

        cross(1)
        self.travel(1)
        cross(1)

    def test_unlocked_platform_refuses_the_wagon(self):
        rail = self.rail
        rail.lift.toggle_lock()
        self.push(1)
        self.assertEqual(("low", "unlocked", 0.), (rail.cargo, rail.notice, rail.speed))
        self.assertAlmostEqual(LIFT_BAY[2] - MARGIN, rail.track.pose(rail.front)[0][2])

    def test_raised_platform_refuses_the_wagon(self):
        self.travel(1)
        self.push(1)
        self.assertEqual(("low", "unaligned"), (self.rail.cargo, self.rail.notice))

    def test_straddling_wagon_keeps_the_lock(self):
        rail = self.rail
        while not rail.straddles:
            rail.step(STEP, 1)
        simulation = Simulation()
        simulation.rail = rail
        self.assertFalse(simulation.operate("lock"))
        self.assertEqual(("straddle", True), (rail.notice, rail.lift.locked))

    def test_brake_required_aboard(self):
        self.push(1)
        simulation = Simulation()
        simulation.rail = self.rail
        self.assertTrue(simulation.operate("lock"))
        self.assertFalse(simulation.operate("up"))
        self.assertEqual("loose", self.rail.notice)
        self.rail.toggle_brake()
        self.assertTrue(simulation.operate("up"))


class NoticeTest(unittest.TestCase):
    def test_every_refusal_has_a_text(self):
        for language in TEXTS.values():
            for why in ("unaligned", "unlocked", "locked", "lock_unaligned", "bay_end", "straddle", "loose", "in_gate",
                        "there", "moving"):
                self.assertIn(f"notice_{why}", language)


class RiderTest(unittest.TestCase):
    def test_walker_follows_the_platform(self):
        simulation, body = Simulation(), Body(ABOARD)
        simulation.player.place(ABOARD)
        simulation.operate("lock")
        simulation.operate("up")
        last = simulation.player.position[1]
        for _ in range(round(CLIMB / STEP)):
            simulation.advance(STEP, body)
            y = simulation.player.position[1]
            self.assertTrue(0 <= y - last <= SPEED * STEP + 1e-9)      # no jump of the camera
            last = y
        self.assertAlmostEqual(LANDING + HEIGHT / 2, last)
        self.assertEqual((LANDING, last), (body.height, body.position[1]))

    def test_controls_are_aimed_at(self):
        rail = Rail()
        for name, box in {**CONTROLS, **CALLS}.items():
            centre = tuple((a + b) / 2 for a, b in zip(*box))
            if name in CONTROLS:
                eye = (-0.9, 1.65, centre[2])
            else:
                eye = (centre[0], centre[1] + 0.4, centre[2] + (-1 if name == "call_low" else 1))
            self.assertEqual(name, aimed(eye, towards(eye, centre), rail), name)


class GateTest(unittest.TestCase):
    def test_gates_move_instead_of_jumping(self):
        lift = Lift()
        self.assertEqual((1., 0.), (lift.gate("low"), lift.gate("high")))
        lift.locked = False
        lift.step(0.45)
        self.assertAlmostEqual(0.5, lift.gate("low"))
        lift.step(0.45)
        self.assertEqual(0., lift.gate("low"))

if __name__ == "__main__":
    unittest.main()
