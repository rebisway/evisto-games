import math
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages"))
from mendlands.camera import MARGIN, Camera
from mendlands.light import corner_light
from mendlands.meshes import FLAP, around, chunk as mesh, grid
from mendlands.model import World
from mendlands.render import Renderer
from mendlands.quality import CHOICES, LEVELS, WINDOW, Quality
from mendlands.terrain import CHUNK, hill, PIT, PLATFORMS, quarry, ROADS, Terrain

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
    for key in ((0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (1, 3), (2, 3)):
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
        self.assertEqual((self.terrain.size_m, self.terrain.cells, len(self.terrain.chunks())), (512, 256, 256))
        self.assertEqual(self.terrain.heights, World().terrain.heights)
        self.assertNotEqual(self.terrain.heights, quarry(self.world.scene.cells_per_side, self.world.scene.cell_m, 129).heights)

    def test_chunks_share_their_edges(self):
        self.terrain.raise_corner(32, 32, 1.5)
        meshes = {(x, z): chunk(self.terrain, x, z)[0] for x in range(4) for z in range(4)}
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
        for corner in ((5, 5), (15, 5), (17, 25), (32, 32), (31, 33), (0, 0), (256, 256), (50, 40)):
            with self.subTest(corner=corner):
                around = [key for key in self.terrain.chunks() if all(abs(k - c / CHUNK) < 3 for k, c in zip(key, corner))]
                before = {key: chunk(self.terrain, *key)[0] for key in around}
                self.terrain.dirty.clear()
                self.terrain.raise_corner(*corner, 6)
                changed = {key for key in before if chunk(self.terrain, *key)[0] != before[key]}
                self.assertLessEqual(changed, self.terrain.dirty)
                self.assertLessEqual(len(self.terrain.dirty), 6)

    def test_height_is_that_of_the_picture(self):
        for key in ((0, 0), (7, 8), (15, 15)):
            vertices, _ = chunk(self.terrain, *key)
            for n in range(0, SIDE * SIDE, 7):
                x, y, z = vertices[8 * n:8 * n + 3]
                self.assertAlmostEqual(self.terrain.height(x, z), y, 3)

    def test_light(self):
        self.assertTrue(all(0 <= v <= 1 for i in range(0, 257, 16) for j in range(0, 257, 16)
                            for v in corner_light(self.terrain, i, j)))
        flat = Terrain(32, 2, [5.] * 33 ** 2)
        self.assertEqual(corner_light(flat, 16, 16), (1, 1))

    def test_moved_volume(self):
        before = volume(self.terrain)
        self.terrain.raise_corner(20, 41, .25)
        self.assertAlmostEqual(volume(self.terrain) - before, 1., 3)

    def test_cells(self):
        t = self.terrain
        self.assertEqual([t.cell(0, 0), t.cell(1.99, 2), t.cell(512, 512)], [(0, 0), (0, 1), (255, 255)])
        self.assertIsNone(t.cell(-.01, 5))
        self.assertIsNone(t.cell(5, 512.1))

    def test_road_can_be_driven(self):
        for (ax, _, az), (bx, _, bz) in (pair for road in ROADS for pair in zip(road, road[1:])):
            length = math.hypot(bx - ax, bz - az)
            steps = int(length)
            heights = [self.terrain.height(ax + (bx - ax) * k / steps, az + (bz - az) * k / steps)
                       for k in range(steps + 1)]
            steepest = max(abs(b - a) for a, b in zip(heights, heights[1:])) * steps / length
            self.assertLess(steepest, .2)

    def test_camera_stays_above_the_ground(self):
        camera = Camera(*PIT)
        for frame in range(3000):
            camera.update(self.terrain, 1 / 60, side=math.sin(frame / 50), ahead=math.cos(frame / 170),
                          turn=1, tilt=-1, notches=1 if frame < 40 else 0)
            x, y, z = camera.eye
            if self.terrain.cell(x, z):
                self.assertGreaterEqual(y, self.terrain.height(x, z) + MARGIN - 1e-6)

    def test_country_around(self):
        t = self.terrain
        *_, (vertices, indices) = around(t)
        self.assertEqual(max(indices) + 1, len(vertices) // 8)
        seen = 0
        for n in range(0, len(vertices), 8):
            x, y, z = vertices[n:n + 3]
            if 0 <= x <= 512 and 0 <= z <= 512 and (x in (0, 512) or z in (0, 512)):
                self.assertAlmostEqual(y, t.height(x, z), 3)       # it starts at the border of the map
                seen += 1
        self.assertEqual(seen, 256)
        self.assertLess(max(abs(t.height(0, z) - t.wild(-.01, z)) for z in range(0, 512, 3)), FLAP)

    def test_east_is_lower(self):
        self.assertGreater(self.terrain.height(20, 30), self.terrain.height(500, 30) + 8)

    def test_hill_across_the_quarry(self):
        """It rises behind the pits, seen from the camp, and leaves the camp and the workshop as they are."""
        self.assertGreater(self.terrain.height(400, 490), 90)
        for x, z, *_ in PLATFORMS[:2]:
            self.assertLess(hill(x, z), .1)

    def test_platforms_are_flat(self):
        for x, z, radius, level, _ in PLATFORMS:
            for angle in range(8):
                far = .5 * radius
                y = self.terrain.height(x + far * math.cos(angle), z + far * math.sin(angle))
                self.assertAlmostEqual(y, level, delta=1)

    def test_camera_sees_what_is_in_the_picture(self):
        camera = Camera(*PIT)
        camera.update(self.terrain, 0)
        sees = camera.sight()
        self.assertTrue(sees(*camera.target, 0))
        behind = [2 * a - b for a, b in zip(camera.eye, camera.target)]
        self.assertFalse(sees(*behind, 10))
        self.assertTrue(sees(*behind, 1000))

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

    def test_automatic_tries_better_levels(self):
        """Up to what the computer can do, without coming back to what was too slow."""
        quality, seen = Quality(), []
        for _ in range(80 * WINDOW):
            quality.watch(1 / 60 if quality.level.name != "extreme" else 1 / 30)
            if not seen or seen[-1] != quality.level.name:
                seen.append(quality.level.name)
        self.assertEqual(seen, ["high", "ultra", "extreme", "ultra"])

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

    def mesh_release(self, handle):
        pass

    def copies_upload(self, transforms):
        return 1

    def copies_update(self, handle, transforms):
        pass


class ProgressTest(unittest.TestCase):
    def settle(self, renderer, terrain, level, eye):
        while renderer.waiting(terrain, level, eye) or renderer.changed or terrain.dirty:
            renderer.update_ground(Screen(), terrain, level, eye)

    def test_relief_comes_little_by_little(self):
        terrain, renderer = World().terrain, Renderer()
        level, eye = replace(LEVELS[1], reach=90), (20, 40, 20)
        order = []
        while len(renderer.meshes) < 256:
            known = set(renderer.meshes)
            renderer.update_ground(Screen(), terrain, level, eye)
            order += sorted(set(renderer.meshes) - known)
            self.assertTrue(all(set(made) == {0} for made in renderer.meshes.values()) or len(renderer.meshes) == 256)
        self.assertIn((0, 0), order[:4])
        self.settle(renderer, terrain, level, eye)
        self.assertEqual(set(renderer.meshes[0, 0]), {level.fine})
        self.assertEqual(set(renderer.meshes[15, 15]), {1})
        self.assertEqual(len(renderer.parts[0, 0]), 4)
        self.assertNotIn((15, 15), renderer.parts)

        # A chunk seen from afar keeps its fine mesh: coming back costs nothing
        self.settle(renderer, terrain, level, (20, 400, 20))
        self.assertEqual(set(renderer.meshes[0, 0]), {1, level.fine})
        self.assertFalse(any(renderer.objects[0, 0].values()))
        sent = renderer.uploads
        self.settle(renderer, terrain, level, eye)
        self.assertEqual(renderer.uploads, sent)
        self.assertTrue(renderer.objects[0, 0])

    def test_change_of_the_relief(self):
        terrain, renderer = World().terrain, Renderer()
        level, eye = replace(LEVELS[1], reach=90), (20, 40, 20)
        self.settle(renderer, terrain, level, eye)
        sent, before = renderer.uploads, renderer.parts[0, 0][0]
        terrain.raise_corner(8, 8, 3)
        self.settle(renderer, terrain, level, eye)
        self.assertEqual(renderer.uploads, sent + 2)       # its light reaches the chunk beside
        self.assertNotEqual(renderer.parts[0, 0][0], before)
        self.assertEqual(len(renderer.parts[0, 0]), 4)
