"""What the past has left on a land: machines, buildings and dead trees. Nobody walks through them."""
from .land import here

TREES = "dead_tree", "burnt_tree"     # wood like any other, once it is marked
# circles nobody walks through, from the middle of each kind: x, z, radius
SOLID = {"crusher": ((0, 0, 3.6),), "heap": ((0, 0, 4.4),), "silos": ((-2.4, -1.5, 2.4), (2.4, -1.5, 2.4), (-4.4, 3.4, 1.9), (-1., 3.8, 1.9), (1.8, 4.4, 1.6)),
         "conveyor": (*((0, z, 1.3) for z in range(-13, -4, 2)), (0, -4.4, 1.8), (0, 3.1, 1.8), (0, 11.2, 1.8)),
         "wreck": tuple((0, z, 1.5) for z in range(-10, 11, 2)), "excavator": ((0, 0, 2.6), (.9, 3., 1.3), (1.9, 5.4, 1.3)),
         "loader": ((0, 1.6, 1.9), (0, -1.4, 1.9), (0, 3.4, 1.5)), "truck": ((0, 2., 1.8), (0, 0, 1.6), (0, -2.4, 1.8)), "wagon": ((0, 0, 1.4),), "rolls": ((0, 0, 2.),), "drums": ((0, 0, 2.8), (5.6, 1.8, 2.6)),
         "dead_tree": ((0, 0, .55),), "burnt_tree": ((0, 0, .4),), "sawmill": tuple((x, z, 1.5) for x in (-2.6, -.9, .9, 2.6) for z in (-3., -1.2, .9)), "old_pump": ((0, 0, .8),),
         "bucket_wheel": (*((x, z, 2.) for x in (-3.6, 0, 3.6) for z in (-3.5, 0, 3.5)), *((1., z, 2.2) for z in (21, 24, 27))),
         "office": tuple((x, z, 1.9) for x in (-4, -2, 0, 2, 4) for z in (-2.6, 0, 2.6)),
         "workshop": (*((side * 5.6, z, 1.1) for side in (-1, 1) for z in range(-7, 8, 2)), *((x, -7.6, 1.1) for x in range(-5, 6, 2)))}


def solid_circles(gone=()):
    """(x, z, radius) on the map of all of them but those whose numbers are in `gone`."""
    return tuple((*ruin.place(x, z), radius * ruin.scale) for n, ruin in enumerate(here.RUINS) if n not in gone for x, z, radius in SOLID[ruin.kind])
