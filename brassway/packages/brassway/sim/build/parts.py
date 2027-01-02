"""Definitions of the parts, as data. Lengths in metres, in the frame of the part: origin on its base."""
from collections import namedtuple

# `accepts`: the type of socket the part is fixed on, None for a part standing on the ground of a site
Part = namedtuple("Part", "id accepts size stock sockets")
Socket = namedtuple("Socket", "type at")

CHASSIS = Part("chassis", None, (1.2, 0.38, 1.6), 1,
               (Socket("axle", (0., 0., -0.45)), Socket("axle", (0., 0., 0.45)),
                Socket("beam", (0., 0.38, -0.66)), Socket("beam", (0., 0.38, 0.66))))
AXLE = Part("axle", "axle", (0.96, 0.36, 0.36), 2, ())
BEAM = Part("beam", "beam", (1.3, 0.08, 0.12), 2,
            (Socket("rod", (-0.6, 0.08, 0.)), Socket("rod", (0.6, 0.08, 0.))))
ROD = Part("rod", "rod", (0.08, 0.9, 0.08), 2, ())

# Settings in centimetres: (lowest, highest, step). A new part stands at the lowest
# Beam: the spread of the wheels under it. Rod: the height of its tip above the ground
SETTINGS = {"beam": (60, 100, 5), "rod": (140, 240, 10)}

PARTS = {part.id: part for part in (CHASSIS, AXLE, BEAM, ROD)}
