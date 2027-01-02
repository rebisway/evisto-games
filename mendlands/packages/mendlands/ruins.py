"""What the past has left on a land: machines, buildings and dead trees. Nobody walks through them."""
from .land import here

TREES = "dead_tree", "burnt_tree"     # wood like any other, once it is marked
# circles nobody walks through, from the middle of each kind: x, z, radius
SOLID = {"crusher": ((0, 0, 3.6),), "heap": ((0, 0, 4.4),), "silos": ((-2.4, -1.5, 2.4), (2.4, -1.5, 2.4), (-4.4, 3.4, 1.9), (-1., 3.8, 1.9), (1.8, 4.4, 1.6)),
         "conveyor": (*((0, z, 1.3) for z in range(-13, -4, 2)), (0, -4.4, 1.8), (0, 3.1, 1.8), (0, 11.2, 1.8)),
         "wreck": tuple((0, z, 1.5) for z in range(-10, 11, 2)), "excavator": ((0, 0, 2.6), (.9, 3., 1.3), (1.9, 5.4, 1.3)),
         "loader": ((0, 1.6, 1.9), (0, -1.4, 1.9), (0, 3.4, 1.5)), "truck": ((0, 2., 1.8), (0, 0, 1.6), (0, -2.4, 1.8)), "wagon": ((0, 0, 1.4),), "rolls": ((0, 0, 2.),), "drums": ((0, 0, 2.8), (5.6, 1.8, 2.6)),
         "dead_tree": ((0, 0, .55),), "burnt_tree": ((0, 0, .4),), **dict.fromkeys(("machine_hall", "sorting_hall", "lodging_hall"), tuple((x, z, 2.6) for x in (-10., -6., -2., 2., 6., 10.) for z in (-5., -1.5, 2., 4.8))), "foundry": ((0, 0, 4.9), (5.6, 0, 3.), *((-9.2, z, 2.) for z in (-5., 0., 5.)), (-5.2, 0, 1.4)),
         "old_mill": tuple((x, z, 1.5) for x in (-1.2, 1.2) for z in (-1.3, 1.3)), "sluice": ((0, 0, .7),), **dict.fromkeys(("old_barn", "forge", "school"), tuple((x, z, 1.9) for x in (-3.8, -1.3, 1.3, 3.8) for z in (-1.9, 1.9))), "cenotaph": ((0, 0, 1.2),), "hauler": ((0, 2., 1.5), (0, 0, 1.5), (0, -2.2, 1.5)), "chimney": ((0, 0, 3.),), "gasometer": ((0, 0, 7.4),), "portal": tuple((x, z, .7) for x in (-9.5, 9.5) for z in (-2., 0, 2.)), "old_panels": tuple((x, z, 1.5) for x in (-5.1, -1.7, 1.7, 5.1) for z in (-2.1, 2.1)),
         "sawmill": tuple((x, z, 1.5) for x in (-2.6, -.9, .9, 2.6) for z in (-3., -1.2, .9)), "old_pump": ((0, 0, .8),),
         "bucket_wheel": (*((x, z, 2.) for x in (-3.6, 0, 3.6) for z in (-3.5, 0, 3.5)), *((1., z, 2.2) for z in (21, 24, 27))),
         "office": tuple((x, z, 1.9) for x in (-4, -2, 0, 2, 4) for z in (-2.6, 0, 2.6)),
         "workshop": (*((side * 5.6, z, 1.1) for side in (-1, 1) for z in range(-7, 8, 2)), *((x, -7.6, 1.1) for x in range(-5, 6, 2)))}


def solid_circles(gone=()):
    """(x, z, radius) on the map of all of them but those whose numbers are in `gone`."""
    return tuple((*ruin.place(x, z), radius * ruin.scale) for n, ruin in enumerate(here.RUINS) if n not in gone for x, z, radius in SOLID[ruin.kind])
