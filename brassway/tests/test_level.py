"""Geometry of the district: what must hold for the walk to be possible."""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).parents[1] / "packages")]

from brassway.sim import level


def overlaps(box, low, high):
    return all(a < d and c < b for a, b, c, d in zip(box.low, box.high, low, high))


def blocking(position):
    """Solid boxes inside the volume of a walker standing at `position`, above what they can step on."""
    x, y, z = position
    r, feet = level.RADIUS, y - level.HEIGHT / 2
    low, high = (x - r, feet + level.STEP_UP, z - r), (x + r, feet + level.HEIGHT, z + r)
    return [b.id for b in level.BOXES if b.solid and overlaps(b, low, high)]


class LevelTest(unittest.TestCase):
    def test_boxes(self):
        ids = [b.id for b in level.BOXES]
        self.assertEqual(len(ids), len(set(ids)))
        for b in level.BOXES:
            self.assertTrue(all(s > 0 for s in b.size), b.id)
            self.assertIn(b.kind, level.COLORS)

    def test_spawn_is_free(self):
        self.assertEqual([], blocking(level.SPAWN))
        self.assertEqual("street", level.zone(level.SPAWN))

    def test_stairs_lead_to_the_landing(self):
        self.assertLessEqual(level.RISE, level.STEP_UP)
        x = sum(level.STAIRS_X) / 2
        z, floor = level.STAIRS_START - 1, 0.
        while z < 36:       # walked every 10 cm
            stair = (level.LANDING if z >= level.STAIRS_END else
                     max(0., level.RISE * (int((z - level.STAIRS_START) // level.TREAD) + 1)) if z >= level.STAIRS_START else 0.)
            self.assertLessEqual(stair - floor, level.STEP_UP, z)
            floor = stair
            self.assertEqual([], blocking((x, floor + level.HEIGHT / 2 + 0.01, z)), z)
            z += 0.1
        self.assertEqual("landing", level.zone((x, floor + level.HEIGHT / 2, 36)))

    def test_lift_bay_is_clear(self):
        x0, x1, z0, z1 = level.LIFT_BAY
        inside = [b.id for b in level.BOXES if b.solid and overlaps(b, (x0, 0.05, z0), (x1, level.LANDING, z1))]
        self.assertEqual([], inside)

    def test_zones(self):
        self.assertEqual("station", level.zone((-6, 1.15, 12)))
        self.assertEqual("factory", level.zone((8, 0.9, 17)))
        self.assertEqual("stairs", level.zone((4.5, 2.5, 27)))


if __name__ == "__main__":
    unittest.main()
