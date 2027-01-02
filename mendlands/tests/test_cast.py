"""True shadows: they take the place of those worked out in the relief, around what is looked at."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import SHADED, Camera, stepped
from mendlands.land import here
from mendlands.meshes import surface
from mendlands.model import World
from mendlands.nature import flourish
from mendlands.quality import LEVELS
from mendlands.terrain import CHUNK
from mendlands.visit import Visit


class CastTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()
        flourish(cls.world.settlement)
        cls.terrain = cls.world.terrain

    def test_only_the_best_levels(self):
        self.assertEqual(["ultra", "extreme"], [level.name for level in LEVELS if level.shadow])

    def test_the_canopy_leaves_the_relief(self):
        key = [int(v / self.terrain.cell_m / CHUNK) for v in here.POND]
        sums = []
        for self.terrain.cast in (False, True):
            sums.append(sum(surface(self.terrain, *key, 2)[6::8]))
        self.terrain.cast = False
        self.assertGreater(sums[1], 1.05 * sums[0])

    def test_radius_goes_by_steps(self):
        self.assertEqual(SHADED, (stepped(1), stepped(1e4)))
        found = {stepped(60 + n / 10) for n in range(2700)}
        self.assertLess(len(found), 12)
        self.assertTrue(all(stepped(r) >= r for r in range(60, 330)))

    def test_ball_is_in_front_of_the_eye(self):
        camera, visit = Camera(262, 262), Visit()
        camera.update(self.terrain, 1)
        x, y, z, radius = camera.shaded(self.terrain)
        self.assertEqual((camera.x, camera.z), (x, z))
        self.assertGreaterEqual(radius, camera.distance)
        visit.take_off(camera)
        x, y, z, radius = visit.camera.shaded(self.terrain)
        eye, ahead = visit.camera.eye, visit.camera.ahead
        self.assertGreater((x - eye[0]) * ahead[0] + (z - eye[2]) * ahead[2], 0)
        self.assertLess(math.dist((x, z), eye[::2]), radius)


if __name__ == "__main__":
    unittest.main()
