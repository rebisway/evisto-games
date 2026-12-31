"""A saved game goes on exactly as if it had never stopped."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.camera import Camera
from mendlands.model import World
from mendlands.record import pack, unpack
from mendlands.saving import EVERY, KEPT, VERSION_TICKS, Saving


class Disk:
    """The saves of a presentation, as ui gives them."""

    def __init__(self):
        self.files, self.full = {}, False

    def saves(self, name):
        return [{"version": n} for n in sorted(self.files)]

    def load(self, name, version):
        return json.loads(self.files[version])

    def save(self, name, value, version=None, label="", keep=0):
        if self.full:
            raise ValueError("full")
        version = version or max(self.files, default=0) + 1
        self.files[version] = json.dumps(value)
        for old in sorted(self.files)[:-keep]:
            del self.files[old]
        return version


def collecting(ticks):
    world = World()
    world.settlement.brush((92, 122), (92, 122), 15)
    run(world, ticks)
    return world


def run(world, ticks):
    for _ in range(ticks):
        world.clock.tick += 1
        world.settlement.step(world.clock.minutes)


class SavingTest(unittest.TestCase):
    def setUp(self):
        self.camera = Camera(66, 98)
        self.disk = Disk()

    def copy(self, world):
        return unpack(json.loads(json.dumps(pack(world, self.camera))), Camera(0, 0))

    def test_goes_on_the_same(self):
        self.camera.update(World().terrain, 1)
        world, states = collecting(0), set()
        for _ in range(25):
            run(world, 7)
            states |= {agent.state for agent in world.settlement.agents}
            other = self.copy(world)
            self.assertEqual(world.settlement.depot.coming, other.settlement.depot.coming)
            self.assertEqual(world.settlement.tools, other.settlement.tools)
            self.assertEqual(pack(world, self.camera), pack(other, self.camera))
        self.assertLessEqual({"fetch", "walk", "work", "deliver"}, states)
        run(world, 400)
        run(other, 400)
        self.assertEqual(pack(world, self.camera), pack(other, self.camera))

    def test_relief(self):
        self.camera.update(World().terrain, 1)
        world = collecting(20)
        world.terrain.raise_corner(100, 90, 1.7)
        world.terrain.raise_corner(100, 90, -.3)
        run(world, 1)
        other = self.copy(world)
        self.assertEqual(world.terrain.heights, other.terrain.heights)
        run(world, 200)
        run(other, 200)
        self.assertEqual(pack(world, self.camera), pack(other, self.camera))

    def test_versions(self):
        world = World()
        self.camera.update(world.terrain, 1)
        saving = Saving()
        for _ in range(3):
            world.clock.tick += 1
            saving.watch(self.disk, world, self.camera, EVERY, "")
        self.assertEqual([1], sorted(self.disk.files))
        for _ in range(KEPT + 1):
            world.clock.tick += VERSION_TICKS
            saving.watch(self.disk, world, self.camera, EVERY, "")
        self.assertEqual(KEPT, len(self.disk.files))
        again = Saving()
        self.assertEqual(world.clock.tick, again.resume(self.disk, self.camera).clock.tick)
        self.assertEqual(max(self.disk.files), again.version)

    def test_damaged_version(self):
        world = World()
        self.camera.update(world.terrain, 1)
        saving = Saving()
        saving.watch(self.disk, world, self.camera, EVERY, "")
        good = self.disk.files[1]
        for bad in ("{", "[]", "{}", good.replace('"format": 1', '"format": 99'), good.replace('"mixed_waste"', '"unknown"')):
            self.disk.files[2] = bad
            again, camera = Saving(), Camera(1, 2)
            self.assertIsNotNone(again.resume(self.disk, camera))
            again.watch(self.disk, world, camera, EVERY, "")
            self.assertEqual(bad, self.disk.files[2])
            self.disk.files.pop(3)
        self.disk.files = {1: "{"}
        self.assertIsNone(Saving().resume(self.disk, self.camera))

    def test_disk_full(self):
        world, saving = World(), Saving()
        self.camera.update(world.terrain, 1)
        self.disk.full = True
        saving.watch(self.disk, world, self.camera, EVERY, "")
        self.assertTrue(saving.failed)
        self.disk.full = False
        saving.watch(self.disk, world, self.camera, EVERY, "")
        self.assertFalse(saving.failed)
        self.assertEqual([1], list(self.disk.files))


if __name__ == "__main__":
    unittest.main()
