"""The rust works: a former steel plant on a plain, its halls, its yards of concrete, and the canal which served it. Its relief is in works.py."""
import math

from .ruin import Ruin

SEED = 342
CLIMATE = "riverside"       # what grows and lives there, see flora.py
CAMP = {"fire": (150., 262.), "tents": ((142., 271., 1.9), (149., 275., 2.7), (156., 274., 3.4), (162., 270., 3.9), (139., 264., 1.5)), "depot": (169., 247.), "hut": (140., 248., 1.1),
        "rack": (175., 252., -2.6), "water": (146., 243., .4)}
LOOK = 170., 258.           # first point looked at
ENTRY = 4., 296.            # where newcomers enter the map
ROAD_WAY = (4., 300.), (44., 299.), (84., 292.), (110., 284.), (126., 272.)     # the service road
ROAD_SOFT = range(9, 15)    # pieces which are too soft for a cart
POND = 300., 340.           # middle of the basin which the plant has left
LEVEL = 30.                 # altitude of its water when it is full
SPRING = 296., 323.         # the gate of its intake, on the north bank
OUTLET_WAY = (300., 359.), (306., 374.), (330., 388.), (372., 396.), (414., 400.)       # the canal
BROOK = (462., 404.), (511., 407.)      # where it goes on, out of the land which is worked
STREAM_HELD = "gravel", 6   # what holds the banks of a piece of it, and kg
STONE_BANKS = True          # they are faced with stone
ASH = 2.                    # how grey the desert is: 2 for slag and concrete
SOWING = .40                # chance of a grown plant to give a young one in a day, if the place is good
HARSH = False               # young plants die of thirst in a dry spell
SOILED = 222., 340.         # middle of the yard where the plant threw its oils
SOILED_SIZE = 8, 6          # pieces along x and z
LEAKS = ((-11., -6., 1.05, 7.5), (6., 7., 1., 8.), (13., -7., .95, 6.5), (-13., 9., .8, 5.))    # x, z, strength and reach of the old drums, from its middle
EARTH = 32                  # kg of soiled earth of a piece
FUEL_DEPOT = 198., 322., 1.6        # x, z and turn of what has soiled it
MOUNTAIN, MOUNTAIN_KG, DITCHES = None, 0, ()        # no landfill, see mountain.py and leachate.py
WILD = GAUGES = ()         # no wild cereals, no sluices, see cereals.py and river.py
HOIST = False               # no old tank
SLOPES = REFUGES = ()       # no slope to hold, no place where the forest is still alive
ZONES, MEMORIAL, CRATERS, TRAIL_WAY = (), None, (), ()     # no closed zone, see zones.py, craters.py and trail.py
START_STOCK = {"scrap_wood": 40, "scrap_metal": 30, "gravel": 40}       # kg
START_PLACES = ("craft_shop", 186., 272., math.pi),       # what already stands: kind, x, z, turn
START_KITS = 8              # mechanical kits
SEEDS = {"birch": 10, "bush": 10, "pine": 8, "spruce": 6, "oak": 6}     # brought by the founders
WASTE = {"mixed_waste": 3000, "scrap_wood": 400, "scrap_metal": 600}    # kg on the ground
# x, z, radius, share: the road, the yard of the halls, the sorting hall, the foundry, the basin
WASTE_SPOTS = ((112., 290., 15., .12), (262., 238., 26., .30), (318., 196., 20., .22), (352., 262., 24., .22), (270., 318., 18., .14))
WOOD_SPOTS = WASTE_SPOTS    # the same for the wood
# hall: where the part which is used again opens, x, z and turn
ANNEXES = {"machine_hall": (232., 229., 0.), "sorting_hall": (294., 229., 0.), "lodging_hall": (236., 279., math.pi)}

# any other ruin comes after them, for the numbers of the saved games
RUINS = (Ruin("machine_hall", 232., 214.), Ruin("sorting_hall", 294., 214.), Ruin("lodging_hall", 236., 294., math.pi), Ruin("foundry", 350., 232., -math.pi / 2), Ruin("office", 192., 204., .15),
         Ruin("chimney", 372., 210.), Ruin("gasometer", 384., 266.), Ruin("portal", 266., 256., math.pi / 2), Ruin("portal", 306., 256., math.pi / 2),
         Ruin("old_panels", 196., 236., .1), Ruin("old_pump", 284., 357., .6), Ruin("loader", 330., 292., 2.1), Ruin("heap", 322., 272.), Ruin("heap", 346., 286.),
         Ruin("conveyor", 330., 210., .4), Ruin("silos", 262., 186., .2), Ruin("drums", 316., 302., .5), Ruin("rolls", 352., 200., .9), Ruin("truck", 206., 262., 1.2), Ruin("wagon", 286., 262., .1), Ruin("wreck", 396., 300., .7),
         *(Ruin("dead_tree", x, z, turn, size) for x, z, turn, size in ((116., 236., .4, 1.1), (98., 262., 2.1, .9), (128., 306., 4., 1.2), (170., 316., 1.2, .85), (164., 208., 5.1, 1.), (212., 172., 3.3, .8), (338., 346., 2.6, 1.1), (256., 366., .9, .95))))
