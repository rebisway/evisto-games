"""Makes the animals: packages/mendlands/animals.bin, their meshes at three finenesses, and assets/animals.jpg, their coats. python tools/make_animals.py [names], or coats alone
Nothing but Python and Pillow. The volumes of animal_shapes.py are cut in small cells; each cell on the surface gives a point, which is brought exactly onto it."""
from array import array
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
from random import Random
import struct
import sys
import zlib

import animal_coats as coats
import animal_shapes as shapes

HERE = Path(__file__).parents[1]
FINENESSES = 1., 2.1, 4.4           # size of the cells of each mesh, against the finest
HAIRS = 6000                        # of the finest mesh
PARTS = 1000                        # the matters are told by this much on y, see shader_animals.py


def distance(volumes, x, y, z):
    """Metres to the surface, below 0 inside."""
    x, found = abs(x), 9.
    for kind, blend, v in volumes:
        if kind == "cone":
            ax, ay, az, ra, bx, by, bz, rb = v
            dx, dy, dz, px, py, pz = bx - ax, by - ay, bz - az, x - ax, y - ay, z - az
            long = dx * dx + dy * dy + dz * dz
            t = (px * dx + py * dy + pz * dz) / long if long > 1e-12 else 0.
            if long > 1e-12 and ra != rb:       # the true cone between two balls
                t += (rb - ra) / long * math.sqrt(max(0., (px * px + py * py + pz * pz) - t * t * long) / max(1e-9, 1 - (ra - rb) ** 2 / long)) if (ra - rb) ** 2 < .98 * long else 0.
            t = min(1., max(0., t))
            d = math.sqrt((px - t * dx) ** 2 + (py - t * dy) ** 2 + (pz - t * dz) ** 2) - ra - (rb - ra) * t
        else:
            px, py, pz = x - v[0], y - v[1], z - v[2]
            a, b, c = (px * v[3] + py * v[4] + pz * v[5]) / v[12], (px * v[6] + py * v[7] + pz * v[8]) / v[13], (px * v[9] + py * v[10] + pz * v[11]) / v[14]
            k0, k1 = math.sqrt(a * a + b * b + c * c), math.sqrt((a / v[12]) ** 2 + (b / v[13]) ** 2 + (c / v[14]) ** 2)
            d = k0 * (k0 - 1) / k1 if k1 > 1e-9 else -min(v[12:15])
        if kind == "cut":
            d = -d
            h = max(blend - abs(found - d), 0.) / blend
            found = max(found, d) + h * h * blend / 4
        elif d < found + blend:
            h = max(blend - abs(found - d), 0.) / blend
            found = min(found, d) - h * h * blend / 4
    return found


def box_of(volumes):
    low, high = [9.] * 3, [-9.] * 3
    for kind, _, v in volumes:
        for at, r in (((v[:3], v[3]), (v[4:7], v[7])) if kind == "cone" else ((v[:3], max(v[12:15])),)):
            for k in range(3):
                low[k], high[k] = min(low[k], at[k] - r), max(high[k], at[k] + r)
    return [-high[0], low[1], low[2]], high


def slope(volumes, x, y, z, e):
    d = [distance(volumes, x + a, y + b, z + c) - distance(volumes, x - a, y - b, z - c) for a, b, c in ((e, 0, 0), (0, e, 0), (0, 0, e))]
    long = math.sqrt(sum(v * v for v in d)) or 1.
    return d[0] / long, d[1] / long, d[2] / long


def surface(volumes, size):
    """(points, normals, triangles) of the surface, by cells of `size`."""
    low, high = box_of(volumes)
    low = [v - 2 * size for v in low]
    low[0] = -math.ceil(high[0] / size + 2) * size         # the same cells on both sides
    counts = [math.ceil((b - a) / size) + 3 for a, b in zip(low, high)]
    known, block = {}, 5
    reach = block * size * .87 + .02

    def value(i, j, k):
        key = i, j, k
        if key not in known:
            known[key] = distance(volumes, low[0] + i * size, low[1] + j * size, low[2] + k * size)
        return known[key]
    numbers, points = {}, []
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8) if bin(a ^ b).count("1") == 1]
    for bi in range(0, counts[0], block):
        for bj in range(0, counts[1], block):
            for bk in range(0, counts[2], block):
                middle = [low[n] + (v + block / 2) * size for n, v in enumerate((bi, bj, bk))]
                if abs(distance(volumes, *middle)) > reach:
                    continue
                for i in range(bi, bi + block):
                    for j in range(bj, bj + block):
                        for k in range(bk, bk + block):
                            corners = [value(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2)) for c in range(8)]
                            inside = sum(d < 0 for d in corners)
                            if not 0 < inside < 8:
                                continue
                            at, crossed = [0., 0., 0.], 0
                            for a, b in edges:
                                if (corners[a] < 0) != (corners[b] < 0):
                                    t = corners[a] / (corners[a] - corners[b])
                                    for n in range(3):
                                        at[n] += (a >> n & 1) + t * ((b >> n & 1) - (a >> n & 1))
                                    crossed += 1
                            numbers[i, j, k] = len(points)
                            points.append([low[n] + (v + at[n] / crossed) * size for n, v in enumerate((i, j, k))])
    triangles = []
    for i, j, k in numbers:
        for axis in range(3):
            end = [i, j, k]
            end[axis] += 1
            a, b = value(i, j, k), value(*end)
            if (a < 0) == (b < 0):
                continue
            u, w = (axis + 1) % 3, (axis + 2) % 3
            ring = []
            for du, dw in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
                cell = [i, j, k]
                cell[u] += du
                cell[w] += dw
                ring.append(numbers.get(tuple(cell)))
            if None in ring:
                continue
            if a < 0:
                ring.reverse()
            p, q, r, s = ring
            # the shorter diagonal
            if math.dist(points[p], points[r]) <= math.dist(points[q], points[s]):
                triangles += p, r, q, p, s, r
            else:
                triangles += p, s, q, q, s, r
    normals, e = [], .25 * size
    for at in points:
        for _ in range(3):
            n = slope(volumes, *at, e)
            d = max(-.6 * size, min(.6 * size, distance(volumes, *at)))
            at[:] = (p - d * v for p, v in zip(at, n))
        normals.append(slope(volumes, *at, max(.0008, .35 * size)))
    return points, normals, triangles


def flow(x, y, z, bones):
    """The way the hair lies: backwards and down, straight down on the legs."""
    return (0., -1., -.1) if y < bones["belly"] else (.12 if x > 0 else -.12, -.38, -1.)


def made(name):
    """(name, span, bones, [(vertices as 16 bits, normals as 8 bits, indices)]) of an animal."""
    body = shapes.ALL[name]()
    levels = []
    for level, coarser in enumerate(FINENESSES):
        where, facing, corners = array("h"), array("b"), array("H")

        def put(at, n, matter):
            where.extend((round(at[0] * 10000), round(at[1] * 10000), round(at[2] * 10000), matter))
            facing.extend(max(-127, min(127, round(127 * v))) for v in n)
            return len(where) // 4 - 1
        points, normals, triangles = surface(body.coat, body.fine * coarser)
        for at, n in zip(points, normals):
            put(at, n, 0)
        corners.extend(triangles)
        for matter, volumes in body.parts:
            smallest = min(min(v[3], v[7]) if kind == "cone" else min(v[12:15]) for kind, _, v in volumes)
            largest = max(max(v[3], v[7]) if kind == "cone" else min(v[12:15]) for kind, _, v in volumes)
            size = max(largest * .30, smallest * .8, .0006) * (1 + .55 * level)
            if level == 2 and matter in (3, 5) and largest < .004:
                continue
            first = len(where) // 4
            points_, normals_, triangles_ = surface(volumes, size)
            for at, n in zip(points_, normals_):
                put(at, n, matter)
            corners.extend(first + v for v in triangles_)
        if level == 0 and body.hair:
            rng = Random(name)
            for _ in range(HAIRS):
                t = 3 * rng.randrange(len(triangles) // 3)
                a, b = rng.random(), rng.random()
                if a + b > 1:
                    a, b = 1 - a, 1 - b
                three = triangles[t:t + 3]
                at = [points[three[0]][k] + a * (points[three[1]][k] - points[three[0]][k]) + b * (points[three[2]][k] - points[three[0]][k]) for k in range(3)]
                n = normals[three[0]]
                x, y, z = at
                head = z > body.bones["neck"][1] + body.bones["reach"] * .75 and "_fly" not in name and name != "stork"
                low = body.bones["belly"] > 0 and y < body.bones["belly"] * .62
                if low and y < .05 * (1 if body.fine > .006 else .3):
                    continue
                way = flow(x, y, z, body.bones)
                mane = body.mane(x, y, z) if getattr(body, "mane", None) and n[1] > (.80 if name == "warthog" else .30) else 0.
                if mane:
                    way = (.15 * rng.uniform(-1, 1), 1.1, -1.)
                d = sum(p * q for p, q in zip(way, n))
                way = [p - d * q for p, q in zip(way, n)]
                long = math.sqrt(sum(v * v for v in way)) or 1.
                lift = .95 if mane else .30
                way = [p / long + lift * q + .16 * rng.uniform(-1, 1) for p, q in zip(way, n)]
                size = body.hair * rng.uniform(.6, 1.2) * (6.5 * mane if mane else .38 if head else .5 if low else 1.)
                side = [way[1] * n[2] - way[2] * n[1], way[2] * n[0] - way[0] * n[2], way[0] * n[1] - way[1] * n[0]]
                long = math.sqrt(sum(v * v for v in side)) or 1.
                wide = size * (.045 if mane else .085)
                root = [p - .001 * q for p, q in zip(at, n)]
                first = len(where) // 4
                if first > 65000:
                    break
                for s in (-1, 1):
                    put([p + s * wide * q / long for p, q in zip(root, side)], n, 6 if mane else 0)
                put([p + size * q for p, q in zip(root, way)], n, 6 if mane else 0)
                corners.extend((first, first + 1, first + 2, first, first + 2, first + 1))
        levels.append((where.tobytes(), facing.tobytes(), corners.tobytes()))
    return name, body.span, body.bones, levels


def main(*names):
    path = HERE / "packages" / "mendlands" / "animals.bin"
    kept = {}
    if names and path.exists():
        raw = path.read_bytes()
        size = struct.unpack("<I", raw[:4])[0]
        for one in json.loads(raw[4:4 + size]):
            kept[one["name"]] = one, [raw[4 + size + a:4 + size + a + b] for a, b in one["levels"]]
    wanted = () if names == ("coats",) else names or tuple(shapes.ALL)
    with ProcessPoolExecutor() as pool:
        coats.sheet(pool, HERE / "assets" / "animals.jpg")
        for name, span, bones, levels in pool.map(made, wanted):
            sizes = [(len(w) // 8, len(i) // 6) for w, _, i in levels]
            print(name, " ".join(f"{v}/{t}" for v, t in sizes), flush=True)
            kept[name] = {"name": name, "span": span, "bones": bones, "sizes": sizes}, [zlib.compress(b"".join(level), 9) for level in levels]
    table, data = [], b""
    for name in shapes.ALL:
        one, levels = kept[name]
        one["levels"] = []
        for level in levels:
            one["levels"].append((len(data), len(level)))
            data += level
        table.append(one)
    head = json.dumps(table).encode()
    path.write_bytes(struct.pack("<I", len(head)) + head + data)
    print(len(data) // 1024, "ko")


if __name__ == "__main__":
    main(*sys.argv[1:])
