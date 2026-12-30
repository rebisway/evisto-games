"""The ten missions of the fifth campaign, as data for the shared objectives."""

from collections import deque
import math

from . import railway
from .building import FLOOR, Build
from .drowned_puzzles import Flow, Furnish
from .line import RIDES
from .mechanical import (CANAL, CELLAR, FACTORY, FAR_RIDGE, GRATE, HEART, HILL, JOINT, JUNCTION, POWER, RIDGE, ROBOTS, SCHOOL,
                         SCHOOL_DOOR, SHAFT, SHUTTER_DOOR, STEAM, TIMBER, TOWER, WORKSHOP, WORKSHOP_DOOR, elevation)
from .mechanical_puzzles import (Bend, Boiler, Carry, Clocks, Conveyor, Counter, Crane, Crew, Descent, Gearing, Grow, Haul, Latch, Logic,
                                 Needle, Program, Tour, Winch, elevator)
from .orma_missions import Mission, area, grid
from .puzzles import Pipes, Web
from .realms_puzzles import Match, Pairs, Seek
from .rigs import Loads, Rig
from .tasks import Choose, Dial, Dials, Hold, Order, Spots, Switches, Tend
from .voxels import GROUND


def places(site):
    """Cell of the first free level at an offset from a site."""
    def at(x, z, level=1):
        a, b = site[0]+x, site[1]+z
        return a, elevation(a, b)+level, b
    return at


def point(site, x, z, lift=0.):
    """Middle of a cell, as a point."""
    return site[0]+x+.5, FLOOR+lift, site[1]+z+.5


def rows(site, cells):
    """Blocks of a shutter, row by row from the ground."""
    levels = sorted({y for _, y, _ in cells})
    return [[(site[0]+x, GROUND+y, site[1]+z) for x, y, z in cells if y == level] for level in levels]


def shut(site, cells):
    return lambda story: [((site[0]+x, GROUND+y, site[1]+z), None) for x, y, z in cells]


def beside(site):
    """Cell four blocks from the rails, on the side of a site."""
    x, z, _ = railway.pose(railway.closest(*site))
    away = math.hypot(site[0]-x, site[1]-z)
    a, b = round(x+(site[0]-x)*4/away), round(z+(site[1]-z)*4/away)
    return a, elevation(a, b)+1, b


# E01.
def workshop():
    at = places(WORKSHOP)
    x0, z0 = WORKSHOP
    return Mission("E01", "E01 - The Apprentice Mechanic", WORKSHOP, [
        Spots("Gather timber, stone and scrap", "Everything which rusts was useful once.",
              "Go round the workshop and press E / Y near each heap.",
              cells=(at(-10, 6), at(-16, 9), at(-20, 5), at(-3, 13), at(6, 12), at(12, 4), at(-9, -10), at(7, -4)),
              item=("old timber", "square stone", "scrap metal", "old timber", "square stone", "scrap metal", "old timber", "square stone"),
              amount=2),
        Furnish("Make a hammer and a wrench", "The plan of the tools waits in the locker, outside.",
                "Open the locker, then press E / Y at the bench of the hut.",
                cells=(at(-9, -4),), model="plan", station=at(-15, -2), cost={"square stone": 2}, product="work hammer", gives={"wrench": 1},
                props=(("locker", at(-8, -4)),)),
        Grow("Build the workbench", "Legs, then a top, then a vise.", "Press E / Y three times inside the golden frame.",
             "workbench", point(WORKSHOP, -2, 0), station=at(-2, 2), bare=True, presses=3, cost={"old timber": 2}),
        Dials("Cut a gear with twelve teeth", "The golden mark of the machine is at twelve.",
              "Raise the column to the mark, then press E / Y at the cutter.",
              [Dial(at(2, 3), 6, 12, 16, low=4, step=2, style="gauge", name="Teeth")], confirm=at(5, 3), product="twelve-tooth gear"),
        Gearing("Mesh two wheels", "The teeth must touch without biting each other.", "Give the free axle a wheel of twelve teeth.",
                ((x0-18, 16, True), (x0-14.5, 8, False)), z0-14),
        Match("Join the wheels with the right shafts", "Each shaft has the shape of its hole.",
              "Carry each shaft to the desk which bears its shape.",
              [(at(-6, 8), "circle"), (at(-2, 8), "square"), (at(2, 8), "cross")],
              [(at(2, -6), "circle"), (at(-6, -6), "square"), (at(-2, -8), "cross")],
              lambda index: (f"shaft {('circle', 'square', 'cross')[index]}", 1.)),
        Needle("Keep the crank turning", "Push again each time it comes back to the top.",
               "Press E / Y six times, whenever the needle crosses the golden mark.", at(-12, -12), 6),
        Gearing("Give the door its missing gear", "The door has no lock: it has lost a wheel.", "Set a wheel of eight teeth in the middle.",
                ((x0+7, 16, True), (x0+10, 12, False), (x0+13, 16, True)), z0-10),
        Order("Pass the cable through the pulleys", "The board shows the way of the cable.",
              "Touch the pulleys: crank, circle, up, then square.",
              ((at(8, -7), "up"), (at(11, -7), "crank"), (at(14, -7), "square"), (at(17, -5), "circle")), (1, 3, 0, 2), at(12, -4)),
        Winch("Raise the metal door", "It falls back as soon as you rest.", "Press E / Y quickly at the winch, until the door is up.",
              at(-1, -9), 16, 1.6, rows=rows(WORKSHOP, WORKSHOP_DOOR)),
    ])


# E02.
def canal():
    at = places(CANAL)
    x0, z0 = CANAL
    way = ((0, 0), (0, 1), (1, 1), (1, 2), (0, 2), (0, 3), (0, 4), (1, 4), (1, 5), (0, 5), (0, 6))
    return Mission("E02", "E02 - Hydraulic Power", CANAL, [
        Pipes("Lead the water to the mill", "The water shows how far it goes.",
              "Start from the spring: turn each piece until the water reaches the pool.",
              grid(at, (-7, -4), (-15, -12, -9, -6, -3, 0, 3)), tuple(zip(way, way[1:])),
              ((0, 0), 2), (((0, 6), 0),), (1, 0, 3, 2, 1, 0, 2, 0, 1, 2, 3, 1, 0, 2)),
        Grow("Fix eight blades on the wheel", "Water pushes nothing without a blade.",
             "Pick up the four bundles, then press E / Y eight times near the wheel.", "mill",
             (x0-5.5, FLOOR+2.2, z0+9.5), math.pi/2, spin=.06,
             cells=(at(0, 14), at(5, 11), at(-1, 5), at(4, 16)), item="blade", amount=2, station=at(-2, 11), bare=True, presses=8,
             cost={"blade": 1}),
        Match("Set the axle on its bearings", "One end is round, the other one is square.", "Carry each end to the bearing which has its shape.",
              [(at(2, 8), "circle"), (at(5, 5), "square")], [(at(-9, 7), "circle"), (at(-3, 7), "square")],
              lambda index: (f"shaft {('circle', 'square')[index]}", 1.)),
        Gearing("Make the output turn twice as fast", "Half the teeth, twice the speed.",
                "Sixteen teeth in the middle, twelve at the end.",
                ((x0+3, 24, True), (x0+6.75, 12, False), (x0+9.375, 8, False)), z0-13, 2, 2.9, .75),
        Furnish("Drive the pump with the axle", "A piston, a rod and a valve make a pump.",
                "Pick up the three parts, then press E / Y at the pump.",
                cells=(at(9, 3), at(12, 8), at(6, 14)), item="pump piston", station=at(0, 8), bare=True, cost={"pump piston": 3},
                props=(("pump", at(0, 8)),)),
        Loads("Lift the load with the water", "The lift rises with the weight it receives. Too heavy, it overshoots its marks.",
              "Load two crates with six studs in all.",
              Rig("cargo lift", "lift", (x0+9.5, FLOOR, z0+11.5), ((at(5, 7), 2), (at(8, 6), 5), (at(14, 6), 4), (at(15, 10), 3)),
                  ((at(12, 9), 1), (at(12, 13), 1)), 6, 2)),
        Web("Set the flow to six and the speed to twelve", "The gate also speeds up the wheel.",
            "Open the gate four times, then raise the speed once.",
            [Dial(at(-12, -6), 2, 6, 8, name="Gate", style="gauge"), Dial(at(-12, -2), 2, 12, 16, name="Speed", style="gauge")],
            ((1, 2), (0, 2)), "One of the gauges is at its limit."),
        Pipes("Carry the motion to the saw", "Each shaft drives the next one.", "Start from the wheel: turn each shaft until the saw moves.",
              grid(at, (-1, 2, 5), (-6, -3, 0)),
              (((0, 2), (1, 2)), ((1, 2), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (2, 0))),
              ((0, 2), 3), (((2, 0), 1),), (1, 2, 3, 3, 1, 2, 1, 2, 0), kind="shaft"),
        Carry("Saw five planks", "The logs lie behind the shed.", "Carry the five logs one by one to the saw.",
              at(17, 2), at(10, -3), 5, "log", "plank pile"),
        Needle("Engage the transmission without a jolt", "Wait for the speed to settle.",
               "Press E / Y four times, whenever the needle crosses the golden mark.", at(-1, -10), 4, 2.1),
    ])


# E03.
def steam():
    at = places(STEAM)
    way = ((2, 0), (2, 1), (1, 1), (1, 0), (0, 0), (0, 1), (0, 2))
    siding = ((0, 2), (0, 1), (1, 1), (1, 2), (2, 2), (2, 1), (2, 0))
    return Mission("E03", "E03 - Steam", STEAM, [
        Spots("Pick up ten lumps of coal", "Black stones have rolled down from the heap.", "Go round the heap and press E / Y near each lump.",
              cells=(at(11, -5), at(15, -5), at(19, -4), at(10, -10), at(11, -14)), item="steam coal", amount=2),
        Grow("Assemble the boiler", "Body, fire box, chimney and dial.",
             "Pick up the four plates, two of them in the depot, then press E / Y four times.", "boiler", point(STEAM, 0, -6),
             cells=(at(-11, -14), at(-18, -12), at(-6, -5), at(6, -12)), item="boiler plate", station=at(3, -3), bare=True, presses=4,
             cost={"boiler plate": 1}),
        Pipes("Lead the steam to the engine", "Steam reddens the pipes it reaches.", "Start from the boiler: turn each piece until the steam goes on.",
              grid(at, (-6, -3, 0), (-2, 1, 4)), tuple(zip(way, way[1:])), ((2, 0), 2), (((0, 2), 3),), (1, 2, 1, 3, 1, 2, 2, 1, 0),
              kind="heat"),
        Match("Fit the safety organs", "The arrow under the bar marks the limit.", "Carry each part to the desk which bears its sign.",
              [(at(6, 1), "wind"), (at(9, 3), "limit"), (at(5, 5), "eye")], [(at(-4, -10), "wind"), (at(5, -8), "limit"), (at(-6, -7), "eye")],
              lambda index: (("valve", "signal", "scope")[index], .5)),
        Boiler("Hold the pressure in the green zone", "The pressure follows the fire late.",
               "Open the valve five times, then wait until the lamps are lit.", at(4, -5)),
        Furnish("Mount the piston and its rod", "The depot keeps the spare parts.",
                "Pick up both parts in the depot, then press E / Y at the engine.",
                cells=(at(-14, -12), at(-10, -17)), item="piston part", station=at(-9, 7), bare=True, cost={"piston part": 2},
                props=(("engine block", at(-10, 5)),)),
        Dials("Align the two pivots", "Rod and wheel share one line.", "Turn both arrows onto the golden ones.",
              [Dial(at(-13, 3), 1, 0, 4, style="arrow", name="Pivot"), Dial(at(-13, 7), 3, 2, 4, style="arrow", name="Pivot")], hold=3.),
        Carry("Give the locomotive its new engine", "It waits on the rails, beside the platform.",
              "Carry the engine to the golden frame, beside the locomotive.", at(-8, 9), at(3, 16), 1, "engine block"),
        Pipes("Lay the siding and its switch", "Each rail continues the last one.", "Start from the platform: turn each rail until the track is whole.",
              grid(at, (3, 6, 9), (3, 6, 9)), tuple(zip(siding, siding[1:])), ((0, 2), 0), (((2, 0), 2),), (2, 1, 1, 3, 1, 2, 1, 2, 1),
              kind="rail"),
        Haul("Drive the locomotive to the beacon of the town", "Get on, then follow the rails to the east.",
             "Press E / Y near the cab, hold W to move and brake before the golden beacon.", beside(POWER)),
    ])


# E04.
def power():
    at = places(POWER)
    way = ((0, 0), (0, 1), (1, 1), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2))
    return Mission("E04", "E04 - Electricity", POWER, [
        Spots("Extract twelve pieces of copper", "Copper shines orange in the rust.", "Go round the lode and press E / Y near each piece.",
              cells=(at(13, -7), at(14, -2), at(18, -1), at(21, -1), at(13, -11), at(17, -11)), item="copper ore", amount=2),
        Needle("Wind four coils", "A regular hand makes a tight coil.", "Press E / Y four times, whenever the needle crosses the golden mark.",
               at(9, -6), 4, 1.5, takes={"copper ore": 12}, gives={"coil": 4}),
        Grow("Assemble the dynamo", "A stator, a rotor, then a connector.",
             "Pick up the three parts, then press E / Y three times at the dynamo.", "dynamo", point(POWER, -10, -5),
             cells=(at(-13, -9), at(-14, 3), at(-5, -8)), item="dynamo part", station=at(-10, -3), bare=True, presses=3,
             cost={"dynamo part": 1}, takes={"coil": 4}),
        Choose("Choose the drive which gives ten units", "Too slow, the lamps stay dark. Too fast, they burn.",
               "Try the four drives, then come back to the one which reaches the golden mark.",
               (at(-12, -13), at(-8, -13), at(-13, 0), at(-10, 1)), (4, 13, 7, 10), 10, 14),
        Spots("Run the cable to the square", "One post after the other.", "Press E / Y inside each golden frame.",
              cells=(at(-7, -5), at(-4, -6), at(-1, -7), at(3, -7), at(6, -5), at(9, -3), at(10, 1), at(9, 5)), ordered=True, look="fit",
              model="bobbin"),
        Pipes("Wire the three lamps", "Current gilds the cables it reaches.", "Turn each cable until the three lamps are lit.",
              grid(at, (-1, 2, 5), (0, 3, 6)), tuple(zip(way, way[1:])), ((0, 0), 2), (((2, 1), 1), ((0, 2), 0), ((1, 0), 2)),
              (1, 2, 1, 3, 0, 1, 2, 1, 2), kind="power"),
        Switches("Set the breakers like the golden row", "The first and the last ones carry the lamps.", "A on, B off, C on.",
                 at(-4, 11), (True, False, True)),
        Furnish("Light the four houses", "People wait in front of their doors.", "Press E / Y inside each frame, in front of the houses.",
                cells=(at(-15, -12), at(-15, -2), at(-13, 8), at(14, 10)), look="fit", models=("lamp stand",)*4),
        Winch("Open the shutter of the power house", "The motor pulls, the shutter weighs.", "Press E / Y quickly at the motor, until the shutter is up.",
              at(5, -9), 14, 1.4, rows=rows(POWER, SHUTTER_DOOR)),
        Web("Share the power between three districts", "What one receives, its neighbour loses.",
            "Give twice to the first one, then once to the two others.",
            [Dial(at(x, z), start, 6, 10, name="District", style="gauge") for x, z, start in ((-4, 17, 3), (0, 17, 6), (4, 17, 5))],
            ((2, -1, 0), (0, 2, -1), (-1, 0, 2)), "One of the gauges is at its limit.", hold=4.),
    ])


# E05.
def school():
    at = places(SCHOOL)
    a, b, gate, board = (at(-7, 8), "a"), (at(-7, 12), "b"), at(-3, 10), at(1, 10)
    bench = [(at(-5, -4), "a"), (at(-5, 0), "b"), (at(-5, 4), "c")]
    return Mission("E05", "E05 - Logic", SCHOOL, [
        Furnish("Place the two sensors", "An eye sees nothing behind a wall.", "Press E / Y inside each golden frame of the courtyard.",
                cells=(at(-10, 8), at(-10, 12)), look="fit", models=("scope", "scope")),
        Logic("Light the lamp when both switches are on", "The golden row says when the lamp must be lit.",
              "Choose the gate with two entries joined below, then press E / Y at the board.",
              (a, b), ((gate, ("either", "both"), "either", (0, 1)),), lambda a, b: a and b, board),
        Logic("Light the lamp when one switch is enough", "One, the other, or both.",
              "Choose the gate whose entry joins its exit, then press E / Y at the board.",
              (a, b), ((gate, ("cross", "both", "either"), "cross", (0, 1)),), lambda a, b: a or b, board),
        Logic("Reverse the answer of a switch", "Off gives on, on gives off.", "Choose the forked gate, then press E / Y at the board.",
              (a,), ((gate, ("pass", "not"), "pass", (0,)),), lambda a: not a, board),
        Latch("Teach a lamp to remember", "It must stay lit when you leave.",
              "Walk on the plate of the sun, walk away, then step on the plate of the moon.", at(5, 16), at(16, 16), at(10, 18)),
        Counter("Count to three", "One step too many and the count starts again.",
                "Step three times on the plate, then press E / Y at the board.", at(12, 10), at(16, 10)),
        Order("Repeat the sequence of the machine", "The board shows the order.", "Touch A, C, then B.",
              ((at(5, 5), "b"), (at(8, 5), "a"), (at(11, 5), "d"), (at(14, 5), "c")), (1, 3, 0), at(17, 4)),
        Logic("Combine three switches", "A or B, but never with C.", "One entry is enough, not, then both. Press E / Y at the board.",
              bench, ((at(-1, -2), ("both", "either"), "both", (0, 1)), (at(-1, 3), ("pass", "not"), "pass", (2,)),
                      (at(3, 0), ("either", "both"), "either", (3, 4))), lambda a, b, c: (a or b) and not c, at(7, 0)),
        Logic("Teach the door when to open", "Somebody comes, and nothing stands in the way.", "Not for the obstacle, then both.",
              ((at(12, -9), "up"), (at(16, -9), "disc")), ((at(16, -5), ("pass", "not"), "pass", (1,)),
                                                          (at(12, -5), ("either", "cross", "both"), "either", (0, 2))),
              lambda a, b: a and not b, at(8, -7)),
        Logic("Set the general controller", "Three gates, eight cases, one golden row.", "Both, not, then one entry is enough.",
              bench, ((at(-1, -2), ("either", "cross", "both"), "either", (0, 1)), (at(-1, 3), ("pass", "not"), "pass", (2,)),
                      (at(3, 0), ("both", "cross", "either"), "both", (3, 4))), lambda a, b, c: a and b or not c, at(7, 0),
              outcome=shut(SCHOOL, SCHOOL_DOOR)),
    ])


# E06. Quarter turns of the belts: 0 is +z, 1 is +x, 2 is -z, 3 is -x.
def factory():
    at = places(FACTORY)
    return Mission("E06", "E06 - The Factory", FACTORY, [
        Conveyor("Bring the crates to the container", "A belt only pushes one way.", "Turn each belt towards the next one.",
                 lambda x, z: at(x-8, z-6), {(0, 0): 1, (1, 0): 0, (1, 1): 1, (2, 1): 1, (3, 1): 2, (3, 0): 1, (4, 0): 1},
                 (0, 0, 2, 1, 1, 1, 0), (-1, 0), ((5, 0),), 3),
        Conveyor("Sort metal from wood", "The eye of the sorter sends wood the other way.", "Turn the sorter to the north and lead both ways to their containers.",
                 lambda x, z: at(x-8, z+4), {(0, 0): 1, (1, 0): 1, (2, 0): 2, (2, -1): 1, (2, 1): 1},
                 (1, 0, 1, 3, 2), (-1, 0), ((3, -1), (3, 1)), 3, sorter=2, models=("metal piece", "wood piece")),
        Dials("Set the sensor of the full container", "It must stop the line at ten pieces.", "Raise the column to the golden mark.",
              [Dial(at(8, -3), 3, 10, 14, style="gauge", name="Threshold")], confirm=at(11, -3)),
        Flow("Set the drill on the lode", "The best ground gives the highest column.",
             "Try the three places, then come back to the one which reaches the golden mark.", (at(1, 18), at(6, 14), at(6, 23)), (3, 5, 8), 8, 10,
             machine="drill"),
        Carry("Bring five ingots to the presses", "They cool down in the foundry.", "Carry the ingots one by one, out of the building.",
              at(15, 14), at(9, 10), 5, "ingots"),
        Order("Assemble the mechanical arm", "What bears comes before what moves.", "The foot, the pivot, then the claw.",
              ((at(-13, -8), "grab"), (at(-13, -4), "stock"), (at(-13, 0), "cycle")), (1, 2, 0), at(-10, -10)),
        Dials("Teach the arm its four movements", "See, grab, drop, come back.", "The eye, the claw, the open claw, then the loop.",
              [Dial(at(x, -9), start, goal, 4, style="symbol", signs=("eye", "grab", "drop off", "cycle"), name="Movement")
               for x, start, goal in ((-5, 2, 0), (-1, 3, 1), (3, 0, 2), (7, 1, 3))]),
        Conveyor("Find what jams the line", "Pieces pile up in front of the fault.", "The fourth belt runs backwards: turn it round.",
                 lambda x, z: at(x-6, z-16), {(x, 0): 1 for x in range(6)}, (1, 1, 1, 3, 1, 1), (-1, 0), ((6, 0),), 4,
                 models=("metal piece",)),
        Web("Balance the three flows", "What leaves a line enters the next one.", "Press three times at the first valve, twice at the second one.",
            [Dial(at(x, 12), start, 4, 8, name="Flow", style="gauge") for x, start in ((-13, 7), (-9, 3), (-5, 2))],
            ((-1, 1, 0), (0, -1, 1), (1, 0, -1)), "One of the gauges is at its limit."),
        Hold("Let the factory make ten parts alone", "Do not touch anything any more.", "Press E / Y at the main desk, then wait for the ten lamps.",
             at(2, -8), 20., False, 10),
    ])


# E07.
def junction():
    at = places(JUNCTION)
    x0, z0 = JUNCTION

    def rules(build):
        return ("Rails", min(30, len(build.tiles("track"))), 30), ("Supports", min(8, len(build.tiles("pillar"))), 8)

    def plan(build):
        for z in (-9, -4):
            yield "track", [(x0+x, FLOOR, z0+z) for x in range(-7, 8)]
        for x in (-6, -2, 2, 6):
            for z in (-7, -6):
                yield "pillar", [(x0+x, FLOOR+level, z0+z) for level in range(3)]

    def deck(index, hit):
        return [((x0+x, GROUND, z0+8+2*index+row), TIMBER if x else GRATE) for x in (-1, 0, 1) for row in (0, 1)]

    def cabin(brush, share):
        elevator(brush, (TOWER[0]+.5, FLOOR+share*(RIDES["tower"].ends[1][1]-FLOOR), TOWER[1]+.5))

    return Mission("E07", "E07 - Transport", JUNCTION, [
        Build("Lay thirty rails and eight supports", "A straight line needs few parts.", "Press N until the site is complete.",
              area(JUNCTION, -9, -11, 9, -1), ("track", "pillar"), rules, plan, batch=2),
        Pipes("Serve two destinations", "One line comes in, two lines go out.", "Turn each rail until both destinations are lit.",
              grid(at, (-5, -2, 1), (0, 3, 6)),
              (((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (2, 0)), ((1, 1), (1, 2)), ((1, 2), (2, 2))),
              ((0, 1), 3), (((2, 0), 1), ((2, 2), 1)), (0, 1, 2, 1, 3, 1, 3, 0, 1), kind="rail"),
        Loads("Balance the load of the wagon", "An uneven wagon leaves the rails.", "Five studs on one side, four and one on the other.",
              Rig("wagon scales", "balance", (x0+15.5, FLOOR, z0+1.5), ((at(12, 7), 5), (at(15, 8), 4), (at(18, 7), 1), (at(15, -4), 2)),
                  ((at(12, 0), -1), (at(12, 3), -1), (at(18, 0), 1), (at(18, 3), 1)), 0, 3)),
        Logic("Wire the block signals", "Green only shows when both sections are free.", "Not, not, then both. Press E / Y at the board.",
              ((at(-10, 17), "one"), (at(-10, 21), "two")),
              ((at(-6, 17), ("pass", "not"), "pass", (0,)), (at(-6, 21), ("pass", "not"), "pass", (1,)),
               (at(-2, 19), ("either", "cross", "both"), "either", (2, 3))), lambda a, b: not a and not b, at(3, 19)),
        Spots("Throw the bridge between its piers", "Each span rests on the last one.", "Press E / Y inside each frame, then walk on.",
              cells=((x0, FLOOR, z0+7), (x0, FLOOR, z0+9), (x0, FLOOR, z0+11)), ordered=True, look="fit", results=deck),
        Order("Write the route of the train", "The board shows the stations in order.", "Station A, the factory, then station B.",
              ((at(-4, -12), "b"), (at(0, -12), "saw"), (at(4, -12), "a"), (at(8, -12), "gear")), (2, 3, 0), at(12, -14)),
        Winch("Hoist the cabin of the freight lift", "It falls back as soon as you rest.", "Press E / Y quickly at the winch, until the cabin is up.",
              at(-14, -3), 14, 1.4, cabin),
        Furnish("Hang the cable between the two ridges", "Each station needs its pulley.", "Climb both ridges and press E / Y inside each frame.",
                cells=tuple((x, GROUND+HILL+1, z+2) for x, z in (RIDGE, FAR_RIDGE)), look="fit", models=("bobbin", "bobbin")),
        Hold("Let the wagon deliver ten parts alone", "The signals watch over it.", "Press E / Y at the desk, then wait for the ten lamps.",
             at(2, -14), 20., False, 10, on_done=lambda story: story.trips.clear()),
        Tour("Try the train, the lift and the cable car", "A network is only worth its travellers.",
             "Ride each of them once: press E / Y to get on.",
             (("tower", RIDES["tower"].ends[0], "up"), ("cable", RIDES["cable"].ends[0], "link"), ("train", None, "wagon"))),
    ])


# E08.
def robots():
    at = places(ROBOTS)
    corner, desk = at(-6, -13), at(6, -8)
    return Mission("E08", "E08 - Automatons", ROBOTS, [
        Furnish("Bolt the frame at its four corners", "Four holes, four bolts.", "Press E / Y inside each golden frame.",
                cells=(at(9, 6), at(12, 6), at(9, 9), at(12, 9)), look="fit", models=("guide",)*4),
        Carry("Give the automaton two legs", "The workshop keeps the pair.", "Carry the legs one by one, out of the building.",
              at(-13, 13), at(6, 7), 2, "automaton leg"),
        Choose("Choose the battery which suits the motor", "Too weak, it sleeps. Too strong, it burns.",
               "Try the four batteries, then come back to the one which reaches the golden mark.",
               (at(-6, 2), at(-2, 2), at(-6, 6), at(-2, 6)), (3, 12, 9, 6), 9, 13),
        Pairs("Pair the sensors", "Two by two, they see the same thing.", "Turn over two stelae with the same sign.",
              tuple(zip((at(-4, 12), at(0, 12), at(4, 12), at(-4, 16), at(0, 16), at(4, 16)),
                        ("eye", "disc", "ore", "ore", "eye", "disc")))),
        Program("Write a first program", "It finds the crate, then brings it home.", None,
                corner, 5, (0, 4, 2), ((2, 2),), ((1, 2), (1, 3)), desk, (0, 4)),
        Program("Lead the automaton past three beacons", "The red blocks stop it.", None,
                corner, 5, (0, 4, 2), ((0, 1), (3, 1), (4, 4)), ((1, 3), (2, 3), (1, 0), (3, 2)), desk, None, model=None),
        Program("Bring back three crates in one go", "The program holds fifteen steps.", None,
                corner, 5, (0, 4, 1), ((2, 4), (4, 3), (2, 2)), ((1, 3), (2, 3), (3, 3)), desk, (0, 2)),
        Order("Repair the old automaton", "The board shows what comes first.", "The motor, the link, then the loop.",
              ((at(13, 0), "cycle"), (at(14, 5), "motor"), (at(20, 5), "link")), (1, 2, 0), at(17, 6)),
        Crew("Share the jobs between two automatons", "Their ways must never cross, and each one has two jobs.",
             "Press 1 or 2 near a job to give it to the other automaton.",
             (at(-4, 18), at(10, 18)), (at(4, 22), at(-8, 23), at(8, 23), at(-1, 25))),
        Tend("Keep both automatons charged", "A tired automaton stops where it stands.",
             "Press E / Y at each charger whose grey column falls under the golden mark.",
             ((at(-10, 4), "bolt", 5.), (at(-3, 6), "bolt", 4.), (at(3, 3), "motor", 6.)), 30.),
    ])


# E09.
def joint():
    at = places(JOINT)
    x0, z0 = JOINT
    return Mission("E09", "E09 - The Colossal Machine", JOINT, [
        Seek("Find the three drawings", "The wind took them out of the plan house.", "Search around the house: a glimmer rises from each drawing.",
             (at(12, 16), at(-10, 20), at(9, 9)), "plan"),
        Spots("Recover the six colossal parts", "The automatons left them around the joint.", "Go round the site and press E / Y near each part.",
              cells=(at(-14, 9), at(-13, -16), at(3, -16), at(12, -3), at(13, 10), at(-6, 9)), item="colossal part"),
        Grow("Build the crane", "Base, mast, arm, then winch.", "Press E / Y four times inside the golden frame.", "crane", point(JOINT, -2, -5),
             stay=False, station=at(1, -2), bare=True, presses=4),
        Crane("Lay the six parts on their numbers", "The hook follows the arm, near or far.",
              "Bring the hook over a part, press E / Y, then over the mark which bears its number.",
              at(1, -1), (x0-2, FLOOR, z0-5), ((12, 5), (13, 7), (11, 7), (10, 5), (14, 4), (12, 8)),
              ((3, 6), (6, 5), (5, 8), (4, 4), (2, 4), (7, 7))),
        Gearing("Mesh the giant transmission", "It carries more than a mill, but obeys the same rule.", "Sixteen teeth, then twenty-four.",
                ((x0-5, 24, True), (x0, 8, False), (x0+5, 12, False), (x0+9.5, 12, True)), z0-19, height=3.6),
        Pipes("Join the two motors to the main line", "Current gilds the cables it reaches.", "Turn each cable until both motors are lit.",
              grid(at, (10, 13, 16), (-13, -10, -7)),
              (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 2)), ((1, 1), (2, 1)), ((2, 1), (2, 2))),
              ((0, 0), 3), (((0, 2), 0), ((2, 2), 0)), (1, 2, 1, 3, 2, 1, 0, 1, 1), kind="power"),
        Clocks("Bring the two wheels to one rhythm", "Same speed, but one is half a turn behind.",
               "Set both speeds to four, press E / Y to hold a wheel, then release it when the red hand meets the golden one.",
               ((at(8, 4), 3, .2, 0.), (at(15, 4), 6, .7, .5)), 4, "wheel16"),
        Choose("Find the part which is too long", "One of the five supports carries more than the others.",
               "Measure the five supports, then come back to the one which reaches the golden mark.",
               tuple(at(x, z) for x, z in ((-14, -9), (-15, -5), (-15, -1), (-15, 3), (-11, 6))), (6, 6, 9, 6, 6), 9, 10),
        Bend("Test the great joint", "Fifteen degrees, then back to zero.", "Raise the arm to the golden mark, wait, then lower it back.",
             at(-13, -3), (x0-20.5, FLOOR+5.5, z0-3.5)),
        Dials("Put the plan together", "Three sheets, one drawing.", "Turn the three sheets the same way, then press E / Y at the table.",
              [Dial(at(x, 18), start, 0, 4, style="arrow", name="Sheet") for x, start in ((-1, 1), (2, 2), (5, 3))], confirm=at(2, 15)),
    ])


# E10.
def heart():
    level = CELLAR+1

    def at(x, z):
        return HEART[0]+x, level, HEART[1]+z

    return Mission("E10", "E10 - The Mechanical Heart", HEART, [
        Descent("Go down to the chamber of the heart", "The great lift starts from the middle of the land.",
                "Press E / Y to get on the lift, then follow the beacons.", (at(0, -13), at(0, 9)), (SHAFT[0], FLOOR, SHAFT[1])),
        Furnish("Start the three generators", "Each one needs three pushes.", "Press E / Y three times at each generator.",
                cells=(at(-14, -4), at(14, -4), at(0, 16)), look="fit", per=3, models=("generator1",)*3),
        Match("Join the three transmissions", "Water, motion and current have their own ports.", "Carry each connector to the port which bears its sign.",
              [(at(-9, 12), "drop"), (at(9, 12), "gear"), (at(-15, 3), "bolt")], [(at(7, -9), "drop"), (at(-7, -9), "gear"), (at(15, 3), "bolt")],
              lambda index: (("valve", "wheel8", "coil")[index], .6)),
        Order("Feed the organs in order", "What beats comes before what walks.", "The heart, the legs, then the lamps.",
              ((at(-5, 7), "lamp"), (at(0, 8), "leg"), (at(5, 7), "heart")), (2, 1, 0), at(0, 5)),
        Clocks("Bring the three clocks together", "Three hands, one beat.",
               "Set the three speeds to four, then hold each wheel until the red hand meets the golden one.",
               ((at(-11, -11), 2, .3, 0.), (at(11, -11), 6, .8, 0.), (at(17, 8), 3, .5, 0.)), 4, "wheel12"),
        Web("Stop the legs, and only them", "The heart and the lamps must not weaken.",
            "Lower the legs three times, then raise the heart and the lamps three times each.",
            [Dial(at(x, z), 6, goal, 8, name=name, style="gauge") for x, z, goal, name in
             ((-17, 8, 6, "Heart"), (-13, 9, 0, "Legs"), (-9, 8, 6, "Lamps"))],
            ((1, 0, 0), (1, 2, 1), (0, 0, 1)), "One of the gauges is at its limit."),
        Furnish("Fit out the navigation post", "A map, a wheel, a controller and a glass.", "Press E / Y inside each golden frame.",
                cells=(at(-3, 13), at(0, 12), at(3, 13), at(6, 14)), look="fit", models=("chart table", "helm", "controller", "scope")),
        Logic("Allow the start", "Heart, legs and lamps ready, and no danger.",
              "Both, not, both, then both. Press E / Y at the board.",
              ((at(9, -5), "heart"), (at(9, -1), "leg"), (at(9, 3), "lamp"), (at(9, 7), "disc")),
              ((at(12, -3), ("either", "both"), "either", (0, 1)), (at(12, 7), ("pass", "not"), "pass", (3,)),
               (at(14, 0), ("either", "both"), "either", (4, 2)), (at(17, 3), ("either", "both", "cross"), "either", (6, 5))),
              lambda h, l, s, d: h and l and s and not d, at(18, -2)),
        Dials("Choose the free horizon", "Neither the tower nor the peak: the open land.",
              "Show the way out on the first dial, then clear the two safety zones.",
              [Dial(at(-3, 10), 0, 2, 4, style="symbol", signs=("tower", "peak", "away", "house"), name="Destination"),
               Dial(at(3, 10), 1, 0, 2, style="symbol", signs=("check", "cross"), name="Safety zone"),
               Dial(at(7, 10), 1, 0, 2, style="symbol", signs=("check", "cross"), name="Safety zone")], confirm=at(0, 9)),
        Hold("Pull the waking lever", "It has waited for this gesture longer than the rust.",
             "Press E / Y at the lever, wait for the lamps, then press again.", at(0, -6), 5., True),
    ])


def solved(task):
    """Shortest program of a board, as text."""
    waiting, seen = deque([(task.start, frozenset(), ())]), {(task.start, frozenset())}
    while waiting:
        place, taken, steps = waiting.popleft()
        if len(taken) == len(task.goals) and (task.home is None or place[:2] == task.home):
            return steps
        for step in range(3):
            following = task.moved(place, step)
            if following is None:
                continue
            state = following, taken | ({following[:2]} & set(task.goals))
            if state not in seen:
                seen.add(state)
                waiting.append((*state, (*steps, step)))
    return None


def missions():
    every = [workshop(), canal(), steam(), power(), school(), factory(), junction(), robots(), joint(), heart()]
    for mission in every:
        mission.flag = None
        for task in mission.tasks:
            if isinstance(task, Program):
                task.solution = "Keys: "+" ".join("123"[step] for step in solved(task))+"."
    every[-1].flag = HEART[0], FLOOR, HEART[1]
    return every


def extension():
    """Free building on the back of the titan, around the chamber of the heart."""
    x, z = HEART
    return Build("Build on the back of the titan", "The land walks, and your house walks with it.", None, (x-44, z-44, x+44, z+44),
                 ("wall", "door", "roof", "glass", "pillar", "bed", "slab", "deck", "track", "tray", "soil", "lintel", "skylight", "flower",
                  "fern", "lamp"), None, lambda build: ())
