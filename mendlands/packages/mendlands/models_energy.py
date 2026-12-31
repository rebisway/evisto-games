"""Model of the solar roof: recovered glass over dark cells on a frame of scrap, and the box of its batteries."""
import math

from .models_yard import FEET, stakes
from .shapes import Shape

LEAN = .52                  # radians from flat, towards the front


def stakes_solar():
    return stakes(2.7, 1.6)


def solar():
    shape = Shape()
    s, c = math.sin(LEAN), math.cos(LEAN)

    def at(x, along, over=0.):
        """A point of the slope: metres along it from its middle, and above it."""
        return x, 1.35 - along * s + over * c, along * c + over * s
    for x in (-2.45, 0, 2.45):
        for along in (-1.35, 1.35):
            _, y, z = at(x, along)
            shape.bar((x, FEET, z), (x, y - .04, z), .045, "rust", 10, 1.1)
        shape.beam(at(x, -1.62, -.05), at(x, 1.62, -.05), .08, "steel", .9)
        _, y, z = at(x, -1.35)
        shape.bar((x, .15, at(x, 1.35)[2]), (x, y - .25, z), .022, "rust", 8)
    for along in (-1.1, 0, 1.1):
        shape.beam(at(-2.62, along, -.01), at(2.62, along, -.01), .06, "steel", .8)
    for i in range(5):              # panels, each a frame, its cells and its glass
        for j in range(3):
            x, along = -2.12 + 1.06 * i, -1.08 + 1.08 * j
            shape.box(at(x, along, .045), (1.01, .035, 1.03), "tin", (0, LEAN, 0), .95 + .05 * ((i + j) % 3))
            for n in range(3):
                for m in range(3):
                    shape.box(at(x - .31 + .31 * n, along - .315 + .315 * m, .068), (.285, .012, .29), "blue" if (i * 5 + j * 3) % 7 else "glass", (0, LEAN, 0), .42 + .05 * ((n + m + i) % 3))
    # the batteries, in a box in front of a post
    shape.box((1.75, .42, 1.42), (.95, .62, .42), "green_paint", tone=1.05)
    shape.box((1.75, .75, 1.42), (1.02, .05, .50), "tin", (0, .06, 0))
    for x in (1.46, 1.75, 2.04):
        shape.box((x, .44, 1.635), (.20, .34, .02), "soot")
        shape.box((x, .52, 1.65), (.10, .05, .02), "yellow_paint", tone=1.2)
    shape.bar((1.75, .75, 1.35), at(1.75, .9, -.02), .018, "soot", 8)
    return shape
