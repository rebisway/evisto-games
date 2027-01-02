"""Rail graph, switch, wagon movement and aiming."""
from pathlib import Path
import json
import math
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from brassway.sim.aim import LEVER, aimed
from brassway.sim.clock import STEP
from brassway.sim.level import LANDING
from brassway.sim.rail import LENGTH, MARGIN, PUSH, WHEELBASE, Rail
from brassway.sim.track import CANAL, CLEAR, Location, Track, straight


def roll(rail, push, seconds, walker=None):
    for _ in range(round(seconds / STEP)):
        rail.step(STEP, push, walker)


def free(start=None):
    rail = Rail(start=start) if start else Rail()
    rail.braked = False
    return rail


def towards(eye, point):
    length = math.dist(eye, point)
    return tuple(e + (p - e) / length for e, p in zip(eye, point))


class TrackTest(unittest.TestCase):
    def test_edges_join(self):
        for node, ends in CANAL.nodes.items():
            # The edge of the platform is defined at its low position: "head" meets it once raised
            points = set()
            for e, end in ends:
                x, y, z = CANAL.edges[e].points[-end]
                y += LANDING if (node, e) == ("head", "deck") else 0.
                points.add((round(x, 6), round(y, 6), round(z, 6)))
            self.assertEqual(1, len(points), node)
        self.assertEqual(3, len(list(CANAL.dead_ends())))

    def test_lengths_and_headings(self):
        self.assertAlmostEqual(6.5, CANAL.edges["south"].length)
        position, yaw = CANAL.edges["curve"].pose(CANAL.edges["curve"].length)
        self.assertAlmostEqual(7., position[0])
        self.assertAlmostEqual(math.pi / 2, yaw, 1)

    def test_switch_chooses_the_route(self):
        for setting, edge in (("main", "north"), ("branch", "curve")):
            location, moved, why = CANAL.advance(Location("south", 6.), 1., {"points": setting})
            self.assertEqual((edge, 1., None), (location.edge, moved, why))
            self.assertAlmostEqual(0.5, location.s)
            back = CANAL.advance(location, -1., {"points": setting})[0]
            self.assertEqual(("south", 1), (back.edge, back.sense))
            self.assertAlmostEqual(6., back.s)

    def test_buffer_and_switch_set_against(self):
        settings = {"points": "main"}
        location, moved, why = CANAL.advance(Location("south", 1.), -5., settings, MARGIN)
        self.assertEqual("buffer", why)
        self.assertAlmostEqual(MARGIN, location.s)
        self.assertAlmostEqual(-0.55, moved)
        location, moved, why = CANAL.advance(Location("curve", 3., -1), 5., settings)
        self.assertEqual("switch", why)
        self.assertAlmostEqual(CLEAR, location.s)

    def test_edges_met_the_other_way_round(self):
        track = Track((straight("a", "n0", "n1", (0, 0, 0), (0, 0, 2)),
                       straight("b", "n2", "n1", (0, 0, 4), (0, 0, 2))))
        location = track.advance(Location("a", 1.), 2., {})[0]
        self.assertEqual(Location("b", 1., -1), location)
        self.assertEqual(Location("a", 1.), track.advance(location, -2., {})[0])


class WagonTest(unittest.TestCase):
    def test_brake_holds(self):
        rail = Rail()
        before = rail.pose()
        roll(rail, 1, 1.)
        self.assertEqual((before, "brake_on"), (rail.pose(), rail.notice))

    def test_pushed_at_a_walk_then_coasts_to_rest(self):
        rail = free()
        roll(rail, 1, 1.)
        self.assertAlmostEqual(PUSH, rail.speed)
        z = rail.pose()[0][2]
        roll(rail, 0, 10.)
        self.assertEqual(0., rail.speed)
        self.assertGreater(rail.pose()[0][2], z + 1)

    def test_brake_stops_sooner_than_coasting(self):
        rail = free()
        roll(rail, 1, 1.)
        rail.toggle_brake()
        z = rail.pose()[0][2]
        roll(rail, 0, 1.)
        self.assertEqual(0., rail.speed)
        self.assertLess(rail.pose()[0][2] - z, 0.25)

    def test_both_routes_to_their_buffers(self):
        # The main line ends at the far joint of the platform while it stands at the low landing
        for setting, edge, end in (("main", "deck", "bay_end"), ("branch", "factory", "buffer")):
            rail = free()
            rail.switches["points"] = setting
            roll(rail, 1, 30.)
            self.assertEqual((edge, end, 0.), (rail.front.edge, rail.notice, rail.speed))
            self.assertAlmostEqual(CANAL.edges[edge].length - MARGIN, rail.front.s)
            roll(rail, -1, 40.)
            self.assertEqual(Location("south", MARGIN), rail.rear)
            self.assertAlmostEqual(MARGIN + WHEELBASE, rail.front.s, 2)

    def test_lever_refused_under_the_wagon(self):
        for s in (6.5 - CLEAR + 0.1, 6.4):     # front axle on the blades
            rail = free(Location("south", s - WHEELBASE / 2))
            self.assertFalse(rail.throw())
            self.assertEqual(("main", "occupied"), (rail.switches["points"], rail.notice))
        rail = free(Location("south", 6.5))     # one axle on each side
        self.assertFalse(rail.throw())
        self.assertTrue(free().throw())

    def test_switch_set_against_leaves_the_lever_free(self):
        rail = free(Location("curve", 3.))
        roll(rail, -1, 10.)
        self.assertEqual("switch", rail.notice)
        self.assertAlmostEqual(CLEAR, rail.rear.s)
        self.assertTrue(rail.throw())
        roll(rail, -1, 10.)
        self.assertEqual("south", rail.rear.edge)

    def test_walker_on_the_way(self):
        rail = free()
        walker = (0., 0.9, 7.)
        roll(rail, 1, 10., walker)
        self.assertEqual("obstacle", rail.notice)
        self.assertLess(rail.pose()[0][2] + LENGTH / 2, walker[2])
        roll(rail, -1, 1., walker)              # moving away is allowed
        self.assertLess(rail.speed, 0.)

    def test_push_side(self):
        rail = Rail()
        self.assertEqual((1, -1, 0), tuple(rail.push_side(p) for p in ((0, 0.9, 3), (0, 0.9, 7), (1, 0.9, 5))))

    def test_restore(self):
        rail = free()
        rail.throw()
        roll(rail, 1, 2.5)
        other = Rail()
        other.restore(json.loads(json.dumps(rail.state())))
        self.assertEqual(rail.state(), other.state())
        with self.assertRaises(ValueError):
            other.restore({**rail.state(), "switches": {"points": "nowhere"}})


class AimTest(unittest.TestCase):
    def test_targets(self):
        rail = Rail()
        eye = (-1.3, 1.65, 6.6)
        self.assertEqual("lever", aimed(eye, towards(eye, (LEVER[0], 0.6, LEVER[2])), rail))
        eye = (0., 1.65, 2.6)
        self.assertEqual("wagon", aimed(eye, towards(eye, (0., 0.5, 4.5)), rail))
        self.assertEqual("brake", aimed(eye, towards(eye, (-0.4, 1.08, 4.08)), rail))
        self.assertEqual("", aimed(eye, towards(eye, (0., 3., 5.)), rail))

    def test_out_of_reach_or_behind_a_wall(self):
        rail = Rail()
        eye = (0., 1.65, 0.)
        self.assertEqual("", aimed(eye, towards(eye, (0., 0.5, 4.8)), rail))
        eye = (9., 1.65, 31.)                   # behind the factory wall
        rail = free(Location("factory", 2.))
        self.assertEqual("", aimed(eye, towards(eye, rail.pose()[0]), rail))


if __name__ == "__main__":
    unittest.main()
