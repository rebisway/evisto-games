"""Reducer gears: exact ratios, room on the bed, teeth which do not run into each other."""
import math
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.render.gears import CENTRES, TRAINS, module, outline, phases
from brassway.render.winch import AXIS
from brassway.sim.lift import Lift
from brassway.sim.winch import RATIOS


def inside(point, shape):
    y, z = point
    hit = False
    for (y0, z0), (y1, z1) in zip(shape, shape[1:] + shape[:1]):
        if (z0 > z) != (z1 > z) and y < y0 + (z - z0) / (z1 - z0) * (y1 - y0):
            hit = not hit
    return hit


class GearTest(unittest.TestCase):
    def test_ratios_are_exact(self):
        self.assertEqual(set(RATIOS), set(TRAINS))
        for ratio, ((a, b), (c, d)) in TRAINS.items():
            self.assertEqual(ratio * a * c, b * d)

    def test_wheels_clear_the_bed(self):
        for train in TRAINS.values():
            for stage in train:
                self.assertLess(module(stage) * (stage[1] / 2 + 1), AXIS - 0.3)

    def test_the_train_turns_with_the_engine(self):
        lift = Lift()
        lift.step(1.)
        idle = lift.winch.shaft
        self.assertGreater(idle, 0.)                    # even with the platform standing
        lift.winch.boiler.required = True               # cold: nothing moves
        lift.step(1.)
        self.assertEqual(idle, lift.winch.shaft)

    def test_teeth_do_not_cross(self):
        for stage in {s for train in TRAINS.values() for s in train}:
            size, (a, b) = module(stage), phases(stage, 0.)
            for step in range(8):
                turned = math.tau / stage[0] * step / 8
                pinion = outline(stage[0], size, a + turned)
                wheel = outline(stage[1], size, b - turned * stage[0] / stage[1])
                # Tips sunk into the other wheel by more than a third of a tooth would show
                reach = [(y * (1 - size / 3 / max(1e-9, math.hypot(y, z))), z) for y, z in pinion]
                self.assertFalse([p for p in reach if inside((p[0] - CENTRES, p[1]), wheel)], (stage, step))


if __name__ == "__main__":
    unittest.main()
