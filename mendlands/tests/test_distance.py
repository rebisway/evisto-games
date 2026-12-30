"""What is far away is simpler, what the relief hides is not drawn, and nothing else is lost."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.horizon import Horizon
from mendlands.model import World
from mendlands.ruin_view import MAKERS
from mendlands.shapes import simpler
from mendlands.things import SIMPLER, WASTE, finest


def seen(terrain, eye, point):
    """Whether nothing of the relief is between two points."""
    count = int(math.dist(eye, point) / 1.5)
    for n in range(2, count - 1):
        x, y, z = (a + (b - a) * n / count for a, b in zip(eye, point))
        if 0 < x < terrain.size_m and 0 < z < terrain.size_m and terrain.height(x, z) > y:
            return False
    return True


class DistanceTest(unittest.TestCase):
    def test_hidden_for_sure(self):
        terrain = World().terrain
        hidden = 0
        for eye in ((200., 22., 400.), (60., 40., 60.), (300., 60., -80.), (430., 14., 200.)):
            horizon = Horizon()
            while horizon.eye != eye:
                horizon.update(terrain, eye)
            for x in range(16, 512, 32):
                for z in range(16, 512, 32):
                    top = terrain.height(x, z) + 3
                    if horizon.hides(terrain, eye, x, top, z, 8):
                        hidden += 1
                        self.assertFalse(seen(terrain, eye, (x, top, z)), (eye, x, z))
        self.assertGreater(hidden, 40)

    def test_moved_eye(self):
        """Nothing is hidden as long as the rays were cast from elsewhere."""
        terrain, horizon, eye = World().terrain, Horizon(), (200., 22., 400.)
        while horizon.eye != eye:
            horizon.update(terrain, eye)
        self.assertFalse(any(horizon.hides(terrain, (210., 22., 400.), x, 3, 60, 8) for x in range(0, 512, 8)))

    def test_simpler_models(self):
        makers = [*MAKERS.values(), *(make for pair in WASTE.values() for make in pair)]
        for make in makers:
            sizes = [len(simpler(make, size).vertices) for size in (0., *(size for _, size in SIMPLER))]
            self.assertEqual(sizes, sorted(sizes, reverse=True), make.__name__)
        self.assertEqual(0, finest(50))
        self.assertEqual(SIMPLER[-1][1], finest(1000))


if __name__ == "__main__":
    unittest.main()
