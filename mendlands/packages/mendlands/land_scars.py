"""The scarred land: a plain where people fought long ago. Craters, a trench, zones which are still closed, three civil ruins of a village, and a place of memory.
Its relief is in scars.py."""
import math

from .ruin import Ruin

SEED = 887
CLIMATE = "steppe"          # what grows and lives there, see flora.py
CAMP = {"fire": (158., 262.), "tents": ((150., 271., 1.9), (157., 275., 2.7), (164., 274., 3.4), (170., 270., 3.9), (147., 264., 1.5)), "depot": (177., 247.), "hut": (148., 248., 1.1),
        "rack": (183., 252., -2.6), "water": (154., 243., .4)}
LOOK = 180., 258.           # first point looked at
ENTRY = 4., 296.            # where newcomers enter the map
ROAD_WAY = (4., 300.), (34., 296.), (62., 292.), (92., 290.), (116., 282.), (136., 270.)        # the way to the village
ROAD_SOFT = range(14, 20)   # pieces which are too soft for a cart
POND = 300., 330.           # middle of the pool
LEVEL = 30.                 # altitude of its water when it is full
SPRING = 296., 313.         # where the water comes out, on the north bank
OUTLET_WAY = (300., 349.), (306., 366.), (324., 380.), (350., 388.)     # the old ditch which drains it
BROOK = (400., 396.), (450., 402.), (511., 404.)      # where it goes on, out of the land which is worked
STREAM_HELD = "scrap_wood", 4       # what holds the banks of a piece of it, and kg
STONE_BANKS = False         # no stream faced with stone
ASH = 1.                    # how grey the desert is
SOWING = .30                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = False               # young plants die of thirst in a dry spell
SOILED = 236., 318.         # middle of the yard where fuel was kept
SOILED_SIZE = 8, 4          # pieces along x and z
LEAKS = ((-11., -4., 1.05, 6.5), (5., 4., 1., 7.), (14., -4., .9, 5.))      # x, z, strength and reach of the old drums, from its middle
EARTH = 28                  # kg of soiled earth of a piece
FUEL_DEPOT = 212., 306., 1.2        # x, z and turn of what has soiled it
HOIST = False               # no old tank
MOUNTAIN, MOUNTAIN_KG, DITCHES = None, 0, ()        # no landfill, see mountain.py and leachate.py
WILD = GAUGES = ()          # no wild cereals, no sluices, see cereals.py and river.py
# x, z and radius of each closed zone, see zones.py: on the way, towards the village, by the pool, in the east, then the place of memory
ZONES = (78., 282., 15.), (222., 228., 17.), (338., 312., 16.), (352., 212., 20.), (282., 152., 24.)
CORRIDORS = 0, 1            # those which close a way
MEMORIAL = 4                # the one which stays as it is
TRAIL_WAY = (259., 181.), (270., 187.), (288., 189.), (306., 184.), (317., 172.), (321., 155.)      # the path of memory, along its edge
# x, z, radius and depth of the craters which can be filled
CRATERS = (206., 288., 6.5, 1.5), (262., 268., 7.5, 1.7), (284., 250., 6.5, 1.4), (192., 204., 7., 1.6), (318., 270., 7., 1.5)
# middle of each bank to hold, and the direction which climbs; the last one is a stretch of the ditch, which is only studied
SLOPES = (330., 246., math.pi / 2), (166., 196., -math.pi / 2), (312., 372., -1.2)
REFUGES = (404., 262.), (120., 176.), (398., 358.)      # where trees are still alive, near the edge
ALIVE = 16.                 # metres of a refuge
START_STOCK = {"scrap_wood": 50, "scrap_metal": 40, "gravel": 60, "scrap_rubber": 6}        # kg
START_PLACES = ("storage", 196., 268., math.pi), ("garden", 168., 288., math.pi)        # what already stands: kind, x, z, turn
START_KITS = 7              # mechanical kits
SEEDS = {"birch": 10, "bush": 10, "pine": 8, "spruce": 6, "oak": 6}     # brought by the founders
WASTE = {"mixed_waste": 900, "scrap_wood": 500, "scrap_metal": 420}     # kg on the ground
# x, z, radius, share: the way, the village, the old camp, the plain
WASTE_SPOTS = ((112., 300., 15., .24), (252., 208., 15., .28), (236., 290., 16., .26), (304., 226., 18., .22))
WOOD_SPOTS = ((112., 302., 16., .24), (256., 212., 20., .36), (190., 312., 18., .22), (306., 224., 18., .18))
# the ruins used again: where a part of each opens, x, z and turn
ANNEXES = {"old_barn": (252., 233.5, math.pi), "forge": (272., 226., math.pi), "school": (246., 196., 0.)}

# any other ruin comes after them, for the numbers of the saved games
RUINS = (Ruin("old_barn", 252., 241., math.pi), Ruin("forge", 272., 233., math.pi), Ruin("school", 246., 188.), Ruin("loader", 214., 256., 1.9), Ruin("old_pump", 284., 346., .6),
         Ruin("heap", 226., 272.), Ruin("heap", 320., 290.), Ruin("heap", 184., 226.), Ruin("truck", 142., 292., 1.2), Ruin("wagon", 292., 212., .4), Ruin("old_panels", 196., 236., .1),
         Ruin("cenotaph", 282., 158.), Ruin("wreck", 366., 286., .7), Ruin("drums", 260., 304., .9),
         *(Ruin("dead_tree", x, z, turn, size) for x, z, turn, size in ((118., 232., .4, 1.1), (96., 252., 2.1, .9), (200., 176., 5.1, 1.), (232., 150., 3.3, .9), (310., 198., 2.6, 1.1), (330., 342., .9, .95), (262., 356., 1.9, 1.05), (150., 320., 1.2, .85),
                                                                        (276., 146., .7, .9), (291., 144., 3.9, 1.05), (270., 160., 2.9, .8))))
