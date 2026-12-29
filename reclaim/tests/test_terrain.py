import math
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages"))
from reclaim.camera import MARGIN, Camera
from reclaim.light import corner_light
from reclaim.meshes import chunk as mesh, grid
from reclaim.model import World
from reclaim.render import Renderer
from reclaim.quality import CHOICES, LEVELS, WINDOW, Quality
from reclaim.terrain import CHUNK, ROAD, Terrain

FINE = 3
SIDE = CHUNK * FINE + 1


def chunk(terrain, x, z):
    return mesh(terrain, x, z, FINE)


def corners(key):
    """Vertices of the surface of a chunk, by place on the fine grid of the map."""
    return {(key[0] * (SIDE - 1) + n % SIDE, key[1] * (SIDE - 1) + n // SIDE): n for n in range(SIDE * SIDE)}


def volume(terrain):
    """Ground above the height 0, summed over the drawn triangles."""
    total = 0.
    for key in terrain.chunks():
        vertices, indices = chunk(terrain, *key)
        for t in range(0, len(grid(FINE)), 3):
            a, b, c = (vertices[8 * i:8 * i + 3] for i in indices[t:t + 3])
            area = abs((b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])) / 2
            total += area * (a[1] + b[1] + c[1]) / 3
    return total


class TerrainTest(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.terrain = self.world.terrain

    def test_seed_and_shape(self):
        self.assertEqual((self.terrain.size_m, self.terrain.cells, len(self.terrain.chunks())), (128, 64, 16))
        self.assertEqual(self.terrain.heights, World().terrain.heights)
        self.assertNotEqual(self.terrain.heights, World(replace(self.world.scene, seed=129)).terrain.heights)

    def test_chunks_share_their_edges(self):
        self.terrain.raise_corner(32, 32, 1.5)
        meshes = {key: chunk(self.terrain, *key)[0] for key in self.terrain.chunks()}
        places = {key: corners(key) for key in meshes}
        shared = 0
        for a in meshes:
            for b in ((a[0] + 1, a[1]), (a[0], a[1] + 1), (a[0] + 1, a[1] + 1)):
                for place in places[a].keys() & places.get(b, {}).keys():
                    m, n = 8 * places[a][place], 8 * places[b][place]
                    for u, v in zip(meshes[a][m:m + 8], meshes[b][n:n + 8]):
                        self.assertAlmostEqual(u, v, 4)
                    shared += 1
        self.assertEqual(shared, 24 * SIDE + 9)

    def test_changed_chunks_are_dirty(self):
        for corner in ((5, 5), (15, 5), (17, 25), (32, 32), (31, 33), (0, 0), (64, 64), (50, 40)):
            with self.subTest(corner=corner):
                before = {key: chunk(self.terrain, *key)[0] for key in self.terrain.chunks()}
                self.terrain.dirty.clear()
                self.terrain.raise_corner(*corner, 6)
                changed = {key for key in before if chunk(self.terrain, *key)[0] != before[key]}
                self.assertLessEqual(changed, self.terrain.dirty)
                self.assertLessEqual(len(self.terrain.dirty), 6)

    def test_height_is_that_of_the_picture(self):
        for key in ((0, 0), (2, 2), (3, 3)):
            vertices, _ = chunk(self.terrain, *key)
            for n in range(0, SIDE * SIDE, 7):
                x, y, z = vertices[8 * n:8 * n + 3]
                self.assertAlmostEqual(self.terrain.height(x, z), y, 3)

    def test_light(self):
        self.assertTrue(all(0 <= v <= 1 for i in range(0, 65, 4) for j in range(0, 65, 4)
                            for v in corner_light(self.terrain, i, j)))
        flat = Terrain(32, 2, [5.] * 33 ** 2)
        self.assertEqual(corner_light(flat, 16, 16), (1, 1))

    def test_moved_volume(self):
        before = volume(self.terrain)
        self.terrain.raise_corner(20, 41, .25)
        self.assertAlmostEqual(volume(self.terrain) - before, 1., 3)

    def test_cells(self):
        t = self.terrain
        self.assertEqual([t.cell(0, 0), t.cell(1.99, 2), t.cell(128, 128)], [(0, 0), (0, 1), (63, 63)])
        self.assertIsNone(t.cell(-.01, 5))
        self.assertIsNone(t.cell(5, 128.1))

    def test_road_can_be_driven(self):
        for (ax, _, az), (bx, _, bz) in zip(ROAD, ROAD[1:]):
            length = math.hypot(bx - ax, bz - az)
            steps = int(length)
            heights = [self.terrain.height(ax + (bx - ax) * k / steps, az + (bz - az) * k / steps)
                       for k in range(steps + 1)]
            steepest = max(abs(b - a) for a, b in zip(heights, heights[1:])) * steps / length
            self.assertLess(steepest, .4)

    def test_camera_stays_above_the_ground(self):
        camera = Camera(76, 74)
        for frame in range(3000):
            camera.update(self.terrain, 1 / 60, side=math.sin(frame / 50), ahead=math.cos(frame / 170),
                          turn=1, tilt=-1, notches=1 if frame < 40 else 0)
            x, y, z = camera.eye
            if self.terrain.cell(x, z):
                self.assertGreaterEqual(y, self.terrain.height(x, z) + MARGIN - 1e-6)

    def test_every_level_can_be_drawn(self):
        for level in LEVELS:
            with self.subTest(level=level.name):
                vertices, indices = mesh(self.terrain, 0, 0, level.fine)
                self.assertEqual(max(indices) + 1, len(vertices) // 8)


class QualityTest(unittest.TestCase):
    def test_automatic_goes_down_on_slow_computers_only(self):
        for seconds, name in ((1 / 60, "high"), (1 / 15, "low")):
            quality = Quality()
            for _ in range(5 * WINDOW):
                quality.watch(seconds)
            self.assertEqual(quality.level.name, name)

    def test_choice_is_kept(self):
        quality = Quality()
        quality.choose("ultra")
        for _ in range(5 * WINDOW):
            quality.watch(1 / 10)
        self.assertEqual(quality.level.name, "ultra")
        quality.choose("unknown")
        self.assertEqual((quality.choice, quality.level.name), ("auto", "high"))
        self.assertEqual(quality.following(), CHOICES[1])


class Screen:
    """Stands for `ui`: counts the meshes sent."""

    def __init__(self):
        self.sent = 0

    def mesh_upload(self, vertices, indices):
        self.sent += 1
        return self.sent

    def mesh_update(self, handle, vertices, indices):
        self.sent += 1


class ProgressTest(unittest.TestCase):
    def test_relief_comes_little_by_little(self):
        terrain, screen, renderer = World().terrain, Screen(), Renderer()
        level = LEVELS[2]
        first = []
        for frame in range(200):
            known = set(renderer.ground)
            renderer.update_ground(screen, terrain, level, 20, 20)
            first += sorted(set(renderer.ground) - known)
            if len(renderer.ground) < 16:
                self.assertTrue(all(fine == 1 for fine in renderer.fine.values()))
        self.assertEqual((first[0], len(first)), ((0, 0), 16))
        self.assertEqual(set(renderer.fine.values()), {level.fine})
        self.assertFalse(renderer.waiting(terrain, level, 20, 20) or terrain.dirty)

    def test_far_chunks_stay_coarse(self):
        terrain, renderer = World().terrain, Renderer()
        level = replace(LEVELS[2], reach=40)
        for _ in range(200):
            renderer.update_ground(Screen(), terrain, level, 16, 16)
        self.assertEqual((renderer.fine[0, 0], renderer.fine[3, 3]), (level.fine, 1))
        self.assertNotIn((3, 3), renderer.scattered)
