"""The meshes of the animals, made by tools/make_animals.py: read from animals.bin when they are seen for the first time, a little in each frame."""
from array import array
from importlib.resources import files
import json
import struct
import time
import zlib

WORK = .004                 # seconds given to a frame
AT_ONCE = 1500              # points between two looks at the time
MIDDLE, WIDE = 1.5, 2.      # length of the normal in the middle of an animal, and what a metre aside adds: the shader finds x again from it
MATTER = 10.                # what tells the matter of a point, on the second uv


def table():
    raw = files("mendlands").joinpath("animals.bin").read_bytes()
    size = struct.unpack("<I", raw[:4])[0]
    return json.loads(raw[4:4 + size]), raw, 4 + size


TABLE, RAW, START = table()
NUMBERS = {one["name"]: n for n, one in enumerate(TABLE)}


def unpacked(name, level):
    """Yields None, then the vertices and the indices."""
    one = TABLE[NUMBERS[name]]
    at, size = one["levels"][level]
    data, (count, _) = zlib.decompress(RAW[START + at:START + at + size]), one["sizes"][level]
    places, facing, indices = array("h", data[:8 * count]), array("b", data[8 * count:11 * count]), array("H", data[11 * count:])
    made = array("f")
    for n in range(count):
        x, y, z, matter = places[4 * n:4 * n + 4]
        x, y, z = x / 10000, y / 10000, z / 10000
        long = (MIDDLE + WIDE * x) / 127
        made.extend((x, y, z, long * facing[3 * n], long * facing[3 * n + 1], long * facing[3 * n + 2], z, y + MATTER * matter))
        if n % AT_ONCE == 0:
            yield None
    yield made, indices


class AnimalMeshes:
    def __init__(self):
        self.ready, self.making = {}, None

    def get(self, ui, name, level):
        """The best mesh there is, or None; the one which is missing is made, the simplest first."""
        if (name, level) not in self.ready and self.making is None:
            missing = next(fine for fine in (2, 1, 0) if fine >= level and (name, fine) not in self.ready)
            self.making = (name, missing), unpacked(name, missing)
        return next((self.ready[name, other] for other in (level, *range(level + 1, 3), *range(level - 1, -1, -1)) if (name, other) in self.ready), None)

    def work(self, ui):
        end = time.perf_counter() + WORK
        while self.making and time.perf_counter() < end:
            key, steps = self.making
            if made := next(steps):
                self.ready[key], self.making = ui.mesh_upload(*made), None
