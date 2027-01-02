"""The burnt forest: a valley with its stream, steep banks which the rain washes away, and three places where the trees are still alive.
Its relief is in valley.py."""
import math
from random import Random

from .ruin import Ruin

SEED = 216
CLIMATE = "mountain"        # what grows and lives there, see flora.py
CAMP = {"fire": (190., 265.), "tents": ((183., 274., 1.9), (190., 277., 2.7), (197., 276., 3.4), (203., 272., 3.9)), "depot": (208., 250.), "hut": (180., 252., 1.1),
        "rack": (214., 255., -2.6), "water": (185., 247., .4)}
LOOK = 200., 262.           # first point looked at
ENTRY = 4., 296.            # where newcomers enter the map
ROAD_WAY = (4., 300.), (40., 299.), (80., 291.), (120., 283.), (150., 275.), (165., 270.)      # an old track of the foresters
ROAD_SOFT = range(14, 20)   # pieces which are too soft for a cart
POND = 250., 170.           # middle of the pond
LEVEL = 30.                 # altitude of its water when it is full
SPRING = 246., 153.         # where the water comes out, on the north bank
OUTLET_WAY = (250., 189.), (252., 215.), (240., 245.), (236., 275.), (220., 305.), (205., 335.), (190., 365.), (180., 385.)     # the bed of the stream
BROOK = (165., 440.), (150., 511.)      # where it goes on, out of the land which is worked
ASH = 1.                    # how grey the desert is
SOWING = .15                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = True                # young plants die of thirst in a dry spell
SOILED = FUEL_DEPOT = None  # no soiled ground
SOILED_SIZE = 6, 4          # pieces along x and z
LEAKS = ((-6.5, -3., 1.05, 5.25), (4., 3.5, .95, 5.5), (10.5, -5., .75, 4.25))    # x, z, strength and reach of the old drums, from its middle
EARTH = 16                  # kg of soiled earth of a piece
STONE_BANKS = False         # no stream faced with stone
START_PLACES = ()           # what already stands: kind, x, z, turn
START_KITS = 0              # mechanical kits
ANNEXES = {}                # no hall to use again, see halls.py
STREAM_HELD = "scrap_wood", 4       # what holds the banks of a piece of it, and kg
MOUNTAIN, MOUNTAIN_KG, DITCHES = None, 0, ()        # no landfill, see mountain.py and leachate.py
WILD = GAUGES = ()         # no wild cereals, no sluices, see cereals.py and river.py
HOIST = False               # no old tank
# middle of each slope to hold, and the direction which climbs; the last one is a stretch of the stream, which is only studied
SLOPES = (306., 215., math.pi / 2), (202., 196., -math.pi / 2), (272., 300., math.pi / 2), (246., 232., -1.2)
REFUGES = (331., 152.), (186., 122.), (304., 352.)      # where the forest is still alive
ALIVE = 16.                 # metres of a refuge
ZONES, MEMORIAL, CRATERS, TRAIL_WAY = (), None, (), ()     # no closed zone, see zones.py, craters.py and trail.py
START_STOCK = {"scrap_wood": 30, "scrap_metal": 12, "gravel": 36}       # kg
SEEDS = {"birch": 8, "bush": 8, "pine": 4, "spruce": 0, "oak": 0}       # pioneers only: the others are in the refuges
WASTE = {"mixed_waste": 480, "scrap_wood": 2000, "scrap_metal": 220}    # kg on the ground
# x, z, radius, share: the track, the sawmill, a camp of the foresters, the other bank
WASTE_SPOTS = ((132., 281., 15., .35), (160., 226., 15., .30), (150., 205., 16., .15), (284., 258., 16., .20))
WOOD_SPOTS = ((150., 262., 22., .20), (160., 215., 30., .25), (262., 262., 26., .20), (210., 320., 28., .15), (300., 180., 26., .20))      # fallen trunks
SNAGS, APART = 96, 6.       # dead trees which still stand, and metres between two of them
GROVES = ((132., 196., 20., 16), (352., 246., 20., 14))      # x, z, radius and number of those which stand close together


def snags():
    """The dead trees: always the same ones, for the numbers of the saved games."""
    rng, found = Random(SEED), []
    ways = [*ROAD_WAY, *OUTLET_WAY, *BROOK]
    kept = [(CAMP["fire"], 34.), (POND, 36.), ((160., 236.), 13.), *((point, 20.) for point in REFUGES), *(((x, z), 12.) for x, z, _ in SLOPES)]

    def free(x, z):
        return (all(math.dist((x, z), (ruin.x, ruin.z)) > APART for ruin in found) and all(math.dist((x, z), point) > far for point, far in kept)
                and all(aside((x, z), a, b) > 9 for a, b in zip(ways, ways[1:]) if a != ROAD_WAY[-1] and a != OUTLET_WAY[-1]))

    def add(x, z):
        if free(x, z):
            found.append(Ruin("burnt_tree", round(x, 1), round(z, 1), round(rng.uniform(0, math.tau), 2), round(rng.uniform(.95, 1.75), 2)))
    for x, z, radius, count in GROVES:
        goal = len(found) + count
        while len(found) < goal:
            away, turn = radius * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            add(x + away * math.sin(turn), z + away * math.cos(turn))
    while len(found) < SNAGS:
        add(rng.uniform(70, 430), rng.uniform(50, 430))
    return found


def aside(point, a, b):
    """Metres from a point to the line between two others."""
    (x, z), dx, dz = point, b[0] - a[0], b[1] - a[1]
    t = min(1., max(0., ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)))
    return math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)


# any other ruin comes after them, for the numbers of the saved games
RUINS = (Ruin("sawmill", 160., 238., 1.2), Ruin("old_pump", 234., 186., .6), *snags())
