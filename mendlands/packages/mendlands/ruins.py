"""What the quarry left behind: machines and buildings in ruin. Nobody walks through them."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Ruin:
    kind: str
    x: float
    z: float
    turn: float = 0.        # 0 looks towards +z
    scale: float = 1.

    def place(self, x, z):
        """Point of the map for a point given from the middle of the ruin."""
        s, c = self.scale * math.sin(self.turn), self.scale * math.cos(self.turn)
        return self.x + x * c + z * s, self.z + z * c - x * s


RUINS = (
    # the plant, at the bottom of the eastern pit
    Ruin("crusher", 398., 224., math.pi), Ruin("conveyor", 398., 206., math.pi), Ruin("heap", 398., 190.),
    Ruin("silos", 412., 178., -1.9), Ruin("conveyor", 380., 180., -.9), Ruin("heap", 366., 191.),
    # around it and on the way to the deep pit
    Ruin("truck", 418., 210., .5, 1.5), Ruin("rolls", 406., 228., .5), Ruin("wagon", 268., 246., .9), Ruin("wreck", 200., 250., .5), Ruin("excavator", 202., 207., -.7),
    Ruin("heap", 196., 216.), Ruin("bucket_wheel", 194., 316., math.pi + .2), Ruin("drums", 214., 282., .4),
    # on the plateau
    Ruin("office", 236., 78., .3), Ruin("loader", 398., 343., 2.5), Ruin("workshop", 442., 119., -2.15),
    # what is left of the trees. Any other ruin comes after them, for the numbers of the saved games
    *(Ruin("dead_tree", x, z, turn, size) for x, z, turn, size in ((124., 52., .4, 1.1), (138., 28., 2.1, .9), (201., 32., 4., 1.2), (214., 66., 1.2, .85), (133., 82., 5.1, 1.), (108., 34., 3.3, .8),
                                                                    (26., 62., 2.6, 1.15), (34., 150., .9, .95), (92., 148., 4.4, .8), (18., 104., 5.8, .9), (156., 14., 1.7, 1.), (228., 40., 3., 1.1))),
    Ruin("old_pump", 152., 72., .6))
# circles nobody walks through, from the middle of each kind: x, z, radius
SOLID = {"crusher": ((0, 0, 3.6),), "heap": ((0, 0, 4.4),), "silos": ((-2.4, -1.5, 2.4), (2.4, -1.5, 2.4), (-4.4, 3.4, 1.9), (-1., 3.8, 1.9), (1.8, 4.4, 1.6)),
         "conveyor": (*((0, z, 1.3) for z in range(-13, -4, 2)), (0, -4.4, 1.8), (0, 3.1, 1.8), (0, 11.2, 1.8)),
         "wreck": tuple((0, z, 1.5) for z in range(-10, 11, 2)), "excavator": ((0, 0, 2.6), (.9, 3., 1.3), (1.9, 5.4, 1.3)),
         "loader": ((0, 1.6, 1.9), (0, -1.4, 1.9), (0, 3.4, 1.5)), "truck": ((0, 2., 1.8), (0, 0, 1.6), (0, -2.4, 1.8)), "wagon": ((0, 0, 1.4),), "rolls": ((0, 0, 2.),), "drums": ((0, 0, 2.8), (5.6, 1.8, 2.6)),
         "dead_tree": ((0, 0, .55),), "old_pump": ((0, 0, .8),),
         "bucket_wheel": (*((x, z, 2.) for x in (-3.6, 0, 3.6) for z in (-3.5, 0, 3.5)), *((1., z, 2.2) for z in (21, 24, 27))),
         "office": tuple((x, z, 1.9) for x in (-4, -2, 0, 2, 4) for z in (-2.6, 0, 2.6)),
         "workshop": (*((side * 5.6, z, 1.1) for side in (-1, 1) for z in range(-7, 8, 2)), *((x, -7.6, 1.1) for x in range(-5, 6, 2)))}


def solid_circles(gone=()):
    """(x, z, radius) on the map of all of them but those whose numbers are in `gone`."""
    return tuple((*ruin.place(x, z), radius * ruin.scale) for n, ruin in enumerate(RUINS) if n not in gone for x, z, radius in SOLID[ruin.kind])
