"""The mountain of waste: a landfill in a valley, the two black streams which leave its foot, and the brook they threaten. Its relief is in landfill.py."""
import math

from .ruin import Ruin

SEED = 594
CLIMATE = "savanna"         # what grows and lives there, see flora.py
CAMP = {"fire": (140., 262.), "tents": ((132., 271., 1.9), (139., 275., 2.7), (146., 274., 3.4), (152., 270., 3.9), (129., 264., 1.5)), "depot": (159., 247.), "hut": (130., 248., 1.1),
        "rack": (165., 252., -2.6), "water": (136., 243., .4)}
LOOK = 160., 258.           # first point looked at
ENTRY = 4., 296.            # where newcomers enter the map
ROAD_WAY = (4., 300.), (40., 299.), (78., 292.), (102., 284.), (117., 272.)     # the road of the dust carts
ROAD_SOFT = range(9, 15)    # pieces which are too soft for a cart
POND = 306., 330.           # middle of the basin at the foot of the landfill
LEVEL = 30.                 # altitude of its water when it is full
SPRING = 302., 313.         # clean water, which comes out on the north bank
OUTLET_WAY = (306., 349.), (312., 366.), (330., 381.), (352., 389.)     # the brook
BROOK = (400., 399.), (450., 405.), (511., 410.)      # where it goes on, out of the land which is worked
STREAM_HELD = "scrap_wood", 4       # what holds the banks of a piece of it, and kg
STONE_BANKS = False         # no stream faced with stone
ASH = 3.                    # how grey the desert is: 3 for clay and trodden waste
SOWING = .40                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = False               # young plants die of thirst in a dry spell
SOILED = FUEL_DEPOT = None  # no soiled ground beside that of the mountain
SOILED_SIZE, LEAKS, EARTH = (6, 4), (), 16
HOIST = False               # no old tank
SLOPES = REFUGES = ()       # no slope to hold, no place where the forest is still alive
MOUNTAIN = 276., 224., 46., 16.5        # x and z of its middle, metres of its radius and of its height
MOUNTAIN_KG = 12000         # of waste in it
# where the black water comes out of its foot, then the way of the ditch which leads it to the basin
DITCHES = ((244., 262.), (262., 282.), (284., 310.)), ((318., 258.), (326., 284.), (322., 312.))
WILD = GAUGES = ()         # no wild cereals, no sluices, see cereals.py and river.py
ZONES, MEMORIAL, CRATERS, TRAIL_WAY = (), None, (), ()     # no closed zone, see zones.py, craters.py and trail.py
START_STOCK = {"scrap_wood": 40, "scrap_metal": 30, "gravel": 40}       # kg
START_PLACES = ("storage", 184., 268., math.pi),        # what already stands: kind, x, z, turn
START_KITS = 5              # mechanical kits
SEEDS = {"birch": 10, "bush": 10, "pine": 8, "spruce": 6, "oak": 6}     # brought by the founders
WASTE = {"mixed_waste": 1500, "scrap_wood": 250, "scrap_metal": 250}    # kg on the ground, beside the mountain
# x, z, radius, share: the camp, the road, the foot of the mountain in the west, then in the south
WASTE_SPOTS = ((172., 284., 16., .22), (100., 292., 14., .14), (212., 226., 18., .36), (262., 290., 18., .28))
WOOD_SPOTS = WASTE_SPOTS    # the same for the wood
ANNEXES = {"sorting_hall": (196., 205., 0.)}      # the hall used again opens there: x, z and turn

# any other ruin comes after them, for the numbers of the saved games
RUINS = (Ruin("sorting_hall", 196., 190.), Ruin("hauler", 206., 248., 2.3), Ruin("old_panels", 162., 214., .1), Ruin("office", 120., 214., .3), Ruin("loader", 236., 296., -2.4), Ruin("old_pump", 290., 346., .6),
         Ruin("heap", 214., 300.), Ruin("heap", 200., 316.), Ruin("heap", 226., 322.), Ruin("truck", 340., 276., .8), Ruin("drums", 346., 214., .9), Ruin("wreck", 262., 160., 1.3),
         *(Ruin("dead_tree", x, z, turn, size) for x, z, turn, size in ((106., 236., .4, 1.1), (92., 262., 2.1, .9), (118., 306., 4., 1.2), (160., 316., 1.2, .85), (152., 182., 5.1, 1.), (230., 152., 3.3, .8), (348., 338., 2.6, 1.1), (262., 356., .9, .95), (372., 250., 1.9, 1.05))))
