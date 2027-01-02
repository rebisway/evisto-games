"""What carries the words, drawings without a word: boards, a torn poster, chalk, a plate, a label."""
import math

from ..scenery.palette import GOLD
from ..sim.documents import PAPERS, SIZES
from ..sim.drawings import DRAWINGS
from .geometry import BRASS, PAINT, PLANKS, Builder

SHEET, INK, BOARD, CHALK, FADED = "#EAD9AE", "#3A2A18", "#4E3521", "#E6E2D6", "#C9B487"
NORMALS = {"x+": (1., 0., 0.), "x-": (-1., 0., 0.), "z+": (0., 0., 1.), "z-": (0., 0., -1.)}


class Surface:
    """Flat things laid on a wall or a table: `u` to the right of the reader, `v` up, `d` out of it."""

    def __init__(self, paper):
        self.at, self.flat = paper.at, paper.way == "flat"
        self.normal = (0., 1., 0.) if self.flat else NORMALS[paper.way]
        if self.flat:           # the top of a sheet on a table lies away from its reader
            ahead = 1. if paper.at[0] > paper.stand[0] else -1.
            self.up, self.right = (ahead, 0., 0.), (0., 0., -ahead)
        else:
            self.up, self.right = (0., 1., 0.), (-self.normal[2], 0., self.normal[0])

    def point(self, u, v, d):
        return tuple(a + u * r + v * h + d * n for a, r, h, n in zip(self.at, self.right, self.up, self.normal))

    def shape(self, b, corners, d, material, color):
        b.face(tuple(self.point(u, v, d) for u, v in corners), self.normal, material, color)

    def patch(self, b, u, v, wide, high, d, material, color):
        w, h = wide / 2, high / 2
        self.shape(b, ((u - w, v - h), (u + w, v - h), (u + w, v + h), (u - w, v + h)), d, material, color)

    def stroke(self, b, points, thick, d, color):
        for (u0, v0), (u1, v1) in zip(points, points[1:]):
            long = math.hypot(u1 - u0, v1 - v0)
            if long < 1e-6:
                continue
            du, dv = (v1 - v0) / long * thick / 2, -(u1 - u0) / long * thick / 2
            self.shape(b, ((u0 + du, v0 + dv), (u1 + du, v1 + dv), (u1 - du, v1 - dv), (u0 - du, v0 - dv)), d, PAINT,
                       color)

    def drawing(self, b, name, wide, high, d, color):
        k = min(wide / 34, high / 24)
        for stroke, weight in DRAWINGS[name]:
            self.stroke(b, [(x * k, y * k) for x, y in stroke], 5. * k * weight * 0.045 + k * weight * 0.06, d, color)


def support(b, name, paper):
    surface, (wide, high) = Surface(paper), SIZES[paper.kind]
    kind, ink, sheet = paper.kind, INK, SHEET
    if kind == "board":
        surface.patch(b, 0, 0, wide, high, 0.004, PLANKS, BOARD)
        wide, high = wide - 0.16, high - 0.14
        surface.patch(b, 0, 0, wide, high, 0.007, PAINT, SHEET)
    elif kind == "poster":              # faded, its lower right torn away
        sheet = FADED
        surface.patch(b, 0, high * 0.11, wide, high * 0.78, 0.004, PAINT, sheet)
        for i, share in enumerate((0.8, 0.66, 0.5, 0.36, 0.22)):
            row = high * 0.044
            surface.patch(b, -wide * (1 - share) / 2, -high * 0.28 - row * (i + 0.5), wide * share, row, 0.004,
                          PAINT, sheet)
    elif kind == "plate":
        surface.patch(b, 0, 0, wide, high, 0.005, BRASS, GOLD)
    elif kind == "chalk":
        ink = CHALK
    else:
        surface.patch(b, 0, 0, wide, high, 0.004 if kind == "label" else 0.008, PAINT, sheet)
    surface.drawing(b, name, wide * 0.94, high * 0.92, 0.01, ink)
    if kind == "board":
        b.ball(surface.point(0, high / 2 - 0.03, 0.012), 0.012, BRASS, GOLD, 8)


class PapersView:
    def __init__(self, ui):
        builder = Builder()
        for name, paper in PAPERS.items():
            support(builder, name, paper)
        self.static = [draw for draw, _ in builder.upload(ui)]

    def draws(self, eye):
        for draw in self.static:
            yield {**draw, "params": (draw["params"][0], *eye), "shadow": False}
