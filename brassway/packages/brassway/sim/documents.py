"""What is left in the station for the player to read: sheets, a torn poster, chalk, a plate, a label.
All of it stays where it is: reading keeps a copy in mind."""
from collections import namedtuple

# `at`: middle of the support. `way`: "flat" on a table, else the direction it faces. `kind`: what carries the words.
# `stand`: (x, floor, z) from where the scenarios of tests read it
Paper = namedtuple("Paper", "at way kind stand")

# The text is in the translations
PAPERS = {
    # station office
    "order": Paper((-10.8, 1.16, 13.5), "flat", "sheet", (-9.6, 0.25, 13.5)),
    "note": Paper((-11.795, 1.75, 15.35), "x+", "board", (-10.4, 0.25, 15.5)),
    "photo": Paper((-10.0, 1.75, 17.995), "z-", "board", (-10.0, 0.25, 16.6)),
    # the works and the street
    "sketch": Paper((10.9, 0.92, 13.9), "flat", "sheet", (9.8, 0., 13.9)),
    "plan": Paper((9.2, 1.75, 8.005), "z+", "board", (9.2, 0., 9.6)),
    "label": Paper((7.995, 0.55, 27.5), "x-", "label", (6.7, 0., 27.5)),
    "hours": Paper((-9.3, 1.65, 5.995), "z-", "poster", (-9.3, 0., 4.4)),
    "joint": Paper((6.9, 1.55, 29.995), "z-", "plate", (6.9, 0., 28.6)),
    # office of the high hangar
    "register": Paper((-10.8, 5.42, 37.8), "flat", "sheet", (-9.6, 4.5, 37.8)),
    "waybill": Paper((-9.0, 6.15, 36.205), "z+", "board", (-9.0, 4.5, 37.6)),
    "saddles": Paper((-9.0, 6.15, 39.795), "z-", "chalk", (-9.0, 4.5, 38.4)),
}
NEAR = 3.                       # metres beyond which an open paper is put down


# Width and height of each kind of support
SIZES = {"sheet": (0.5, 0.62), "board": (1.0, 1.1), "poster": (0.9, 1.25), "chalk": (1.3, 0.95), "plate": (0.75, 0.6),
         "label": (0.7, 0.55)}


def half(paper):
    """Half sizes of the box aimed at, on each axis."""
    wide, high = (side / 2 for side in SIZES[paper.kind])
    return {"f": (high, 0.02, wide), "x": (0.02, high, wide), "z": (wide, high, 0.02)}[paper.way[0]]


BOXES = {name: (tuple(c - h for c, h in zip(p.at, half(p))), tuple(c + h for c, h in zip(p.at, half(p))))
         for name, p in PAPERS.items()}
