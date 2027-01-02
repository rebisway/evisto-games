"""Nothing of the scenery stands in the way of the wagon, anywhere along the rails."""
import math
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "packages")]

from brassway.render.railway import hoist
from brassway.scenery import build
from brassway.sim.rail import MARGIN, Rail, WHEELBASE

CELL, STEP = 2., 0.15
SIDE, AHEAD, LOW, HIGH = 0.6, 0.92, 0.18, 1.45       # volume swept by the wagon and its gondola


def poses(track):
    """Places of the middle of the wagon: short of the buffers, and on the deck while the lift is down."""
    dead = {(edge.id, s) for edge, s in track.dead_ends()}
    for edge in track.edges.values():
        first, last = (WHEELBASE / 2 + MARGIN if (edge.id, s) in dead else WHEELBASE / 2 if edge.id == "deck" else 0.
                       for s in (0., edge.length))
        last = edge.length - last
        count = int((last - first) / 0.4) + 1
        for i in range(count + 1):
            point, yaw = edge.pose(first + (last - first) * i / count)
            yield edge.id, point, yaw


def cells(x0, x1, z0, z1):
    for i in range(int(x0 // CELL), int(x1 // CELL) + 1):
        for k in range(int(z0 // CELL), int(z1 // CELL) + 1):
            yield i, k


def samples(a, b, c):
    """Points spread over a triangle."""
    count = int(max(math.dist(a, b), math.dist(a, c), math.dist(b, c)) / STEP) + 1
    for u in range(count + 1):
        for v in range(count + 1 - u):
            yield tuple(p + (q - p) * u / count + (r - p) * v / count for p, q, r in zip(a, b, c))


class ClearanceTest(unittest.TestCase):
    def test_wagon_way_is_free(self):
        near = {}
        for pose in poses(Rail().track):
            x, _, z = pose[1]
            for cell in cells(x - AHEAD, x + AHEAD, z - AHEAD, z + AHEAD):
                near.setdefault(cell, []).append(pose)
        hits = {}
        for (material, _, _), vertices in build().batches.items():
            for i in range(0, len(vertices), 24):
                corners = [vertices[i + k:i + k + 3] for k in (0, 8, 16)]
                xs, ys, zs = zip(*corners)
                if max(xs) - min(xs) > 60:          # the sky
                    continue
                found = {p for cell in cells(min(xs), max(xs), min(zs), max(zs)) for p in near.get(cell, ())}
                found = [p for p in found if min(ys) < p[1][1] + HIGH and max(ys) > p[1][1] + LOW]
                if not found:
                    continue
                for point in samples(*corners):
                    for edge, (x, y, z), yaw in found:
                        dx, up, dz = point[0] - x, point[1] - y, point[2] - z
                        side, ahead = dx * math.cos(yaw) - dz * math.sin(yaw), dx * math.sin(yaw) + dz * math.cos(yaw)
                        if abs(side) < SIDE and abs(ahead) < AHEAD and LOW < up < HIGH:
                            hits.setdefault((edge, material), []).append(tuple(round(q, 1) for q in point))
        report = {key: (len(v), min(v), max(v)) for key, v in hits.items()}
        self.assertEqual({}, report)


class HoistClearanceTest(unittest.TestCase):
    def test_cables_and_weights_are_free(self):
        boxes = []
        for step in range(19):
            height = step * 0.25
            for x in hoist.CABLES:
                boxes.append(((x - 0.02, height + hoist.HOOK + 0.05, hoist.CABLE_Z - 0.02),
                              (x + 0.02, hoist.CABLE_TOP - 0.3, hoist.CABLE_Z + 0.02)))
            for x in hoist.WEIGHTS:
                y, z = hoist.weight_height(height), hoist.WHEEL[2]
                boxes.append(((x - 0.17, y - 0.3, z - 0.12), (x + 0.17, y + 0.3, z + 0.12)))
        hits = set()
        for vertices in build().batches.values():
            for i in range(0, len(vertices), 24):
                corners = [vertices[i + k:i + k + 3] for k in (0, 8, 16)]
                low, high = [min(v) for v in zip(*corners)], [max(v) for v in zip(*corners)]
                if high[0] - low[0] > 60:
                    continue
                near = [b for b in boxes if all(low[a] < b[1][a] and high[a] > b[0][a] for a in range(3))]
                for point in samples(*corners) if near else ():
                    if any(all(b[0][a] < point[a] < b[1][a] for a in range(3)) for b in near):
                        hits.add(tuple(round(v, 1) for v in point))
        self.assertEqual([], sorted(hits)[:12])


if __name__ == "__main__":
    unittest.main()
