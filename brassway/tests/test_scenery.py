from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.render.geometry import Builder


class NormalTest(unittest.TestCase):
    def test_box_faces_point_outwards(self):
        builder = Builder()
        builder.box((-1, -1, -1), (1, 1, 1), 0, "")
        (vertices,) = builder.batches.values()
        for i in range(0, len(vertices), 8):
            position, normal = vertices[i:i + 3], vertices[i + 3:i + 6]
            self.assertAlmostEqual(1., sum(p * n for p, n in zip(position, normal)))

    def test_chamfered_faces_point_outwards(self):
        builder = Builder()
        builder.chamfered((-1, -1, -1), (1, 1, 1), 0, "", 0.2)
        (vertices,) = builder.batches.values()
        for i in range(0, len(vertices), 8):
            self.assertGreater(sum(p * n for p, n in zip(vertices[i:i + 3], vertices[i + 3:i + 6])), 0.9)


if __name__ == "__main__":
    unittest.main()
