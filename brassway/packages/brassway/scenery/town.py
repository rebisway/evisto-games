"""Houses, dome, sky and trees that close the view."""
import math
from random import Random
from ..render.geometry import ASHLAR, BRASS, PLANKS, SKY, SLATE
from ..sim.level import LANDING
from .palette import GOLD, UP
from .foliage import foliage
from .houses import houses
from .lanterns import street_lamp


def town(b):
    """Houses, dome, trees and street furniture that close the view."""
    b.zone = "far"
    b.ball((0, 0, 0), 150., SKY, "#FFFFFF", 24)
    random = Random(7)
    houses(b)
    # Domed tower behind the station
    b.cylinder((-14, 0, 38), UP, 13., 3.2, ASHLAR, "#B7A484", 16)
    for i in range(12):
        a = math.tau * i / 12
        b.cylinder((-14 + 3.3 * math.cos(a), 9.5, 38 + 3.3 * math.sin(a)), UP, 3.4, 0.22, ASHLAR, "#CDBB98", 8)
    b.lathe((-14, 13, 38), UP, [(3.6 * math.sin(a * math.pi / 14), 3.5 * math.cos(a * math.pi / 14)) for a in range(8)],
            SLATE, "#5A7280", 20)
    b.lathe((-14, 16.6, 38), UP, ((0, 0.6), (1.2, 0.5), (1.9, 0.08), (3., 0.)), BRASS, GOLD, 12)
    # Trees over the walls
    for x, y, z in ((-13.5, 6.2, 1.5), (-13, 7., -2.), (-12.8, 8.5, 31.), (13.5, 7., 2.), (-6, 8.6, 42.5), (9, 8.8, 43)):
        b.cylinder((x, 0, z), UP, y - 1., 0.22, PLANKS, "#4E3524", 8)
        foliage(b, random, (x, y, z))
    b.zone = ""
    street_lamp(b, 4.6, 6.4)
    street_lamp(b, -3., 38.5, LANDING)
    street_lamp(b, 7.975, 38.075, LANDING)
    # Curb stones along the walls
    for x in (-11.95, 11.75):
        b.box((x, 0, -5), (x + 0.2, 0.14, 7.5), ASHLAR, "#B3A48C")
