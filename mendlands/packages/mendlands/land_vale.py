"""The valley of seeds: a wide valley which was farmed, its stream from the north to the south, flat terraces beside it, an old mill, and in the
north three places where cereals still grow wild. Its relief is in vale.py."""
import math

from .ruin import Ruin

SEED = 731
CLIMATE = "mediterranean"   # what grows and lives there, see flora.py
CAMP = {"fire": (182., 268.), "tents": ((174., 277., 1.9), (181., 281., 2.7), (188., 280., 3.4), (194., 276., 3.9), (171., 270., 1.5)), "depot": (201., 253.), "hut": (172., 254., 1.1),
        "rack": (207., 258., -2.6), "water": (178., 249., .4)}
LOOK = 205., 262.           # first point looked at
ENTRY = 4., 296.            # where newcomers enter the map
ROAD_WAY = (4., 300.), (40., 298.), (80., 290.), (120., 284.), (148., 276.), (160., 271.)      # the way of the harvest carts
ROAD_SOFT = range(12, 18)   # pieces which are too soft for a cart
POND = 256., 160.           # middle of the lake
LEVEL = 30.                 # altitude of its water when it is full
SPRING = 252., 143.         # where the water comes out, on the north bank
OUTLET_WAY = (256., 179.), (262., 205.), (252., 235.), (250., 265.), (262., 295.), (272., 325.), (264., 355.), (258., 378.)     # the bed of the stream
BROOK = (250., 430.), (256., 511.)      # where it goes on, out of the land which is worked
STREAM_HELD = "scrap_wood", 4       # what holds the banks of a piece of it, and kg
STONE_BANKS = False         # no stream faced with stone
ASH = 0.                    # how grey the desert is
SOWING = .30                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = False               # young plants die of thirst in a dry spell
SOILED = FUEL_DEPOT = None  # no soiled ground
SOILED_SIZE, LEAKS, EARTH = (6, 4), (), 16
HOIST = False               # no old tank
SLOPES = ()                 # no slope to hold
MOUNTAIN, MOUNTAIN_KG, DITCHES = None, 0, ()        # no landfill, see mountain.py and leachate.py
REFUGES = (168., 116.), (318., 92.), (364., 168.)       # where the meadow is still alive
ALIVE = 16.                 # metres of a refuge
WILD = "einkorn", "emmer", "lentils"    # what grows wild in each of them, see cereals.py
GAUGES = (248.5, 150.), (268., 193.), (281., 322.)      # the old sluices of the valley, see river.py
ZONES, MEMORIAL, CRATERS, TRAIL_WAY = (), None, (), ()     # no closed zone, see zones.py, craters.py and trail.py
START_STOCK = {"scrap_wood": 60, "scrap_metal": 30, "gravel": 50, "organic_waste": 20, "scrap_glass": 10}       # kg
START_PLACES = ("storage", 214., 268., math.pi), ("garden", 196., 288., math.pi)        # what already stands: kind, x, z, turn
START_KITS = 3              # mechanical kits
SEEDS = {"birch": 8, "bush": 12, "pine": 4, "spruce": 4, "oak": 6}      # brought by the founders
WASTE = {"mixed_waste": 760, "scrap_wood": 900, "scrap_metal": 260}     # kg on the ground
# x, z, radius, share: the track, the farm, the silos, the other bank
WASTE_SPOTS = ((118., 284., 15., .28), (150., 222., 18., .32), (206., 316., 16., .22), (306., 268., 18., .18))
WOOD_SPOTS = ((150., 228., 24., .30), (126., 300., 20., .20), (214., 212., 20., .20), (306., 290., 24., .18), (300., 224., 18., .12))      # old fences and an orchard
ANNEXES = {"old_mill": (263.65, 321.14, .3218)}       # the mill used again stands there: x, z and turn

ORCHARD = tuple((312. + 11 * i, 226. + 11 * j) for j in range(4) for i in range(4))
# any other ruin comes after them, for the numbers of the saved games
RUINS = (Ruin("old_mill", *ANNEXES["old_mill"]), Ruin("old_pump", 238., 178., 2.2), Ruin("office", 140., 232., .4), Ruin("silos", 214., 330., 2.6), Ruin("truck", 132., 262., .9), Ruin("wagon", 176., 226., 2.1),
         *(Ruin("sluice", x, z, turn) for (x, z), turn in zip(GAUGES, (.2, .25, -.3))), Ruin("wreck", 342., 318., .6),
         *(Ruin("dead_tree", x + (n * 7 % 5 - 2) * .5, z + (n * 3 % 5 - 2) * .5, n * 1.7 % 6.2, .55 + .05 * (n * 5 % 4)) for n, (x, z) in enumerate(ORCHARD)),
         *(Ruin("dead_tree", x, z, turn, size) for x, z, turn, size in ((110., 236., .4, 1.1), (96., 268., 2.1, .9), (152., 186., 5.1, 1.), (222., 246., 3.3, .9), (232., 356., 2.6, 1.1), (290., 360., .9, .95), (206., 196., 1.9, 1.05))))
