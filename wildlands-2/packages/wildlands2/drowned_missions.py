"""The ten missions of the fourth campaign, as data for the shared objectives."""

import math

from .building import FLOOR, Build, column, house, pad_rules
from .drowned import (BREACHES, BUOYS, CAMP, CANVAS, CAPES, CITY, COLONY, DECK, HATCH, HIGH, HOLES, ISLE,
                      LAB_DOOR, LAMP, LANDING, LIGHT, LOCK_DOOR, MOORINGS, OLD_LIGHT, PAVE, PORT, PORT_ROCKS, QUAYS,
                      REGULATORS, RIFT, RIFT_BED, RIVERBED, RUST, SEAMS, SHALLOWS, STATION_DOOR, TOWER_DOOR, VENTS, WRECK, YARD,
                      YELLOW, elevation)
from .drowned_puzzles import (Assembly, Beat, Cord, Echo, Fishing, Flow, Fragments, Furnish, Hover, Leaks, Passage, Pulses, Recall,
                              Tank)
from .orma_missions import Mission, area, grid
from .puzzles import Beam, Pipes
from .realms_puzzles import Match, Pour
from .rigs import Loads, Rig
from .tasks import Dial, Dials, Hold, Order, Spots, Switches
from .voxels import BLUE, BRONZE, GROUND, HULL, SOIL

SURFACE = GROUND                     # level of what floats
AROUND = ((1, 0), (-1, 0), (0, 1), (0, -1))


def places(site):
    """Cell of the first free level at an offset from a site."""
    def at(x, z, level=1):
        a, b = site[0]+x, site[1]+z
        return a, elevation(a, b)+level, b
    return at


def deck(site):
    """Cell on the floating decks at an offset from a site."""
    return lambda x, z: (site[0]+x, FLOOR, site[1]+z)


def coast(site, way, depth=1, start=8):
    """First cell from a site, towards an angle in degrees, whose ground is that deep under the surface. 0 is +z, 90 is +x."""
    sn, cs = math.sin(math.radians(way)), math.cos(math.radians(way))
    for away in range(start*2, 160):
        x, z = round(site[0]+sn*away/2), round(site[1]+cs*away/2)
        if elevation(x, z) <= GROUND-depth:
            return x, SURFACE, z
    raise ValueError(site)


def shore(site, way, inside=2):
    """Dry cell just before the coast."""
    x, _, z = coast(site, way)
    sn, cs = math.sin(math.radians(way)), math.cos(math.radians(way))
    x, z = round(x-sn*inside), round(z-cs*inside)
    return x, elevation(x, z)+1, z


def berth(site, way, depth=4, yaw=None):
    x, _, z = coast(site, way, depth)
    return x+.5, HIGH, z+.5, math.radians(way if yaw is None else yaw)


def moor(place):
    """Leave the vessel at its berth once it is complete."""
    def park(story):
        story.rover = list(place)
    return park


def removed(site, bed, cells):
    return lambda story: [((site[0]+x, bed+y, site[1]+z), None) for x, y, z in cells]


def cabin(x, z, width, depth, inside=(), floor=FLOOR):
    """Walls around a floor of width by depth, an opening on the first side, then a roof."""
    for kind, cells in house(x, z, width, depth, inside, floor=floor):
        if kind != "door":
            yield kind, cells


def covered(build, kind):
    """Objects of a kind under a roof."""
    return build.tiles(kind) & build.tiles("roof")


# D01.
def castaway():
    at = places(ISLE)
    raft = berth(ISLE, 60)
    x0, z0 = ISLE[0]-6, ISLE[1]-2

    def shelter(build):
        return (("Walls", min(8, len(build.tiles("wall"))), 8), ("Roof", min(15, len(build.tiles("roof"))), 15),
                ("Bed under the roof", min(1, len(covered(build, "bed"))), 1))

    return Mission("D01", "D01 - The Castaway", ISLE, [
        Spots("Pick up ten pieces of driftwood", "The wind pushed the wreckage to the east shore.",
              "Follow the east shore and press E / Y near each piece.",
              cells=tuple(shore(ISLE, way, inside) for way, inside in
                          ((20, 1), (35, 3), (48, 1), (60, 4), (72, 1), (84, 3), (96, 1), (108, 4), (122, 2), (140, 1))),
              item="driftwood"),
        Furnish("Carve a paddle", "A wide plank makes the blade.", "Press E / Y at the bench.",
                station=at(4, 3), bare=True, cost={"driftwood": 3}, product="paddle", props=(("workbench", at(4, 3)),)),
        Assembly("Join the four parts of the raft", "Each part fits on the edge of the last one.",
                 "Press E / Y four times on the shore, in front of the raft.", "raft", raft,
                 station=shore(ISLE, 60, 1), bare=True, presses=4, cost={"driftwood": 1}, on_done=moor(raft)),
        Furnish("Collect fresh water", "Rain only falls in under an open sky.",
                "Press E / Y at the collector, then wait until the column reaches the golden mark.",
                station=at(0, 6), bare=True, cost={"driftwood": 3}, wait=8., gauges=(at(1, 7), (0, 10), 10, 12),
                gives={"fresh water": 1}, props=(("collector", at(0, 6)),)),
        Fishing("Catch three fish by the reef", "The water stirs above the schools.",
                "Press E / Y close to a school, wait until the float dives, then press again at once.",
                tuple(coast(ISLE, way, 3) for way in (105, 150, 200))),
        Build("Build a roof over your bed", "High ground stays dry.", "Press N until the shelter is complete.",
              area(ISLE, -8, -4, 0, 4), ("wall", "roof", "bed"), shelter,
              lambda build: cabin(x0, z0, 3, 3, (("bed", 1, 1),)), batch=2, looks={"wall": DECK, "roof": CANVAS}),
        Furnish("Make an anchor for the raft", "A heavy stone and a rope hold against the wind.",
                "Pick up the stone and the rope, then press E / Y by the raft.",
                cells=(at(-6, 8), at(7, -4)), item=("round stone", "rope"), station=shore(ISLE, 60, 1), bare=True,
                cost={"round stone": 1, "rope": 1}, product="stock anchor"),
        Passage("Follow the birds to the great island", "At dusk, birds go back to land.",
                "Go aboard with E / Y, then steer towards the birds.",
                (coast(ISLE, 70, 6), coast(CAMP, 215, 6), coast(CAMP, 250, 4)), birds=True, reach=6.),
        Furnish("Find the chart in the old lighthouse", "A stone tower stands at the western end.",
                "Go ashore, enter the small tower and open the chest.",
                cells=((OLD_LIGHT[0], FLOOR, OLD_LIGHT[1]+2),), item="sea chart", props=(("chest", (OLD_LIGHT[0], FLOOR, OLD_LIGHT[1])),)),
        Furnish("Set up camp above the tide marks", "Wet sand tells how far the sea climbs.",
                "Set the fire, the chest and the bed inside the golden frames.",
                cells=(places(CAMP)(2, 2), places(CAMP)(5, 0), places(CAMP)(-1, 5)), look="fit", models=("hearth", "chest", "bed"),
                decoys=(shore(CAMP, 330, 1), shore(CAMP, 0, 1))),
    ])


# D02.
def port():
    at = places(PORT)
    slip = berth(PORT, 100, 5)
    signs = ("tower", "arch", "peak")
    x0, z0 = PORT
    edge = coast(PORT, 75)[0]

    def port_mast():
        """The mast once upright, with its light."""
        return [((x0+4, FLOOR+level, z0+20), RUST) for level in range(7)]+[((x0+4, FLOOR+7, z0+20), LAMP)]

    def jetty(build):
        """Deck two blocks wide, joined to the land, up to deep water."""
        tiles = build.tiles("deck")
        wide = {cell for cell in tiles for a in (0, -1) for b in (0, -1)
                if all((cell[0]+a+i, cell[1]+b+j) in tiles for i in (0, 1) for j in (0, 1))}
        found = {cell for cell in wide if any(elevation(cell[0]+a, cell[1]+b) >= GROUND and (cell[0]+a, cell[1]+b) not in tiles
                                              for a, b in AROUND)}
        queue = list(found)
        while queue:
            x, z = queue.pop()
            for a, b in AROUND:
                if (x+a, z+b) in wide-found:
                    found.add((x+a, z+b))
                    queue.append((x+a, z+b))
        wet = [cell for cell in found if elevation(*cell) < GROUND]
        return (("Deck over the water, two blocks wide", min(16, len(wet)), 16),
                ("Deep water", int(any(elevation(*cell) <= GROUND-4 for cell in wet)), 1))

    def planks(build):
        for start in range(edge-1, edge+14, 5):
            for z in (6, 7):
                yield "deck", [(x, GROUND, z0+z) for x in range(start, start+5)]

    return Mission("D02", "D02 - The First Port", PORT, [
        Build("Clear and pave the floor of a workshop", "The cove has a natural terrace. Six slabs by six.",
              "Press N until the square is complete.", area(PORT, -15, 2, -3, 14), ("slab",), pad_rules(6, False),
              lambda build: (("slab", [(x0-13+x, GROUND, z0+4+z) for x in range(6)]) for z in range(6)),
              rocks=[(x0+x, GROUND+y, z0+z) for x, y, z in PORT_ROCKS], looks={"slab": DECK}),
        Furnish("Make an axe, a hammer and a saw", "The coast is full of iron and timber.",
                "Pick up the iron and the timber, then press E / Y three times at the bench.",
                cells=(at(8, 14), at(14, 8), at(3, 17), at(12, -8)), item=("scrap iron", "scrap iron", "ship timber", "ship timber"),
                station=at(-1, 3), bare=True, presses=3, gives={"hatchet": 1, "hammer": 1, "saw": 1},
                takes={"scrap iron": 2, "ship timber": 2}, props=(("workbench", at(-1, 3)),)),
        Build("Build a jetty from the land to deep water", "Two blocks wide, at the level of the old slipway.",
              "Press N until the jetty is complete.", (edge-3, z0+2, edge+16, z0+12), ("deck",), jetty, planks,
              looks={"deck": DECK}),
        Furnish("Set the shipwright's bench and the chest", "Both belong close to the jetty.",
                "Press E / Y inside each golden frame.", cells=(at(17, 4), at(17, 10)), look="fit", models=("workbench", "chest")),
        Spots("Braid six ropes", "The plants of the dunes give the strands.",
              "Pick up the six bundles of fibre, then press E / Y three times at the shipwright's bench.",
              cells=(at(-2, -18), at(4, -17), at(9, -15), at(-10, -19), at(-16, -4), at(-18, 6)), item="palm fiber",
              station=at(17, 4), bare=True, presses=3, cost={"palm fiber": 2}, product="rope", count=2),
        Order("Assemble the sail and the rudder", "The board shows each part in its turn.",
              "Touch the signs in the order of the golden board.",
              ((at(3, -5), "rotor"), (at(8, -9), "sail"), (at(14, -7), "sheet"), (at(9, -2), "anchor")), (2, 1, 3, 0), at(4, -10),
              takes={"rope": 4}, gives={"canvas sail": 1, "rudder blade": 1}),
        Assembly("Build the boat", "First the hull, all in one piece.",
                 "Press E / Y four times on the shore, in front of the boat.", "boat", slip,
                 station=shore(PORT, 100, 1), bare=True, presses=4, takes={"canvas sail": 1, "rudder blade": 1}, on_done=moor(slip)),
        Loads("Raise the mast of the port light", "A light set high is seen from afar. The load pulls the mast up.",
              "Load three crates with nine studs in all.",
              Rig("port mast", "mast", (x0+4+.5, FLOOR, z0+20+.5),
                  ((at(-4, 16), 5), (at(-1, 15), 3), (at(2, 14), 1), (at(6, 12), 4)),
                  ((at(0, 20), 1), (at(0, 23), 1), (at(-3, 21), 1)), 9, 3), port_mast),
        Passage("Chart the three capes", "Each cape bears the sign drawn on the chart.",
                "Sail close to each golden ring and remember the signs.",
                (coast(CAPES[2], 270, 9, 4), coast(CAPES[0], 330, 9, 4), coast(CAPES[1], 250, 9, 4)),
                signs=tuple((places(cape)(0, 0), sign) for cape, sign in zip((CAPES[2], CAPES[0], CAPES[1]), signs)), reach=7.),
        Recall("Report the signs of the three capes", "One bar for the first cape, three for the last one.",
               "Tower, arch, then peak.",
               [Dial(at(x, -12), start, goal, 5, style="symbol", signs=("house", "tower", "arch", "peak", "fish"), name="Cape")
                for x, start, goal in ((-2, 0, 1), (2, 4, 2), (6, 1, 3))], (None,)*3),
    ])


# D03.
def surface():
    quay, at = places(PORT), places(WRECK)
    return Mission("D03", "D03 - Below the Surface", WRECK, [
        Spots("Make a mask and fins", "The portholes of the wrecks give good lenses.",
              "On the port, pick up the portholes and the rubber, then press E / Y twice at the shipwright's bench.",
              cells=(quay(12, 14), quay(9, 17), quay(-6, -11), quay(1, -8)), item=("porthole", "porthole", "rubber", "rubber"),
              station=quay(17, 4), bare=True, presses=2, cost={"porthole": 1, "rubber": 1}, gives={"mask": 1}),
        Pipes("Join the compressor to the air station", "Air turns blue the pipes it reaches.",
              "Start from the compressor: turn each piece until the air goes on.",
              grid(quay, (-9, -6, -3), (-6, -3, 0)),
              (((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (2, 1)), ((2, 1), (2, 2))),
              ((0, 0), 2), (((2, 2), 0),), (1, 2, 1, 3, 1, 2, 1, 0, 3)),
        Dials("Fill the two tanks", "A diver never leaves on half a tank.",
              "Raise both columns to the golden mark, then press E / Y at the rack.",
              [Dial(quay(x, -2), start, 10, 10, step=2, style="gauge", name="Air tank") for x, start in ((12, 2), (16, 4))],
              confirm=quay(14, 1), product="air tank", count=2),
        Echo("Find the wreck with the sonar", "The stronger the echo, the closer the hull.",
             "Sail north-east. Press E / Y to listen, then follow the golden marks.", (at(0, 0),), reach=15.),
        Spots("Open the hold with a lever", "The hatch is bent, not locked.",
              "Dive: the lever is by the wheelhouse, the yellow hatch on the deck.",
              cells=((WRECK[0]-7, SHALLOWS+7, WRECK[1]+2), (WRECK[0]+4, SHALLOWS+7, WRECK[1])), item=("hatch lever", None),
              model="patch", ordered=True, look="take", takes={"hatch lever": 1}, outcome=removed(WRECK, SHALLOWS, HATCH)),
        Spots("Gather the four parts of the old suit", "Two holds, two parts in each.",
              "Enter by the hatch; a gap leads to the other hold.",
              cells=(at(10, 2), at(7, -3), at(-5, 3), at(-11, -2)), item="suit part"),
        Furnish("Mend the suit and test it", "Four parts, four lamps.",
                "Back on the port, press E / Y at the shipwright's bench and wait for the column.",
                station=quay(17, 4), bare=True, cost={"suit part": 4}, product="diving suit", wait=8.,
                gauges=(quay(19, 6), (0, 10), 10, 12)),
        Cord("Cross the cave to the second pocket of air", "The sonar left a line of lights.",
             "South of the wreck, follow the lights from the mouth of the cave.",
             (at(-13, 17), at(-2, 17), at(5, 17), at(11, 17)), "drops"),
        Dials("Set the lock to the pressure of the gauge", "Both sides must agree.",
              "Set both columns to three.",
              [Dial(at(x, z), start, 3, 6, name="Pressure") for x, z, start in ((10, 15, 6), (10, 19, 1))],
              outcome=removed(WRECK, SHALLOWS, LOCK_DOOR)),
        Furnish("Take the key of the city", "It waited behind the lock.", "Cross the lock and open the chest.",
                cells=(at(17, 17),), item="city key", props=(("chest", at(18, 17)),)),
    ])


# D04.
def city():
    at = places(CITY)
    floor = RIVERBED+1

    def rest(build):
        rooms = [room for room in build.rooms() if room.doors]
        room = max(rooms, key=lambda room: sum(min(1, room.contents[kind]) for kind in ("bed", "service", "recycler")), default=None)
        return (("Closed room", int(room is not None), 1),
                *((label, min(1, room.contents[kind]) if room else 0, 1)
                  for label, kind in (("Bed", "bed"), ("Chest", "service"), ("Air recycler", "recycler"))))

    return Mission("D04", "D04 - The Drowned City", CITY, [
        Furnish("Survey the station, the tower and the square", "The corners of the buildings match the old plan.",
                "Dive in the city and press E / Y inside each golden frame.",
                cells=(at(-10, 3), at(4, -17), at(4, 4)), look="fit", models=("survey",)*3),
        Spots("Open the station with the key", "The plate bears the emblem of the wreck.",
              "Press E / Y in front of the bronze door, west of the square.",
              cells=(at(-12, 0),), look="fit", takes={"city key": 1}, outcome=removed(CITY, RIVERBED, STATION_DOOR)),
        Match("Mend the three broken pipes", "Collar and pipe bear the same sign.",
              "Carry each collar to the pipe which bears its sign.",
              [(at(x, z), sign) for x, z, sign in ((-16, -5, "square"), (-16, 5, "circle"), (-20, 0, "triangle"))],
              [(at(x, z), sign) for x, z, sign in ((-27, 5, "square"), (-28, -5, "circle"), (-23, -5, "triangle"))],
              lambda index: ("clamp", .7)),
        Furnish("Install the pump", "Water must leave higher than it came in.",
                "Pick up the two parts, then press E / Y beside the station door.",
                cells=(at(-8, 8), at(-9, -8)), item="pump part", station=at(-11, 5), bare=True, cost={"pump part": 2},
                props=(("pump", at(-11, 5)),)),
        Spots("Seal the three breaches", "The level only falls once every leak is closed.",
              "Bubbles rise from each breach: press E / Y at each of them.",
              cells=tuple((CITY[0]+x, RIVERBED+y, CITY[1]+z) for x, y, z in BREACHES), look="fit",
              results=lambda index, hit: [((CITY[0]+BREACHES[index][0], RIVERBED+BREACHES[index][1], CITY[1]+BREACHES[index][2]), YELLOW)],
              gauges=(at(-17, 0), (12, 9, 6, 0), 0, 12)),
        Furnish("Find the register of the city", "Metal cabinets outlast water.", "Search the grey cabinet, not the rotten ones.",
                cells=(at(-28, 5),), item="register", decoys=(at(-25, 5), at(-22, 5)),
                props=(("cabinet", at(-28, 6)), ("rotted cabinet", at(-25, 6)), ("rotted cabinet", at(-22, 6)))),
        Fragments("Join the two halves of the plan", "The round square lies across both halves.",
                  "Turn each half until its street meets the other one.", at(-20, 0),
                  [Dial(at(x, 0), start, 0, 4, style="arrow", name="Half of the plan") for x, start in ((-24, 1), (-16, 2))]),
        Spots("Bring the power back", "The board shows where the line is cut.",
              "Pick up the battery and both cables, then press E / Y three times at the board.",
              cells=(at(-27, -3), at(-18, 4), at(-17, -6)), item=("city battery", "city cable", "city cable"), station=at(-24, -6),
              presses=3, takes={"city battery": 1, "city cable": 2}),
        Switches("Open the tower", "On, off, on.", "Lower A and C, leave B, at the panel north of the square.", at(3, -18), (1, 0, 1),
                 outcome=removed(CITY, RIVERBED, TOWER_DOOR)),
        Build("Build a refuge at the foot of the tower", "Its door must close.", "Press N until the refuge is complete.",
              area(CITY, -3, -28, 3, -21), ("wall", "door", "roof", "bed", "service", "recycler"), rest,
              lambda build: house(CITY[0]-1, CITY[1]-26, 3, 3, (("bed", 0, 2), ("service", 2, 2), ("recycler", 0, 1)), floor=floor),
              batch=2, labels={"service": "Chest"}, looks={"wall": BLUE, "roof": YELLOW}, floor=floor),
    ])


# D05.
RIBBONS = 1, 2, 3                    # east, north, west


def currents():
    quay, at = places(PORT), places(LIGHT)
    gates = ((436, SURFACE, 166), (452, SURFACE, 186), (482, SURFACE, 184), (506, SURFACE, 150))
    return Mission("D05", "D05 - The Currents", LIGHT, [
        Dials("Set a compass by the mark of the port", "Its north looks at the golden mark.",
              "Turn the needle until it lies above the golden arrow, then press E / Y at the bench.",
              [Dial(quay(13, 5), 3, 2, 8, style="arrow", name="Compass")], confirm=quay(17, 4), product="compass"),
        Spots("Strengthen the rudder with an iron axle", "Iron holds its course.",
              "Pick up the axle on the port, then press E / Y at the shore of the boat.",
              cells=(quay(-9, -11),), item="iron axle", station=shore(PORT, 100, 1), bare=True, cost={"iron axle": 1}),
        Passage("Read the current at the three buoys", "The ribbon always points downstream.",
                "East of the wreck, sail to each buoy and remember where its ribbon points.",
                tuple((x, SURFACE, z) for x, z in BUOYS), ribbons=RIBBONS, reach=7.),
        Recall("Draw the three currents on the chart", "As many bars as on the buoy.",
               "On the islet of the lighthouse: east, north, west.",
               [Dial(at(x, 5), start, goal, 4, style="arrow", name="Current") for x, start, goal in
                ((-8, 0, RIBBONS[0]), (-4, 3, RIBBONS[1]), (0, 1, RIBBONS[2]))], (None,)*3),
        Order("Build a tidal turbine", "From the water to the power.", "Rotor, axle, then generator.",
              ((at(6, 8), "bolt"), (at(10, 3), "rotor"), (at(9, -4), "link")), (1, 2, 0), at(4, 1), gives={"rotor": 1}),
        Flow("Set the turbine in the strongest current", "The fastest wheel gives the most.",
             "Sail to the three wheels, try each of them, then come back to the fastest one.",
             (coast(LIGHT, 250, 6), coast(LIGHT, 200, 6), coast(LIGHT, 130, 6)), (2, 3, 5), 5, 6, takes={"rotor": 1}),
        Pipes("Bring the power to the lighthouse", "The base of the tower has a socket.",
              "Start from the shore: turn each piece until the power goes on.",
              grid(at, (-9, -6, -3), (-6, -3, 0)),
              (((0, 2), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (1, 2)), ((1, 2), (2, 2)), ((2, 2), (2, 1)),
               ((2, 1), (2, 0))),
              ((0, 2), 3), (((2, 0), 2),), (1, 2, 3, 1, 1, 2, 3, 1, 2), kind="power"),
        Passage("Go round the whirlpool through the four gates", "Pass where the water stays flat.",
                "Steer from ring to ring and keep away from the white circles.", gates,
                dangers=((468, SURFACE, 202, 13),), reach=5.),
        Furnish("Mend the lens of the lighthouse", "Each missing pane leaves a dark side.",
                "Pick up the three panes, then press E / Y three times at the hoist.",
                cells=(at(-10, 9), at(11, -2), at(-3, 11)), item="glass pane", station=at(-1, -7), bare=True, presses=3,
                cost={"glass pane": 1}, props=(("workbench", at(-1, -7)),)),
        Dials("Aim the light at the shipyard", "The yard lies due south.",
              "Turn the arrow until it lies above the golden one, then press E / Y at the relay.",
              [Dial(at(3, -5), 3, 0, 8, style="arrow", name="Lighthouse")], confirm=at(6, -3)),
    ])


# D06.
def submarine():
    at = places(YARD)
    dock = YARD[0]+15.5, HIGH, YARD[1]+7.5, math.pi/2
    sides = ((14, 0), (19, 0), (10, 0), (12, 14), (17, 14))
    out = coast((YARD[0]+50, YARD[1]+7), 90, 14, 1)
    deep = (out[0]+8, out[2])
    return Mission("D06", "D06 - The Submarine", YARD, [
        Spots("Mine eight ores in the quarry", "The seams run along the rocks, north of the yard.",
              "Press E / Y near each piece of ore.", cells=tuple(at(x, z) for x, z in SEAMS), item="sea ore"),
        Furnish("Forge six rings for the hull", "The same mould serves for all of them.", "Press E / Y six times at the forge.",
                station=at(-6, 2), bare=True, presses=6, cost={"sea ore": 1}, product="hull ring", props=(("workbench", at(-6, 2)),)),
        Assembly("Close the hull", "No joint may stay open.", "Press E / Y four times at the edge of the dock.", "sub", dock,
                 station=at(12, -1), presses=4, takes={"hull ring": 6, "sea ore": 2}),
        Match("Connect the motor and the battery", "Sign to sign.", "Carry each plug to the socket which bears its sign.",
              [(at(0, 4), "bolt"), (at(-2, 9), "motor")], [(at(6, 12), "bolt"), (at(6, 2), "motor")], lambda index: ("cells", .6)),
        Loads("Balance the ballast tanks", "Both sides carry the same weight.", "Four and two on one side, five and one on the other.",
              Rig("ballasts", "balance", (YARD[0]-8.5, FLOOR, YARD[1]+16.5),
                  ((at(-11, 22), 4), (at(-6, 22), 5), (at(-11, 11), 1), (at(-6, 11), 2)),
                  ((at(-12, 15), -1), (at(-12, 18), -1), (at(-6, 15), 1), (at(-6, 18), 1)), 0, 4)),
        Spots("Plug in the sonar and the lights", "The sockets are at the bow.",
              "Pick up both parts, then press E / Y at the two golden frames, across the dock.",
              cells=(at(-4, -5), at(1, -8), at(16, 15), at(20, 15)), item=("sonar", "crystal", None, None), ordered=True, look="take",
              model="clamp", takes={"crystal": 1}),
        Leaks("Seal the hull until it holds fifteen seconds", "Bubbles show where air escapes.",
              "Press E / Y in front of the bubbles, one leak after the other.",
              tuple(at(x, z) for x, z in sides), (0, 3, 1, 4), 15., at(5, 7), on_done=moor(dock)),
        Hover("Hold the submarine at three depths", "Down, still, then up.",
              "East of the dock, stay inside each golden ring: Space rises, C dives.",
              tuple((deep[0]+step*9, SURFACE-high, deep[1]) for step, high in ((0, 5), (1, 10), (2, 3)))),
        Passage("Dive along the column of lights, then come back", "Each ring is deeper than the last one.",
                "Follow the rings down, then up.",
                (*((deep[0]+x, max(y, elevation(deep[0]+x, deep[1]+z)+5), deep[1]+z) for x, y, z in
                   ((18, 52, 12), (22, 46, 24), (14, 40, 34), (6, 52, 22))), (deep[0], SURFACE, deep[1]+8))),
        Echo("Find the rift with the long sonar", "It answers late: it is very deep.",
             "Go south-east. Press E / Y to listen, then follow the golden marks.", ((RIFT[0], SURFACE, RIFT[1]),), reach=34.),
    ])


# D07.
BEACONS = ((544, 26, 392), (530, 22, 404), (524, 20, 420))


def abyss():
    yard, at = places(YARD), places(RIFT)
    vent = VENTS[2]
    return Mission("D07", "D07 - The Abyss", RIFT, [
        Furnish("Armour the submarine with four plates", "The hull shows four empty holders.",
                "Back at the yard, pick up the four plates, then press E / Y at the edge of the dock.",
                cells=(yard(-14, 0), yard(-13, 4), yard(-10, 9), yard(2, -6)), item="strong plate", station=yard(12, -1), bare=True,
                cost={"strong plate": 4}),
        Spots("Gather three glowing creatures", "They like warm rocks, never the jet itself.",
              "Dive into the rift, leave the submarine and look around the black chimneys.",
              cells=(at(-11, 7), at(10, 8), at(6, 16)), item="glow jelly"),
        Echo("Find the source of the heat", "The lamps in front of you count the warmth.",
             "Swim or steer where more lamps light up.", (at(vent[0], vent[1]-3),), "heat", 6.),
        Flow("Set a power station out of the plume", "Too close, it melts. The column tells the heat.",
             "Try the three places, then come back to the coolest one.", (at(5, 14), at(-5, 11), at(8, 2)), (9, 7, 2), 2, 10,
             machine="vent station"),
        Spots("Make two adapters for the laboratory", "The socket of the laboratory is square.",
              "Pick up both parts, then press E / Y twice at the power station.",
              cells=(at(-6, 3), at(1, 6)), item="salvage", station=at(8, 2), bare=True, presses=2, cost={"salvage": 1},
              product="adapter"),
        Pulses("Send back the pulses of the wall", "One, three, two: a rest ends each group.",
               "Press E / Y once, wait; three times, wait; twice.", at(4, -3), at(0, -5), (1, 3, 2)),
        Passage("Steer between the three beacons of the rift", "They keep away from the narrow walls.",
                "Go aboard, rise to the north-east, then follow the rings down.", BEACONS, reach=5.),
        Furnish("Open the laboratory", "The socket hides behind a cover.",
                "Lift the cover, then plug the adapter in, left of the yellow door.",
                cells=(at(-3, -4), at(-3, -5)), ordered=True, look="fit", takes={"adapter": 1}, outcome=removed(RIFT, RIFT_BED, LAB_DOOR)),
        Furnish("Mend the terminal", "It lists what it lacks: power, screen, memory.",
                "Pick up the three parts in the laboratory, then press E / Y three times at the terminal.",
                cells=(at(-6, -9), at(6, -9), at(6, -15)), item=("battery", "screen", "memory module"), station=at(0, -15), bare=True,
                presses=3, takes={"battery": 1, "screen": 1, "memory module": 1}, props=(("terminal", at(0, -16)),)),
        Hold("Read the file of the regulator", "The curve has climbed since the failure.",
             "Press E / Y at the terminal, then wait for the five lamps.", at(0, -15), 6., desk=False),
    ])


# D08.
def reconstruction():
    at = deck(COLONY)
    berth_ = COLONY[0]+14.5, HIGH, COLONY[1]+14.5, math.radians(45)
    x0, z0 = COLONY

    def homes(build):
        ready = [room for room in build.rooms() if room.doors and room.contents["bed"]]
        return (("Homes", min(3, len(ready)), 3),)

    def farm(build):
        return (("Crop beds", min(8, len(build.tiles("tray"))), 8),)

    def flare(site, way):
        x, _, z = coast(site, way, 1)
        return x, SURFACE, z

    return Mission("D08", "D08 - The Reconstruction", COLONY, [
        Echo("Find three groups of survivors", "Their flares climb above the horizon.",
             "Go west, rise to the surface and steer towards each red flare.",
             (flare((72, 420), 80), flare((120, 560), 40), flare((268, 556), 320)), "flare", 11., "hearth"),
        Build("Build three homes on the great platform", "A roof, a door and a bed each.", "Press N until the three homes are complete.",
              area(COLONY, -9, -9, 9, -1), ("wall", "door", "roof", "bed"), homes,
              lambda build: (piece for x in (-7, -1, 5) for piece in house(x0+x, z0-6, 3, 3, (("bed", 0, 2),))),
              batch=3, looks={"wall": DECK, "roof": CANVAS}),
        Build("Lay a floating farm of eight beds", "Light soil, for the raft not to sink.", "Press N until the farm is complete.",
              area(COLONY, -29, 0, -20, 6), ("tray",), farm,
              lambda build: (("tray", [(x0-28+x, GROUND, z0+z) for x in range(4)]) for z in (2, 4)), looks={"tray": SOIL}),
        Pour("Share out the first fresh water", "The great tank keeps six measures, the middle one two.",
             "First into second, second into third, third into first.", (at(-6, 4), at(-2, 7), at(2, 4)), (8, 5, 3), (8, 0, 0), (6, 2, 0), at(6, 7)),
        Dials("Turn both wind wheels into the wind", "The pennants show where it blows.",
              "Turn each wheel until its grey arrow lies above the golden one.",
              [Dial(at(x, z), start, 1, 8, style="arrow", name="Wind wheel", model="wind wheel") for x, z, start in ((22, -5, 6), (30, -4, 3))],
              hold=4.),
        Fishing("Feed the colony", "Fish gather under the decks.",
                "Press E / Y close to a school, wait until the float dives, then press again at once.",
                ((x0-12, SURFACE, z0+8), (x0+12, SURFACE, z0-8), (x0+4, SURFACE, z0+13)), "food", 4),
        Match("Settle three trades between the quays", "Each quay draws what it lacks.",
              "Carry each crate to the quay which asks for it.",
              [(at(-4, 0), "leaf"), (at(0, 1), "ore"), (at(4, 0), "fish")],
              [(at(0, 20), "leaf"), (at(-20, -3), "ore"), (at(20, 4), "fish")], lambda index: (("crate", "metal crate", "food crate")[index], .8),
              takes={"food": 12}),
        Assembly("Build a shuttle for four", "The hull of the boat, with benches.",
                 "Press E / Y four times at the corner of the great platform.", "shuttle", berth_, station=at(9, 9), bare=True, presses=4,
                 on_done=moor(berth_)),
        Passage("Open the line between the three quays", "One stop at each quay.", "Go aboard and steer from ring to ring.",
                ((x0+36, SURFACE, z0+2), (x0-2, SURFACE, z0+37), (x0-37, SURFACE, z0-2))),
        Spots("Moor the platforms to the seabed", "When the water goes, piles must carry them.",
              "Press E / Y at the frame of each quay, then at the desk of the great platform.",
              cells=(at(-24, -4), at(25, 1), at(-2, 25)), look="fit", model="anchor", station=at(0, 9),
              results=lambda index, hit: piles(index)),
    ])


def piles(index):
    """Pillars which carry a quay once the sea is gone, down to the summit under the colony."""
    return [((COLONY[0]+x, y, COLONY[1]+z), RUST) for x, z in MOORINGS[4*index:4*index+4]
            for y in range(elevation(COLONY[0]+x, COLONY[1]+z)+1, GROUND-1)]


# D09.
def regulator():
    one, two, three = map(places, REGULATORS)
    pressures = 6, 3, 9
    return Mission("D09", "D09 - The Ocean Regulator", REGULATORS[2], [
        Echo("Find the three stations of the file", "Each of them answers the sonar.",
             "Press E / Y to listen, then follow the golden marks: west, middle, south-east.",
             tuple((x, SURFACE, z) for x, z in REGULATORS), reach=16.),
        Furnish("Give its two rotors back to the western station", "A stopped wheel has lost its rotor.",
                "Dive at the western station, pick up both rotors, then press E / Y under the arch.",
                cells=(one(-6, 7), one(9, 5), one(-3, -1), one(3, -1)), item=("rotor", "rotor", None, None), ordered=True, look="take",
                model="clamp", takes={"rotor": 2}),
        Match("Join the two pipes of the middle station", "Shape for shape.", "Carry each joint to the pipe which bears its sign.",
              [(two(-4, 7), "square"), (two(5, 8), "circle")], [(two(7, -3), "square"), (two(-7, -3), "circle")],
              lambda index: ("clamp", .9)),
        Dials("Cut three valves to the engraved sizes", "Small, middle, large.",
              "In the dry room of the last station: one, two, three, then three presses at the bench.",
              [Dial(three(x, -15), start, goal, 4, name="Diameter") for x, start, goal in ((-5, 3, 1), (-1, 0, 2), (3, 1, 3))],
              confirm=three(6, -12), presses=3, product="regulator valve"),
        Recall("Set the three pressures", "The first is twice the second. The third is the sum of both. Eighteen in all.",
               "Six, three, nine.",
               [Dial(three(x, -8), start, goal, 10, name="Pressure") for x, start, goal in zip((-5, -1, 3), (3, 8, 5), pressures)],
               (None,)*3, takes={"regulator valve": 3}),
        Beat("Make the three clocks beat together", "The golden lamp gives the time.",
             "Two flashes for each beat, on the three clocks.",
             [Dial(three(x, z), start, 2, 4, low=1, name="Clock") for x, z, start in ((-5, 6, 4), (5, 6, 1), (0, 8, 3))], three(0, -1)),
        Order("Choose the right programme", "The level climbs although it was told to fall.", "Touch the minus sign.",
              ((three(-4, -9), "plus"), (three(4, -9), "minus")), (1,), three(0, -14)),
        Beam("Link the three stations to the desk", "Every receiver must see the light.",
             "Start from the source: turn each mirror towards the next one.", three(-5, -11), 1,
             [(three(4, -11), 1), (three(4, -14), 0), (three(-3, -14), 3)], [three(1, -11), three(4, -12), three(0, -14)]),
        Tank("Try the descent in the glass tank", "Step by step, never the whole ocean.", "Lower the water from twelve to ten.",
             [Dial(three(3, -9), 12, 10, 14, style="gauge", name="Water level")], three(0, -9)),
        Hold("Arm the programme, without starting it", "It waits for the colonies to be safe.",
             "Press E / Y at the desk, then wait for the five lamps.", three(0, -13), 6.),
    ])


# D10.
def rebirth():
    at = places(LANDING)
    x0, z0 = LANDING
    floor = RIVERBED+1
    lines = (-20, 26), (12, 26)      # first cell of each dyke, ten blocks long

    def dykes(build):
        """An unbroken wall between the two marks of each line."""
        walls, result = build.tiles("wall", "pillar"), []
        for label, (x, z) in zip(("West dyke", "East dyke"), lines):
            start, end, best = x0+x, x0+x+9, 0
            found = {cell for cell in walls if cell[0] == start and abs(cell[1]-z0-z) < 5}
            queue = list(found)
            while queue:
                a, b = queue.pop()
                best = max(best, min(10, a-start+1))
                for i, j in AROUND:
                    if (a+i, b+j) in walls-found and start <= a+i <= end:
                        found.add((a+i, b+j))
                        queue.append((a+i, b+j))
            result.append((label, best, 10))
        return tuple(result)

    def plan(build):
        for x, z in lines:
            for step in range(10):
                yield "wall", column(x0+x+step, z0+z, floor)

    return Mission("D10", "D10 - The Rebirth", LANDING, [
        Furnish("Survey the three beaches to come", "The old landing lies under seventeen metres of water.",
                "Dive between the colony and the city, and press E / Y inside each golden frame.",
                cells=(at(-24, -4), at(8, -14), at(24, 9)), look="fit", models=("survey",)*3),
        Build("Raise the two dykes", "An unbroken wall, whatever its shape.", "Press N until both dykes are complete.",
              area(LANDING, -21, 22, 22, 29), ("wall", "pillar"), dykes, plan, batch=5, looks={"wall": HULL, "pillar": BRONZE}, floor=floor),
        Spots("Moor the three sliding quays", "Each one follows the water between its masts.",
              "At the surface, press E / Y at the golden frame between the masts.",
              cells=tuple((x0+x, SURFACE-1, z0+z) for x, z in QUAYS), look="fit"),
        Furnish("Set three beacons where the boats will land", "They will light up before the water is gone.",
                "Pick up nothing: press E / Y inside each frame on the seabed.",
                cells=(at(-22, 10), at(4, -16), at(21, 10)), look="fit", models=("beach beacon",)*3),
        Furnish("Bring twenty loads to the depot", "The colony lowered four crates.",
                "Pick up the four crates, then press E / Y at the depot, on the round slab.",
                cells=(at(-14, 9), at(14, 9), at(-12, -9), at(13, -10)), item="material", amount=5, station=at(0, 2), bare=True,
                cost={"material": 20}, props=(("crate", at(0, 2)), ("metal crate", at(1, 3)))),
        Spots("Mend the two old roads", "Four holes, two blocks wide at least.", "Press E / Y above each hole.",
              cells=tuple((x0+hole[7][0], RIVERBED+1, z0+hole[7][2]) for hole in HOLES), look="fit",
              results=lambda index, hit: [((x0+x, RIVERBED+y, z0+z), PAVE) for x, y, z in HOLES[index]]),
        Flow("Choose the ground which will stay dry", "The golden mark is the height of safety.",
             "Try the three places, then come back to the highest one.", (at(-16, -16), at(15, -5), at(-6, 14)), (3, 8, 5), 8, 10,
             machine="beach beacon"),
        Passage("Lead the three boats of the survivors", "They follow your wake.",
                "Go to the colony, then steer north-east from ring to ring.",
                ((COLONY[0]+38, SURFACE, COLONY[1]-22), (240, SURFACE, 396), (250, SURFACE, 350), (x0, SURFACE, z0+24)), convoy=3, reach=7.),
        Switches("Lock the stations and the platforms", "Everything must be green.", "Lower the four switches, on the round slab.",
                 at(-3, -3), (1, 1, 1, 1)),
        Hold("Lower the ocean, for good", "All is ready. The sea waits for one gesture.",
             "Press E / Y at the desk, wait for the lamps, then press again.", at(3, -3), 5., True),
    ])


def missions():
    every = [castaway(), port(), surface(), city(), currents(), submarine(), abyss(), reconstruction(), regulator(), rebirth()]
    # No flag under the water.
    for mission, flag in zip(every, (CAMP, PORT, None, None, LIGHT, YARD, None, (COLONY[0], FLOOR, COLONY[1]), None, LANDING)):
        mission.flag = flag
    return every


def extension():
    """Free building around the old landing once the sea has gone."""
    x, z = LANDING
    return Build("Rebuild the continent as you like", "The land is yours again.", None, (x-44, z-44, x+44, z+44),
                 ("wall", "door", "roof", "glass", "pillar", "bed", "slab", "deck", "tray", "soil", "lintel", "skylight", "reed", "flower",
                  "fern", "palm", "lamp"), None, lambda build: (), looks={"deck": DECK, "wall": HULL}, floor=RIVERBED+1)
