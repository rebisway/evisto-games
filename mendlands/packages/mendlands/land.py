"""The land which is played. `here` holds its constants: those of its own module, then what follows from them.
enter() changes it, always before the world is made: nothing keeps a copy of these values."""
from importlib import import_module
import math

LANDS = "quarry", "forest", "works", "landfill", "vale", "scars"      # in the order of the campaign
PIECE = 4.                      # metres of a piece of a road or of a stream

KITS = {"workshop": 2, "office": 0, "truck": 0, "wagon": 0, "foundry": 1, "machine_hall": 1, "sorting_hall": 1, "lodging_hall": 0, "old_barn": 0, "forge": 1, "school": 0}     # ruins with something left in them: mechanical kits


class Land:
    """Everything in capitals comes from the module land_<name>.py, or from derive()."""
    name = None


here = Land()


def pieces(way):
    """[(x, z, heading)] of the middle of each piece of a way."""
    found, left = [], PIECE / 2
    for (ax, az), (bx, bz) in zip(way, way[1:]):
        long = math.dist((ax, az), (bx, bz))
        while left < long:
            found.append((ax + (bx - ax) * left / long, az + (bz - az) * left / long, math.atan2(bx - ax, bz - az)))
            left += PIECE
        left -= long
    return found


def camp(fire, tents, depot, hut, rack, water):
    """What stands in the first camp. An angle of 0 looks towards +z."""
    x, z = fire
    logs = tuple((x + 2.3 * math.sin(a), z + 2.3 * math.cos(a), a + math.pi) for a in (.4, 2.2, 4.4))
    found = {"FIRE": fire, "TENTS": tents, "DEPOT": depot, "HUT": hut, "RACK": rack, "WATER": water,
             "HOME": (depot[0] - 1, depot[1] + 6),          # in front of the depot: tools and loads are taken and left there
             "BARROWS": tuple((depot[0] + 4.8 + 1.1 * n, depot[1] + 1.6, .15 * (n % 2)) for n in range(4)),     # where those nobody uses are left
             "CASK": (x + 3.1, z + .9),                     # of drinking water
             "FILTER": (water[0] + 2.2, water[1] + .9),     # beside the barrels
             "COOK": (x - .24, z - 1.48),                   # where one works at the fire
             "LOGS": logs,
             # the middle of each log, then both sides of it
             "SEATS": tuple((a - side * math.cos(turn), b + side * math.sin(turn), turn) for side in (0., -.55, .55) for a, b, turn in logs),
             "BEDS": tuple((a + 1.2 * math.sin(turn), b + 1.2 * math.cos(turn), turn) for a, b, turn in tents)}
    # x, z and radius of what nobody walks through
    found["CAMP_SOLID"] = ((*hut[:2], 3.2), (*depot, 3.6), (*fire, .9), (*rack[:2], .9), (*water[:2], 1.2), (*found["CASK"], .5), (*found["FILTER"], .6))
    return found


def soiled(middle, columns, rows, side):
    """[(x, z)] of the middle of each piece of the soiled ground, row by row; none without any."""
    if middle is None:
        return []
    return [(middle[0] + side * (i - (columns - 1) / 2), middle[1] + side * (j - (rows - 1) / 2)) for j in range(rows) for i in range(columns)]


def enter(name):
    """Go to another land."""
    if name not in LANDS:
        raise ValueError("Unknown land")
    if here.name == name:
        return
    module = import_module(f".land_{name}", __package__)
    values = {key: value for key, value in vars(module).items() if key.isupper()}
    values |= camp(**values.pop("CAMP"))
    values["ROAD_PIECES"], values["OUTLET"] = pieces(values["ROAD_WAY"]), pieces(values["OUTLET_WAY"])
    values["OUTFLOW"] = values["OUTLET_WAY"][-1]
    values["SOILED_SPOTS"] = soiled(values["SOILED"], *values["SOILED_SIZE"], 5.)
    ruins = values["RUINS"]
    values["HEAPS"] = tuple(n for n, ruin in enumerate(ruins) if ruin.kind == "heap")       # of rubble
    values["SEARCHED"] = {n: KITS[ruin.kind] for n, ruin in enumerate(ruins) if ruin.kind in KITS}
    vars(here).clear()
    vars(here).update(values, name=name)


enter(LANDS[0])
