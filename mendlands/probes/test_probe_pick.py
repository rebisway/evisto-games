import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages"))
from mendlands.probe_pick import ground_cell


class PickingTest(unittest.TestCase):
    def test_center_targets_ground(self):
        self.assertEqual(ground_cell((0, 6, -9), (0, 0, 0), 0, 0), (0, 0))

    def test_horizontal_movement_and_camera_translation(self):
        left = ground_cell((0, 6, -9), (0, 0, 0), -.5, 0)
        right = ground_cell((0, 6, -9), (0, 0, 0), .5, 0)
        self.assertLess(left[0], right[0])
        self.assertEqual(ground_cell((2, 6, -9), (2, 0, 0), 0, 0), (2, 0))

    def test_ray_above_horizon_has_no_hit(self):
        self.assertIsNone(ground_cell((0, 1, 0), (0, 1, 1), 0, 0))
