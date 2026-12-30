"""Makes assets/noise.png, the noise of the shader kept as a picture for what is not close to the eye.
Run it again when hash, value or layers change in shader.py: python tools/make_noise.py"""
from pathlib import Path
import math
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.shader import CELLS, GUARD, TEXELS

OCTAVES = 5
INSIDE = CELLS * TEXELS         # texels before the noise comes back


def hashed(x, y):
    a, b, c = (v * .1031 % 1 for v in (x, y, x))
    add = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33)
    return (a + b + 2 * add) * (c + add) % 1


def octave(k):
    """Rows of one layer over the whole square, which comes back on every side."""
    cells, step = CELLS << k, TEXELS >> k
    ways = [[(math.cos(a), math.sin(a)) for a in (6.2832 * hashed(x, y) for x in range(cells))] for y in range(cells)]
    parts = [(n + .5) / step for n in range(step)]
    ease = [f * f * f * (f * (f * 6 - 15) + 10) for f in parts]
    # the layers are shifted by 17 cells each, see layers()
    shift = 0
    for _ in range(k):
        shift = 2 * shift + 17
    for row in range(INSIDE):
        j, fy, ty = row // step + shift, parts[row % step], ease[row % step]
        up, down = ways[j % cells], ways[(j + 1) % cells]
        line = []
        for i in range(shift, cells + shift):
            (ax, ay), (bx, by), (cx, cy), (dx, dy) = up[i % cells], up[(i + 1) % cells], down[i % cells], down[(i + 1) % cells]
            for f, t in zip(parts, ease):
                a, b = ax * f + ay * fy, bx * (f - 1) + by * fy
                c, d = cx * f + cy * (fy - 1), dx * (f - 1) + dy * (fy - 1)
                a, c = a + (b - a) * t, c + (d - c) * t
                line.append(.5 + .75 * (a + (c - a) * ty))
        yield line


def rows():
    whole = .5 - 2 ** (-OCTAVES - 1)
    for lines in zip(*(octave(k) for k in range(OCTAVES))):
        line = bytes(round(255 * min(1, max(0, .5 + 1.35 * (sum(v / 2 ** (k + 1) for k, v in enumerate(point)) - whole)))) for point in zip(*lines))
        yield line[-GUARD:] + line + line[:GUARD]


def main():
    inside = list(rows())
    picture = inside[-GUARD:] + inside + inside[:GUARD]
    side = INSIDE + 2 * GUARD

    def part(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    data = zlib.compress(b"".join(b"\0" + line for line in picture), 9)
    path = Path(__file__).parents[1] / "assets" / "noise.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 0, 0, 0, 0)) + part(b"IDAT", data) + part(b"IEND", b""))
    print(path, side, path.stat().st_size)


if __name__ == "__main__":
    main()
