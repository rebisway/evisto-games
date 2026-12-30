"""The ten missions of the third campaign, as data for the shared objectives."""

import math

from .building import FLOOR, OBJECTS, STRIPS, WALL, Build, column
from .models import GOLD
from .orma_missions import Mission, area, center, drawn, grid
from .puzzles import Beam, Gears, Melody, Pipes, Web
from .realms import (AIR, BED, CAVE_DOOR, EARTH, EMBER, ESSENCE, FIRE, FLOODED, GATE, HALL, HALL_DOOR, HEARTH, LIFE,
                     LIGHT, MAZE_DOORS, METAL, PEDESTALS, QUARTZ, SHADOW, STAIR, TIME, TIME_DOOR, UNITY, VAULT_DOOR,
                     WATER, ages, elevation)
from .realms_items import ESSENCES
from .realms_models import ELEMENTS
from .realms_puzzles import (Ages, Bloom, Flight, Match, Maze, Pairs, Pour, Rays, Seek, Silhouettes, Slide, Sweep,
                             Swing, Trail)
from .rigs import Loads, Rig
from .tasks import Dial, Dials, Hold, Order, Route, Spots, Tend
from .voxels import BRONZE, CANOPY, DARK, FRAME, GLASS, GROUND, HULL, HUMUS, PAD, RELIC, SOLAR


def places(site):
    """Cell of the first free level at an offset from a site."""
    def at(x, z, level=1):
        a, b = site[0]+x, site[1]+z
        return a, elevation(a, b)+level, b
    return at


def opening(site, cells, material=None):
    """Blocks to change, given from a site."""
    return [((site[0]+x, GROUND+y, site[1]+z), material) for x, y, z in cells]


def won(index):
    return {f"{ESSENCES[index]} essence": 1}


def earth():
    at, middle = places(EARTH), center(EARTH)
    x0, z0 = EARTH[0], EARTH[1]+6

    def dolmen(build):
        pillars = build.tiles("pillar")
        return (("Pillars", min(4, len(pillars)), 4), ("Covered rune", int((x0, z0) in build.tiles("lintel")), 1))

    def plan(build):
        for x in (-2, 2):
            for z in (0, 2):
                yield "pillar", column(x0+x, z0+z)
        for z in (0, 2):
            yield "lintel", [(x0+x, FLOOR+WALL, z0+z) for x in range(-2, 3)]

    return Mission("C01", "C01 - Earth", EARTH, [
        Order("Tell the three rocks of the quarry apart", "Each layer has its own grain.",
              "Touch the wide blocks, then the grains, then the thin layers.",
              ((at(15, 1), "sheet"), (at(18, 6), "coarse"), (at(14, 12), "medium")), (1, 2, 0), at(11, 18)),
        Spots("Make a stone pickaxe and a maul", "The workbench bears the print of both tools.",
              "Pick up two stones and two shafts, then press E / Y twice at the workbench.",
              cells=(at(18, -9), at(20, -4), at(11, -6), at(14, -7)), item=("stone", "stone", "wood", "wood"),
              station=at(11, -1), presses=2, cost={"stone": 1, "wood": 1}, gives={"stone pickaxe": 1, "maul": 1}),
        Spots("Free three fossils with a soft tool", "The site chest holds a brush.",
              cells=(at(-10, -4), at(-16, -6), at(-20, -5), at(-15, 0)), item=("brush", "fossil", "fossil", "fossil"),
              ordered=True, **drawn("fossil")),
        Seek("Find three crystals of earth", "They breathe slowly. Their light is stronger from up close.",
             "Walk around the edge of the site until light rises from the ground.",
             (at(-23, 7), at(20, 14), at(12, -21)), item="earth crystal", light=ESSENCE),
        Build("Raise a dolmen over the engraved rune", "Pillars carry the slab. The rune must lie in its shade.",
              "Press N until the dolmen is complete.", area(EARTH, -4, 3, 4, 11), ("pillar", "lintel"), dolmen, plan,
              looks={"lintel": RELIC}),
        Order("Wake the four runes", "The dolmen tells their order, from left to right.",
              "Circle, dot, square, diamond.",
              ((at(-11, -11), "square"), (at(-10, 1), "circle"), (at(9, -10), "diamond"), (at(10, -3), "one")),
              (1, 3, 0, 2), at(0, -5)),
        Loads("Balance the great scales", "Count the studs: both sides must weigh the same.",
              "Push five on one side, three and two on the other.",
              Rig("scales", "balance", middle(-13, 9),
                  ((at(-16, 15), 5), (at(-13, 16), 3), (at(-10, 15), 2), (at(-13, 4), 4)),
                  ((at(-16, 8), -1), (at(-16, 11), -1), (at(-10, 8), 1), (at(-10, 11), 1)), 0, 3)),
        Spots("Set the slab on its bearings", "The scales have freed the bolt of the cave.",
              cells=(at(-6, -12), at(0, -13)), item=("slab", None), ordered=True, look="fit", takes={"slab": 1},
              outcome=lambda story: opening(EARTH, CAVE_DOOR)),
        Spots("Mend the altar of the cave", "Each setting ends a crack of the rock.",
              cells=(at(-2, -18), at(2, -18), at(-2, -21)), takes={"earth crystal": 3}, desk=True, **drawn("crystals")),
        Hold("Receive the essence of Earth", "Lay your hand on the middle of the altar.",
             "Press E / Y at the altar, then wait for the five lamps.", at(1, -21), 6., gives=won(0)),
    ])


def water():
    at = places(WATER)
    x0, x1, z0, z1 = BED
    west, east = WATER[0]+x0, WATER[0]+x1
    north, south = WATER[1]+z0, WATER[1]+z1

    def dam(build):
        """Water poured in the west of the river bed must not reach its east."""
        stones = build.tiles("dam")
        found = {(west, z) for z in range(north, south+1)}-stones
        queue = list(found)
        while queue:
            x, z = queue.pop()
            for cell in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
                if cell not in found and cell not in stones and west <= cell[0] <= east and north <= cell[1] <= south:
                    found.add(cell)
                    queue.append(cell)
        return ("Dam stones", min(5, len(stones)), 5), ("Closed river", int(all(x < east for x, _ in found)), 1)

    def plan(build):
        for z in range(north, south+1):
            yield "dam", [(WATER[0]-12, FLOOR, z)]

    return Mission("C02", "C02 - Water", WATER, [
        Trail("Follow the damp stones up to the spring", "Drops fall where the next stones lie.",
              "Go from drop to drop.", (at(-9, 14), at(-2, 16), at(6, 13), at(12, 16), at(18, 11)), "drops"),
        Spots("Make three watertight jars", "The clay of the bank fills three moulds.",
              "Pick up three clays, then press E / Y three times at the potter's table.",
              cells=(at(22, 6), at(20, 2), at(16, 6)), item="clay", station=at(12, 8), presses=3, cost={"clay": 1},
              product="clay jar"),
        Build("Close the dry river with a dam", "The banks are five blocks apart. Water slips through any gap.",
              "Press N until the dam is complete.", area(WATER, x0, z0, x1, z1), ("dam",), dam, plan),
        Pipes("Lead the water to both fields", "Each field shows a grey lamp until it is served.",
              "Start from the spring: turn each piece until the water goes on.",
              grid(at, (-13, -10, -7), (-6, -3, 0)),
              (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (2, 1)), ((2, 1), (2, 2)), ((1, 1), (0, 1)), ((0, 1), (0, 2))),
              ((0, 0), 2), (((2, 2), 0), ((0, 2), 0)), (1, 2, 1, 3, 1, 2, 1, 0, 3)),
        Spots("Filter the cloudy water", "First hold the mud back, then purify.",
              "Pick up the sand and the charcoal, then press E / Y twice at the filter.",
              cells=(at(-22, -1), at(-20, 5)), item=("sand filter", "charcoal bed"), station=at(-15, 7), presses=2,
              gauges=(at(-12, 7), (18, 14, 10, 6, 2), 2, 20), takes={"sand filter": 1, "charcoal bed": 1}),
        Pour("Share the water between the three basins", "Two are equal, and twice the third.",
             "Second into third, third into first, again; begin by filling the second.",
             (at(-4, 5), at(-1, 8), at(3, 8)), (10, 5, 4), (10, 0, 0), (4, 2, 4), at(7, 6)),
        Dials("Match the three discs with their reflection", "The golden arrow lies under the water.",
              "Turn each grey arrow until it lies above the golden one.",
              [Dial(at(x, -4), start, goal, 4, style="arrow", name="Disc") for x, start, goal in
               ((8, 2, 0), (13, 3, 1), (18, 1, 3))]),
        Spots("Make a breathing tube for the flooded passage", "Two reeds and a jar hold enough air.",
              "Pick up both reeds, then press E / Y at the table by the temple.",
              cells=(at(17, -10), at(21, -12)), item="strut", station=at(14, -8), cost={"strut": 2, "clay jar": 1},
              product="breathing tube",
              outcome=lambda story: opening(WATER, [(7, y, -13) for y in (1, 2)])),
        Spots("Set three spring stones in the fountain", "Swim through the passage. The stones shine in the hall.",
              cells=(at(4, -21), at(10, -21), at(4, -19), at(7, -20)), item=("spring stone",)*3+(None,), ordered=True,
              look="fit", takes={"spring stone": 3}),
        Hold("Receive the essence of Water", "The basin of the hall must stay full.",
             "Press E / Y at the basin, then wait for the five lamps.", at(9, -19), 6., gives=won(1)),
    ])


def fire():
    at = places(FIRE)
    hearth = {(FIRE[0]+x, FIRE[1]+z) for x, z in HEARTH}
    ring = {(x+a, z+b) for x, z in hearth for a in (-1, 0, 1) for b in (-1, 0, 1)}-hearth

    def furnace(build):
        bricks = build.tiles("firebrick") & ring
        free = {cell for cell in ring-bricks
                if any((cell[0]+a, cell[1]+b) in hearth for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        return ("Firebricks around the hearth", min(8, len(bricks)), 8), ("Opening", min(1, len(free)), 1)

    def plan(build):
        front = FIRE[0]+HEARTH[0][0], FIRE[1]+HEARTH[0][1]-1
        for x, z in sorted(ring-{front}):
            yield "firebrick", [(x, FLOOR, z)]

    return Mission("C03", "C03 - Fire", FIRE, [
        Route("Walk the marked basalt path", "Dark rock bears you, bright rock burns.",
              "Pass the golden beacons in order.", (at(-12, 7), at(-2, 8), at(3, 0), at(2, -9), at(0, -18))),
        Spots("Make a heat suit from three plates", "The plates lie by the entrance.",
              "Pick up the three plates, then press E / Y at the workbench.",
              cells=(at(-12, 18), at(-5, 18), at(-1, 22)), item="refractory plate", station=at(-10, 11),
              cost={"refractory plate": 3}, product="heat suit"),
        Spots("Break six blocks of obsidian", "The black veins line the old flows.",
              cells=(at(-9, -14), at(-9, -6), at(-4, -8), at(-4, -21), at(6, -12), at(6, -20)), item="obsidian", amount=1),
        Build("Build a furnace around the hearth", "Eight bricks keep the heat in. The fire needs a mouth.",
              "Press N until the furnace is complete.", area(FIRE, 13, 7, 20, 13), ("firebrick",), furnace, plan),
        Dials("Melt three measures of glowing alloy", "The crucible shows the measures of the recipe in gold.",
              "Four measures of obsidian, two of red ore, then press E / Y three times.",
              [Dial(at(9, 6), 1, 4, 6, name="Obsidian"), Dial(at(12, 4), 5, 2, 6, name="Red ore")], confirm=at(15, 6),
              presses=3, product="glowing alloy", takes={"obsidian": 6}),
        Pipes("Lead the heat from the chimney to the altar", "The heat follows an unbroken pipe.",
              "Start from the red mouth: turn each piece until the heat goes on.",
              grid(at, (-22, -19, -16), (-9, -6, -3)),
              (((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 2)), ((1, 1), (1, 0)), ((1, 0), (2, 0)),
               ((1, 2), (2, 2))),
              ((0, 0), 2), (((2, 0), 1), ((2, 2), 1)), (1, 3, 2, 2, 1, 0, 3, 1, 2), kind="heat"),
        Order("Light the four braziers", "The flames of the board count the braziers.",
              "Two, four, one, three.",
              ((at(-14, 1), "one"), (at(-17, 5), "two"), (at(-21, 9), "three"), (at(-13, 11), "four")), (1, 3, 0, 2),
              at(-24, 3)),
        Order("Cast the sceptre in its mould", "Only one mould is long. Then pour, then cool.",
              "Touch the arrow, the flame, then the drop.",
              ((at(0, 5), "square"), (at(3, 6), "up"), (at(6, 9), "drop"), (at(-2, 11), "circle"), (at(5, 13), "flame")),
              (1, 4, 2), at(1, 14), item="sceptre", takes={"glowing alloy": 3}),
        Spots("Open the heat lock with the sceptre", "Aim at the red flame of the lock.",
              cells=(at(16, -7),), desk=True, look="fit",
              outcome=lambda story: opening(FIRE, [(16, y, -9) for y in (1, 2)])),
        Web("Steady the heat and receive the essence of Fire", "The hearth heats, the valve cools: each moves the other gauge.",
            "Raise the hearth four times and open the valve three times.",
            [Dial(at(14, -12), 40, 65, 100, name="Hearth", style="gauge"),
             Dial(at(18, -12), 65, 40, 100, name="Valve", style="gauge")],
            ((10, 5), (-5, -15)), "One of the gauges is at its limit.", hold=6., gives=won(2)),
    ])


def air():
    at = places(AIR)
    return Mission("C04", "C04 - Air", AIR, [
        Spots("Gather six feathers in the empty nests", "The nests lie along the edges.",
              cells=(at(-22, 4), at(-20, -6), at(-13, -17), at(9, -22), at(22, -3), at(18, 12)), item="plume"),
        Spots("Make a sail with the feathers", "The loom holds a triangular frame.",
              cells=(at(12, 17),), item="wooden frame", station=at(6, 15), cost={"plume": 4, "wooden frame": 1}, product="wing"),
        Spots("Build a windmill with four blades", "Opposite blades balance the wheel.",
              "Press E / Y four times at the foot of the mill.",
              cells=(at(17, -10),), per=4, desk=True, look="fit"),
        Spots("Read the wind at three stations", "The vanes turn with the rising stream.",
              cells=(at(-13, -9), at(11, -2), at(-9, 21)), **drawn("vane")),
        Dials("Turn both turbines to face the wind", "The golden arrow points at the wind.",
              "Turn each grey arrow until it lies above the golden one.",
              [Dial(at(13, 7), 3, 1, 4, style="arrow", model="turbine", name="Turbine"),
               Dial(at(20, 5), 0, 2, 4, style="arrow", model="turbine", name="Turbine")]),
        Spots("Assemble the glider", "Both sides must match, and a rudder must follow.",
              "Pick up the frame and the rudder, then press E / Y at the ramp.",
              cells=(at(-15, 9), at(-5, 5)), item=("wooden frame", "rudder"), station=at(1, 14),
              cost={"wooden frame": 1, "rudder": 1, "wing": 1}, product="glider"),
        Flight("Fly through the four rings", "The stream of light joins the rings.",
               "Press E / Y at the ramp, then fly from ring to ring.",
               ((AIR[0]+14, GROUND+16, AIR[1]+26), (AIR[0]+36, GROUND+24, AIR[1]-4), (AIR[0]+8, GROUND+28, AIR[1]-30),
                (AIR[0]-18, GROUND+14, AIR[1]-6)), "drone", at(0, 10), reach=3.4),
        Melody("Answer the bells of the tower", "The great bell is deep, the small one is high.",
               "Listen to the post, then ring the same bells in the same order.", at(-2, 0),
               (at(-10, -2), at(-6, -5), at(3, -5)), ((2, 0), (2, 0, 1), (2, 0, 1, 0))),
        Web("Raise the three floating steps", "Each crank also moves the next step.",
            "Turn the first crank, then the second, then the last one.",
            [Dial(at(x, -9), start, goal, 6, name="Step") for x, start, goal in ((6, 1, 3), (10, 2, 5), (14, 1, 5))],
            ((1, 1, 0), (0, 1, 1), (0, 0, 1)), "One of the steps is at its limit.", outcome=lambda story: opening(AIR, STAIR, HULL)),
        Hold("Receive the essence of Air at the top", "The mast waits for the vane.",
             "Climb the floating steps and press E / Y at the mast.", at(0, -16, 10), 6., gives=won(3)),
    ])


def light():
    at = places(LIGHT)
    x0, z0 = LIGHT

    def tower(build):
        stones = build.tiles("wall")
        high = max((sum(cell[:3:2] == column for kind, cells in build.pieces for cell in cells) for column in stones), default=0)
        return (("Height of the tower", min(9, high), 9),)

    def plan(build):
        x, z = build.center()[0], build.center()[2]
        for floor in range(3):
            yield "wall", [(x, FLOOR+floor*WALL+level, z) for level in range(WALL)]

    return Mission("C05", "C05 - Light", LIGHT, [
        Spots("Collect three prisms in the garden of quartz", "Each prism glitters between the crystals.",
              cells=(at(-20, -5), at(-20, 9), at(19, -9)), item="prism"),
        Spots("Make two swivelling mirrors", "Polished metal returns the light.",
              "Pick up both sheets, then press E / Y twice at the workbench.",
              cells=(at(-10, 16), at(1, 18)), item="metal sheet", station=at(-5, 14), presses=2,
              cost={"metal sheet": 1}, product="mirror"),
        Beam("Lead the white ray to the great prism", "Light goes straight on until a mirror sends it elsewhere.",
             "Start from the source: turn each mirror towards the next one.", at(-14, 11), 2,
             [(at(-14, -4), 3), (at(-6, -4), 2), (at(-6, 8), 3)], [at(5, 8)]),
        Rays("Split the light into its three colours", "Triangle, circle, square: each colour has its sign.",
             "Turn the mirror of each colour towards the post of its sign.", at(-3, 8), 1, at(5, 8),
             [(at(5, 14), 3), (at(12, 8), 1), (at(5, 1), 3)],
             [(at(17, 14), ("red",), "triangle"), (at(12, 17), ("green",), "circle"), (at(13, 1), ("blue",), "square")]),
        Rays("Bring the three colours back together", "The white post wants them all.",
             "Turn the three mirrors until every colour crosses the white post.", at(-3, 8), 1, at(5, 8),
             [(at(5, 14), 1), (at(12, 8), 0), (at(5, 1), 1), (at(12, 14), 1), (at(12, 1), 1)],
             [(at(12, 10), ("red", "green", "blue"), "sun")]),
        Build("Raise a lighthouse nine blocks high", "Walls go on top of walls. The ray must pass above everything.",
              "Press N until the tower is complete.", area(LIGHT, 12, -15, 16, -11), ("wall",), tower, plan,
              looks={"wall": HULL}, labels={"wall": "Tower stone"}),
        Sweep("Read the plates in the light of the tower", "They are blank in the dark.",
              "Stand by a plate and press E / Y when the light passes.", at(14, -13),
              ((at(6, -8), ("circle", "square")), (at(20, -20), ("triangle",))), 10.),
        Order("Open the glass citadel", "The plates have told the order of the signs.", "Circle, square, triangle.",
              ((at(-7, -12), "triangle"), (at(-3, -10), "square"), (at(3, -12), "circle")), (2, 1, 0), at(0, -8),
              outcome=lambda story: opening(LIGHT, HALL_DOOR)),
        Spots("Assemble the crystal of light", "Its shards lie in the coloured light of the hall.",
              "Pick up the three shards, then press E / Y at the table.",
              cells=(at(-7, -21), at(-3, -16), at(7, -20)), item="light shard", station=at(4, -16),
              cost={"light shard": 3}, product="light crystal"),
        Hold("Receive the essence of Light", "The stand awaits a steady white light.",
             "Press E / Y at the stand, then wait for the five lamps.", at(0, -21), 6., gives=won(4),
             takes={"light crystal": 1}),
    ])


def shadow():
    at = places(SHADOW)
    return Mission("C06", "C06 - Shadow", SHADOW, [
        Spots("Make a veiled lantern", "The filter is cut from dark quartz.",
              "Pick up the lantern and the dark glass, then press E / Y at the table.",
              cells=(at(-20, 7), at(-9, 21)), item=("lantern", "dark glass"), station=at(-12, 16),
              cost={"lantern": 1, "dark glass": 1}, product="veiled lantern"),
        Seek("Reveal the three hidden posts", "Their outline flickers when you come close.",
             "Search the edge of the clearing, west, north and east.", (at(-22, -5), at(-9, -8), at(20, 3)), model="post",
             light=ESSENCE+5),
        Trail("Follow the silhouette to the hut", "It waits for you, then goes on.", "Come close each time it stops.",
              (at(15, 5), at(12, -3), at(17, -11), at(14, -19), at(11, -13), at(7, -13)), "shade"),
        Silhouettes("Shape the three shadows on the wall", "Look at the shadow, not at the stone.",
                    "Turn each stone until its shadow looks like the golden drawing.",
                    ((at(-15, -14), "square", "triangle", 0, "triangle"), (at(-10, -14), "circle", "cross", 1, "circle"),
                     (at(-5, -14), "diamond", "cross", 0, "cross")), SHADOW[1]-17),
        Maze("Cross the passage of the lamps", "Moon doors fear the light. The sun door needs it.",
             "Put out the lamps which bear a moon, and leave the sun lit.",
             ((at(8, 9), "moon", 0), (at(12, 11), "moon", 1), (at(12, 13), "sun", 1), (at(15, 11), "moon", 2)),
             {door: [(SHADOW[0]+x, GROUND+y, SHADOW[1]+z) for x, y, z in cells] for door, cells in MAZE_DOORS.items()},
             at(19, 12), RELIC),
        Bloom("Pick five night flowers", "They open while the moon is on the post.",
              "Stand by a bud and wait until it opens.",
              (at(-16, 4), at(-13, 9), at(-8, 6), at(-6, 11), at(-3, 15)), at(-11, 2), "night flower"),
        Spots("Brew the ink of shadow and brush the white plate", "The mortar stands in the hut, the plate behind it.",
              "Press E / Y at the mortar, then at the plate.",
              cells=(at(6, -18), at(9, -19)), item=("ink", None), ordered=True, desk=True, look="fit",
              takes={"night flower": 5, "ink": 1}),
        Dials("Turn the three statues towards the centre", "Their shadows meet at one point.",
              "Turn each grey arrow until it lies above the golden one.",
              [Dial(at(0, -7), 2, 0, 4, style="arrow", model="statue", name="Statue"),
               Dial(at(7, 0), 1, 3, 4, style="arrow", model="statue", name="Statue"),
               Dial(at(-7, 0), 0, 1, 4, style="arrow", model="statue", name="Statue")]),
        Spots("Set light and shadow side by side", "The relief shows the two halves of one disc.",
              "Pick up both tokens, then press E / Y at the threshold.",
              cells=(at(-4, -5), at(5, 5)), item=("light token", "shadow token"), station=at(0, 3),
              cost={"light token": 1, "shadow token": 1}),
        Hold("Receive the essence of Shadow", "Stand in the half-light, lantern veiled.",
             "Press E / Y at the altar, then wait for the five lamps.", at(0, 0), 6., gives=won(5)),
    ])


def metal():
    at = places(METAL)
    board = METAL[0]+4, FLOOR, METAL[1]+4
    signs = ("circle", "triangle", "square", "diamond", "cross")
    return Mission("C07", "C07 - Metal", METAL, [
        Spots("Take a sample of the five ores", "Each vein has its own colour.",
              cells=(at(-19, -7), at(-14, -15), at(-10, -20), at(14, -13), at(20, -5)), item="ore"),
        Spots("Light the forge with the sceptre", "The hearth has a long socket.",
              cells=(at(-2, -10),), desk=True, **drawn("brazier")),
        Match("Sort the ingots by their print", "Shape for shape.",
              "Carry each ingot to the plate which bears the same sign.",
              [(at(x, z), sign) for (x, z), sign in zip(((-21, 0), (-18, 3), (-22, 6), (-17, 8), (-20, 11)), signs)],
              [(at(x, z), sign) for (x, z), sign in zip(((-10, 3), (-6, -4), (-11, -3), (-6, 3), (-9, 7)), signs)],
              lambda index: ("ingot", 1.4), takes={"ore": 5}, gives={"purified ingot": 5}),
        Dials("Blend the guardian alloy", "Five strokes on the crucible, in three groups.",
              "Set two, one, two, then press E / Y at the crucible.",
              [Dial(at(x, -8), start, goal, 4, name="Share") for x, start, goal in ((4, 0, 2), (8, 3, 1), (12, 1, 2))],
              confirm=at(8, -12), product="guardian alloy", takes={"purified ingot": 5}),
        Spots("Make an adjustable magnet", "The winding bench takes two cores.",
              "Pick up both cores, then press E / Y at the bench.",
              cells=(at(17, -1), at(21, 3)), item="core", station=at(14, 2), cost={"core": 2, "guardian alloy": 1},
              product="magnet"),
        Slide("Slide the three weights onto their marks", "Each magnet pulls all of them until something stops them.",
              "Pull south, west, south, west, north, then east.", board, 6,
              ((1, 3), (4, 3), (5, 4)), ((0, 0), (5, 1), (5, 2)), ((4, 4), (1, 0), (1, 4)),
              (at(7, 11), at(11, 7), at(7, 2), at(2, 7)), at(2, 12)),
        Dials("Hold up the bridge with three magnets", "Neighbours of the same sign push each other away.",
              "Plus, minus, plus.",
              [Dial(at(x, 20), start, goal, 2, style="symbol", signs=("plus", "minus"), name="Magnet")
               for x, start, goal in ((10, 1, 0), (14, 0, 1), (18, 1, 0))],
              outcome=lambda story: opening(METAL, [(x, 5, 18) for x in range(8, 21)], BRONZE)),
        Spots("Mend the three joints of the guardian", "Its dark joints are the wrists and the knee.",
              cells=(at(-15, 15), at(-9, 15), at(-12, 13)), look="fit"),
        Spots("Forge a breastplate and pass the gate", "The gate reads the chest, not the head.",
              "Press E / Y at the anvil, then at the gate.",
              cells=(at(-6, -10), at(-2, -13)), item=("breastplate", None), ordered=True, look="fit",
              outcome=lambda story: opening(METAL, VAULT_DOOR)),
        Hold("Receive the essence of Metal", "The core must float between its magnets.",
             "Press E / Y at the core, then wait for the five lamps.", at(-2, -20), 6., gives=won(6)),
    ])


def life():
    at = places(LIFE)

    def garden(build):
        plants = {kind: build.tiles(kind) for kind in ("reed", "flower", "fern", "palm", "bulb")}
        return (("Plants", min(5, sum(map(len, plants.values()))), 5), ("Species", min(3, sum(map(bool, plants.values()))), 3))

    def beds(build):
        x, z = LIFE[0]-3, LIFE[1]+14
        for index, kind in enumerate(("reed", "flower", "bulb", "reed", "flower")):
            yield kind, [(x+index*2, FLOOR, z+index % 2*3)]

    def dens(build):
        """Roofed shelters which an animal can enter."""
        roofs, walls = build.tiles("roof"), build.tiles("wall")
        inside, count = roofs-walls, 0
        while inside:
            group = [inside.pop()]
            for x, z in group:
                near = {(x+1, z), (x-1, z), (x, z+1), (x, z-1)} & inside
                inside -= near
                group += near
            count += any((x+a, z+b) not in roofs and (x+a, z+b) not in walls
                         for x, z in group for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        return (("Shelters with a roof and a way in", min(3, count), 3),)

    def shelters(build):
        for x in (-9, -2, 5):
            for side in (0, 3):
                for z in (-15, -14):
                    yield "wall", column(LIFE[0]+x+side, LIFE[1]+z)
            for z in (-15, -14):
                yield "roof", [(LIFE[0]+x+a, FLOOR+WALL, LIFE[1]+z) for a in range(4)]

    stones = ("leaf", "seed", "tree", "fruit", "tree", "leaf", "fruit", "seed")
    ring = ((-16, 1), (-13, -3), (-9, -5), (-5, -3), (-5, 2), (-8, 5), (-12, 6), (-16, 5))
    return Mission("C08", "C08 - Life", LIFE, [
        Pairs("Pair the leaves and seeds of four species", "The stelae show their drawing for a moment.",
              "Turn the stelae over two by two and remember their places.",
              [(at(*spot), sign) for spot, sign in zip(ring, stones)]),
        Spots("Prepare a remedy", "Only the two marked flowers are of use.",
              "Pick the two golden flowers, then press E / Y at the mortar.",
              cells=(at(-20, 9), at(-3, 21)), item=("white flower", "blue flower"), station=at(-6, 10),
              cost={"white flower": 1, "blue flower": 1}, product="remedy", count=3, decoys=(at(-17, 13), at(3, 21))),
        Spots("Heal the three animals", "Tracks lead to their shelters.",
              cells=(at(17, 7), at(16, -9), at(-19, -17)), takes={"remedy": 3}, look="fit"),
        Dials("Give each rare plant its light", "Each bed shows in gold the light it needs.",
              "Two for the first bed, five for the second, three for the last one.",
              [Dial(at(x, 1), start, goal, 6, name="Flower bed", rule="equal") for x, start, goal in ((2, 5, 2), (7, 1, 5), (12, 6, 3))]),
        Pipes("Water the four beds", "Each bed shows a grey lamp until it is served.",
              "Start from the spring: turn each piece until the water goes on.",
              grid(at, (5, 8, 11), (-9, -6, -3)),
              (((1, 0), (1, 1)), ((1, 1), (0, 1)), ((1, 1), (2, 1)), ((0, 1), (0, 0)), ((0, 1), (0, 2)), ((2, 1), (2, 2)),
               ((2, 1), (2, 0))),
              ((1, 0), 2), (((0, 0), 3), ((0, 2), 3), ((2, 0), 1), ((2, 2), 1)), (1, 2, 3, 1, 2, 1, 3, 0, 1)),
        Build("Build three shelters for the animals", "Two walls, a roof and a way in are enough.",
              "Press N until the shelters are complete.", area(LIFE, -11, -18, 10, -12), ("wall", "roof"), dens, shelters,
              batch=2, looks={"wall": FRAME, "roof": CANOPY}),
        Build("Plant the garden", "Five plants, and variety.", "Press N until the garden is complete.",
              area(LIFE, -6, 12, 8, 20), ("reed", "flower", "bulb", "fern", "palm"), garden, beds),
        Trail("Lead the pollinators from flower to flower", "They fly on when you join them.",
              "Follow the swarm until the last bud.", (at(9, 11), at(14, 13), at(19, 12), at(15, 3)), "swarm"),
        Tend("Feed the giant germ", "Earth, water and light run out. Keep each above its golden mark.",
             "Press E / Y at each post as soon as its sign turns gold.",
             ((at(-2, 6), "earth", 2.2), (at(6, 6), "drop", 3.), (at(2, 14), "sun", 2.6)), 24., (at(2, 10),), "germ"),
        Hold("Receive the essence of Life", "The germ has reached its third age.",
             "Press E / Y at the foot of the germ, then wait for the five lamps.", at(2, 8), 6., gives=won(7), desk=False),
    ])


def time():
    at = places(TIME)
    x0, x1, z0, z1 = HALL
    states = ages()
    pillars = ((2, -8), (5, -8), (8, -8))
    return Mission("C09", "C09 - Time", TIME, [
        Spots("Find the four gears of the great clock", "Their teeth shine under the walls.",
              cells=(at(-20, -11), at(-21, 1), at(19, 9), at(12, -20)), item="gear"),
        Spots("Assemble a clock", "The large wheels go outside.",
              "Press E / Y at the bench four times, once for each gear.",
              station=at(-10, 6), presses=4, cost={"gear": 1}, gives={"clock": 1}),
        Dials("Turn the sundial towards the sunrise", "The engraved arrow points at the rising sun.",
              "Turn the grey arrow until it lies above the golden one.",
              [Dial(at(0, 0), 0, 1, 4, style="arrow", name="Sundial")]),
        Swing("Set the three pendulums", "Each statue counts its beats in gold.", "Three, six, nine.",
              [Dial(at(x, 14), start, goal, 10, name="Pendulum") for x, start, goal in ((-7, 5, 3), (-1, 2, 6), (5, 6, 9))]),
        Order("Put the pictures of the tree in order", "What falls grows again.",
              "The seed, the tree, the fruit, then the falling seed.",
              ((at(-17, -4), "fruit"), (at(-14, 0), "seed"), (at(-17, 4), "down"), (at(-13, -8), "tree")), (1, 3, 0, 2), at(-9, -4)),
        Ages("Look at the hall in its youth", "The dial shows three ages. The first one is whole.",
             "Choose the first age, then press E / Y at the fresco.", at(12, 6), 0, at(12, -4), states),
        Dials("Raise the three pillars again", "The fresco showed their heights.",
              "Three, five, four.",
              [Dial(at(x, z), start, goal, 6, name="Pillar") for (x, z), start, goal in zip(pillars, (1, 2, 6), (3, 5, 4))],
              outcome=lambda story: [((TIME[0]+x, GROUND+y, TIME[1]+z-2), HULL if y < high else BRONZE)
                                     for (x, z), high in zip(pillars, (3, 5, 4)) for y in range(1, high+1)]),
        Ages("Pass the door which is not open yet", "What is shut today will not always be.",
             "Choose the last age, then cross the hall to the door.", at(12, 6), 2, at(17, -2), states),
        Gears("Run the great clock for a full cycle", "The first wheel drives the next ones.",
              "Turn the wheels from left to right, wind the weight up, then pull the lever.",
              [(at(-5, -17), 1, 0), (at(0, -17), 3, 2), (at(5, -17), 0, 1)], ((0, 1), (1, 2), (2,)), at(-10, -17), at(10, -16),
              model="wide wheel"),
        Hold("Receive the essence of Time", "The alcove opens at the end of the cycle.",
             "Go through the door of the future and press E / Y.", at(20, -2), 6., gives=won(8)),
    ])


def unity():
    at = places(UNITY)
    socles = [at(x, z) for x, z in PEDESTALS]
    signs = ("pillar", "waves", "heat", "arrows", "sun", "eye", "magnet", "sprout", "cycle")
    outer = [at(round(x*1.5), round(z*1.5)) for x, z in PEDESTALS]
    # Each essence waits in front of another socle than its own.
    shuffled = [outer[(index+4) % 9] for index in range(9)]

    def platform(build):
        tiles = build.tiles("slab")
        near = sum(any((x+a, z+b) in tiles for a in (-1, 0, 1) for b in (-1, 0, 1)) for x, _, z in socles)
        return ("Platform", min(64, len(tiles)), 64), ("Socles reached", near, 9)

    def rows(build):
        a, b = UNITY
        taken = {(x, z) for x, _, z in socles}
        for z in range(-10, 11, 2):
            half = round(math.sqrt(max(0, 11**2-z*z)))
            row = [(a+x, GROUND, b+z) for x in range(-half, half+1) if (a+x, b+z) not in taken]
            for index in range(0, len(row), 9):
                yield "slab", row[index:index+9]

    return Mission("C10", "C10 - Unity", UNITY, [
        Route("Bring the nine essences to the sanctuary", "The ring turns towards the middle of the world.",
              "Pass the golden beacons in order.", (at(-15, 15), at(-7, 14), at(0, 3))),
        Build("Lay a platform around the nine socles", "Sixty-four slabs, and every socle within reach.",
              "Press N until the platform is complete.", area(UNITY, -12, -12, 12, 12), ("slab",), platform, rows, batch=2),
        Spots("Make the crucible of unity", "Earth bears it, metal shapes it, fire closes it.",
              cells=(at(-3, 1), at(3, 1), at(0, -3)), look="fit",
              outcome=lambda story: ()),
        Dials("Purify the three shards of the Heart", "Each shard bears the sign of its essence.",
              "The drop, the sun, then the moon.",
              [Dial(at(x, z), start, goal, 4, style="symbol", signs=("drop", "leaf", "sun", "moon"), name="Shard")
               for (x, z), start, goal in zip(((-4, 5), (5, 3), (4, -4)), (1, 3, 0), (0, 2, 3))],
              gives={"heart shard": 3}),
        Pipes("Link the socles to the crucible", "A path of light shows on a joined line.",
              "Start from the crucible: turn each piece until the light goes on.",
              grid(at, (-24, -21, -18), (-4, -1, 2, 5)),
              (((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (2, 0)), ((1, 1), (1, 2)), ((1, 2), (2, 2)),
               ((1, 2), (0, 2)), ((0, 2), (0, 3)), ((2, 2), (2, 1)), ((2, 2), (2, 3)), ((0, 3), (1, 3))),
              ((0, 0), 2), (((2, 0), 2), ((2, 1), 1), ((2, 3), 0), ((1, 3), 0)), (1, 2, 3, 1, 2, 1, 1, 3, 2, 1, 2, 3),
              kind="light"),
        Match("Give each essence its task", "Each socle draws what it does.",
              "Carry each essence to the socle whose drawing tells its power.",
              list(zip(shuffled, ELEMENTS)), list(zip(socles, signs)), lambda index: (f"orb{index}", .32)),
        Dials("Bring the nine streams to the same strength", "Every crown must have the same size.",
              "Ten for each socle.",
              [Dial(cell, start, 10, 12, step=2, name="Stream") for cell, start in
               zip(socles, (10, 6, 10, 12, 8, 10, 10, 8, 10))]),
        Spots("Join the three shards of the Heart", "Their edges fit together.",
              station=at(-3, 1), cost={"heart shard": 3}, product="heart", bare=True),
        Tend("Keep the balance", "An uneven stream shows on its post.",
             "Press E / Y at each post as soon as its sign turns gold.",
             ((at(-6, 0), "earth", 1.8), (at(5, 5), "flame", 2.3), (at(1, -7), "moon", 2.)), 15.),
        Hold("Set the Heart and unite the essences", "The crucible opens when every lamp is steady.",
             "Press E / Y at the crucible, wait for the five lamps, then press E / Y again.", at(0, 1), 8., True, desk=False,
             takes={"heart": 1}),
    ])


def missions():
    return [build() for build in (earth, water, fire, air, light, shadow, metal, life, time, unity)]


def extension():
    """Free building around the tree once the story is over."""
    x, z = UNITY
    return Build("Shape the united world as you like", "Every realm lends you its materials.", None,
                 (x-44, z-44, x+44, z+44),
                 ("wall", "pillar", "lintel", "glass", "roof", "skylight", "slab", "soil", "basin", "firebrick", "reed",
                  "flower", "fern", "palm", "bulb", "lamp"), None, lambda build: ())
