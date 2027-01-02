"""The forgotten quarry: where everything is, in metres. Its relief is in terrain.py."""
import math

from .ruin import Ruin

SEED = 128
CLIMATE = "temperate"       # what grows and lives there, see flora.py
CAMP = {"fire": (55., 97.), "tents": ((48., 106., 1.9), (55., 109., 2.7), (62., 108., 3.4)), "depot": (73., 82.), "hut": (45., 84., 1.1), "rack": (79., 87., -2.6), "water": (50., 79., .4)}
LOOK = 66., 98.             # first point looked at
ENTRY = 4., 90.             # where newcomers enter the map, west of the camp
ROAD_WAY = (4., 128.), (34., 127.), (66., 124.), (92., 121.), (105.5, 116.5)      # from the edge of the map to the old quarry road
ROAD_SOFT = range(9, 19)    # pieces which are too soft for a cart
POND = 168., 56.            # middle of the pond
LEVEL = 32.7                # altitude of its water when it is full
SPRING = 164., 39.          # where the water comes out, on the north bank
OUTLET_WAY = (168., 75.), (172., 90.), (180., 106.), (190., 119.)      # buried, under the road to the wall of the pit
BROOK = False               # the outlet is a stream in the open
ASH = 0.                    # how grey the desert is
SOWING = .60                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = False               # young plants die of thirst in a dry spell
SOILED = 68., 152.          # middle of the soiled terrace, south of the road
FUEL_DEPOT = 70., 138.6, .12        # x, z and turn of what has soiled it
SOILED_SIZE = 6, 4          # pieces along x and z
LEAKS = ((-6.5, -3., 1.05, 5.25), (4., 3.5, .95, 5.5), (10.5, -5., .75, 4.25))    # x, z, strength and reach of the old drums, from its middle
EARTH = 16                  # kg of soiled earth of a piece
STONE_BANKS = False         # no stream faced with stone
START_PLACES = ()           # what already stands: kind, x, z, turn
START_KITS = 0              # mechanical kits
ANNEXES = {}                # no hall to use again, see halls.py
STREAM_HELD = "gravel", 6   # what holds a piece of the outlet, and kg
MOUNTAIN, MOUNTAIN_KG, DITCHES = None, 0, ()        # no landfill, see mountain.py and leachate.py
WILD = GAUGES = ()         # no wild cereals, no sluices, see cereals.py and river.py
HOIST = True                # the old tank lies at the foot of the cliff, see hoist.py
SLOPES = ()                 # slopes to hold, see slopes.py
REFUGES = ()                # where the forest is still alive
ZONES, MEMORIAL, CRATERS, TRAIL_WAY = (), None, (), ()     # no closed zone, see zones.py, craters.py and trail.py
START_STOCK = {"scrap_wood": 30, "scrap_metal": 12, "gravel": 12}       # kg
SEEDS = {"birch": 10, "bush": 10, "pine": 8, "spruce": 6, "oak": 6}     # brought by the founders
WASTE = {"mixed_waste": 1380, "scrap_wood": 200, "scrap_metal": 220}    # kg on the ground
# x, z, radius, share: access road, way down, workshop, loader, then most of it at the bottom of the pits
WASTE_SPOTS = ((92., 122., 15., .14), (124., 205., 16., .05), (432., 112., 20., .06), (392., 326., 17., .05),
               (205., 340., 42., .30), (198., 270., 32., .15), (345., 225., 34., .15), (390., 200., 30., .10))
WOOD_SPOTS = WASTE_SPOTS    # the same for the wood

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
