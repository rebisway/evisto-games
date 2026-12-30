"""The ten missions of the sixth campaign, as data for the shared objectives."""

from .building import FLOOR, Build, best_room, house, largest_square
from .drowned_puzzles import Beat, Fragments, Furnish, Pulses
from .lighthouse import (ARCHIVE_DOOR, BEACONS, BROKEN, CLIFF, FOREST, GILT, HEDGE_DOOR, HIGH, KEEP, KEEP_DOOR, LANTERN, LAST, MINE,
                         MINE_DOOR, OBSERVATORY, PIT, PLASTER, PLATEAU, REFUGE, SKY, SLATE, STAIR, STREAM, SUMMIT, TILE, TOWER, TOWERS,
                         VAULT, VILLAGE, WALL, WORKS, balcony, crossing, cupola, elevation, ring)
from .lighthouse_puzzles import Cover, Crossing, Focus, Herd, Patch, Plot, Reveal, Sight, Signs, Sorting, Stars, Talk
from .mechanical_puzzles import Carry, Clocks, Crane, Gearing, Needle, Winch
from .orma_missions import Mission, area, grid
from .puzzles import Beam, Pipes
from .realms_puzzles import Match, Silhouettes, Trail
from .tasks import Choose, Dial, Dials, Hold, Order, Spots, Tend
from .voxels import GROUND


def places(site, floor=None):
    """Cell of the first free level at an offset from a site, or over a level given."""
    def at(x, z, level=1):
        a, b = site[0]+x, site[1]+z
        return a, (elevation(a, b) if floor is None else floor)+level, b
    return at


def removed(site, cells, level=GROUND):
    return lambda story: [((site[0]+x, level+y, site[1]+z), None) for x, y, z in cells]


def lit(task):
    """The places of an objective give light once they are used."""
    task.glow = True
    return task


def road(place, away, side=0):
    x, z = crossing(place, away, side)
    return x, elevation(x, z)+1, z


def middle(cell):
    return cell[0]+.5, float(cell[1]), cell[2]+.5


def named(names, scale=1.):
    return lambda index: (names[index], scale)


# F01.
def refuge():
    at = places(REFUGE)
    x0, z0 = REFUGE

    def rules(build):
        room = best_room(build, ("bed", 1))
        side = largest_square(room.floor)[0] if room else 0
        return (("Covered floor", min(4, side)**2, 16), ("Entrance", min(1, len(room.doors)) if room else 0, 1),
                ("Bed", min(1, room.contents["bed"]) if room else 0, 1))

    return Mission("F01", "F01 - Surviving the Night", REFUGE, [
        Furnish("Take the emergency lantern", "The only thing which shines is by the doorstep.", "Press E / Y at the chest, in front of the hut.",
                cells=(at(2, -5),), look="take", item="lantern", props=(("chest", at(3, -5)),)),
        Spots("Gather six pieces of glowing wood", "They draw a trail along the path.",
              cells=(at(6, 2), at(9, 6), at(13, 7), at(16, 11), at(20, 13), at(24, 17)), item="glowing wood"),
        Spots("Make two lasting torches", "The crystal of the hut and the wood of the path.",
              "Pick up the crystal, then press E / Y twice at the bench.",
              cells=(at(7, -9),), item="emergency crystal", amount=2, station=at(10, -8), presses=2,
              cost={"glowing wood": 1, "emergency crystal": 1}, product="torches", count=2),
        Build("Build a shelter of four by four", "A door, a roof, and a bed safe under it.", "Press N until the shelter is complete.",
              area(REFUGE, -14, 1, -7, 8), ("wall", "door", "roof", "bed"), rules,
              lambda build: house(x0-12, z0+3, 4, 4, (("bed", 1, 2),)), batch=2, looks={"wall": PLASTER, "roof": TILE}),
        lit(Furnish("Light four torches around the shelter", "Where the lights meet, nothing comes in.", "Press E / Y inside each golden frame.",
                    cells=(at(-16, -1), at(-5, -1), at(-16, 10), at(-5, 10)), look="fit", models=("torch stand",)*4)),
        Spots("Pick five night fruits", "Their spots shine under the moon.",
              cells=(at(-18, 4), at(-20, -6), at(-11, -17), at(12, -17), at(17, -4)), item="night fruit"),
        Match("Assemble a portable beacon", "A lantern and a beacon do not fit in the same mount.",
              "Carry each part to the mount which bears its shape.",
              ((at(-7, -4), "circle"), (at(8, 4), "square"), (at(-3, 14), "triangle")),
              ((at(12, -4), "square"), (at(12, 0), "triangle"), (at(12, 4), "circle"))[2:]
              + ((at(12, -4), "square"), (at(12, 0), "triangle")),
              named(("low crystal", "socle", "bare post"), .6), gives={"portable beacon": 1}),
        lit(Spots("Light three milestones of the road", "Their sign shows from afar.", "Follow the road and press E / Y at each milestone.",
                  cells=(road(0, 36, 3), road(0, 48, -3), road(0, 60, 3)), look="fit", model="street lamp", ordered=True)),
        lit(Crossing("Cross the clearing of the shadows", "They step back from every light. Do not linger between two lamps.",
                     "Walk from lamp to lamp. Each one gives its strength back to the lantern.",
                     tuple(road(0, away, 2) for away in (66, 74, 83, 92, 101)))),
        lit(Furnish("Set the beacon on the stone of welcome", "Three lanterns mark the gate of the village.", "Press E / Y inside the golden frame.",
                    cells=(places(VILLAGE)(-17, -17),), look="fit", models=("street lamp",), takes={"portable beacon": 1})),
    ])


POSTS = ((-12, -4), (-7, -3), (-9, 4), (-3, 5), (-12, 9), (-6, 8), (4, 4), (9, 3), (9, 8), (12, 4))
DOORS = ((-13, -2), (-13, 8), (12, 7))


def trail(start, end, pace=2):
    """Cells on a straight line."""
    count = max(1, round(max(abs(start[0]-end[0]), abs(start[1]-end[1]))/pace))
    return [(round(start[0]+(end[0]-start[0])*step/count), round(start[1]+(end[1]-start[1])*step/count)) for step in range(count+1)]


def bridge(x0, x1):
    """Rows of the stream crossed by two planks side by side, between two columns."""
    def rules(build):
        planks = build.tiles("deck")
        rows = sum(any((x, VILLAGE[1]+z) in planks and (x+1, VILLAGE[1]+z) in planks for x in range(VILLAGE[0]+x0, VILLAGE[0]+x1))
                   for z in range(STREAM[2], STREAM[3]+1))
        return (("Rows of the bridge", rows, STREAM[3]-STREAM[2]+1),)
    return rules


# F02.
def village():
    at = places(VILLAGE)
    x0, z0 = VILLAGE
    way = [at(x, z) for door in DOORS for x, z in trail(door, (0, 3))]
    well = Spots("Mend the lantern of the well", "The crystal is whole, but its support is split.",
                 "Pick up the glass and the support, then press E / Y at the well.",
                 cells=(at(6, -5), at(-5, -8)), item=("glass pane", "wooden frame"), station=at(0, 3), bare=True,
                 cost={"glass pane": 1, "wooden frame": 1}, station_results=lambda hit: ((at(0, 0, 4), LANTERN),))
    well.glows = lambda: [at(0, 0, 2)] if well.pressed else []
    return Mission("F02", "F02 - The Village of Lanterns", VILLAGE, [
        Talk("Speak to the three keepers", "One on the square, one near the well, one at the workshop.", "Press E / Y close to each keeper.",
             (at(-6, 1), at(3, 2), at(12, -8)),
             ("Our crystals fade a little more with each watch.", "The well has no light left: nobody dares to come here.",
              "Bring me crystals and I will give you lanterns.")),
        well,
        Dials("Join the three pieces of the old map", "The round square lies at the middle.", "Turn each piece until its arrows meet.",
              [Dial(at(x, 11), start, 0, 4, style="arrow", name="Piece of the map") for x, start in ((-4, 1), (0, 2), (4, 3))]),
        Spots("Make six lanterns", "The crystals show behind the workshop.", "Pick up the three crystals, then press E / Y at the bench inside.",
              cells=(at(10, -20), at(14, -21), at(18, -19)), item="plain crystal", amount=2, station=at(13, -14),
              cost={"plain crystal": 6}, product="village lantern", count=6),
        Cover("Light the ways from the well to the three houses", "No slab of the way must stay dark.",
              "Hang six lanterns: two by the western house, one by the south-western one, and the others between the well and the east.",
              tuple(at(x, z) for x, z in POSTS), tuple(dict.fromkeys(way)), 6, 5.2),
        Build("Mend the bridge of the garden", "Two pillars still show where it stood. Two blocks wide.", "Press N until the bridge is complete.",
              area(VILLAGE, -2, STREAM[2], 1, STREAM[3]), ("deck",), bridge(-2, 1),
              lambda build: (("deck", [(x0+x, GROUND, z0+z) for z in range(STREAM[2], STREAM[3]+1)]) for x in (-1, 0))),
        Patch("Grow five mushrooms", "They like the half-light, never the lamp.", "Press E / Y at each hole, wait, then press again.",
              "toadstool", cells=(at(-6, 23), at(-3, 24), at(0, 23), at(3, 24), at(6, 22)), gives={"mushroom": 5}),
        Talk("Borrow the medallion of the keeper", "Now that the three houses are lit, it can be lent.", "Press E / Y close to the keeper of the square.",
             (at(-6, 1),), ("Take it. It opens what we have forgotten.",), gives={"medallion": 1}),
        Dials("Set the medallion in the door of the archives", "The hollow has the same shape.", "Turn the medallion to the circle.",
              [Dial(at(-2, -11), 1, 0, 4, style="symbol", signs=("circle", "square", "cross", "triangle"), name="Medallion")],
              takes={"medallion": 1}, outcome=removed(VILLAGE, ARCHIVE_DOOR)),
        Signs("Read the plan of the mine", "The register you need bears a crystal.", "Press E / Y at the register with the diamond.",
              "chart table", (at(-7, -19),), ("diamond", "leaf", "drop"), (at(-4, -19), at(-1, -19)), gives={"register": 1}),
    ])


# F03.
def mine():
    at, down = places(MINE), places(MINE, GROUND)
    low, high = ((-46, -14), (-42, -17), (-48, -10), (-41, -11)), ((-46, 14), (-42, 17), (-49, 11), (-40, 12))
    beats = (2, 5, 1, 4, 6, 3)
    return Mission("F03", "F03 - The Crystal Mines", MINE, [
        Spots("Make a reinforced pickaxe", "Two shards and a handle.", "Pick up the shards and the handle, then press E / Y at the bench.",
              cells=(at(14, -9), at(16, -6), at(-1, -9)), item=("plain crystal", "plain crystal", "handle"), station=at(5, -8),
              takes={"plain crystal": 2, "handle": 1}, product="reinforced pickaxe"),
        Match("Make a miner's helmet", "The front mount holds the small lantern.", "Carry each part to the mount which bears its shape.",
              ((at(-4, -3), "lamp"), (at(2, 5), "square"), (at(8, 1), "circle")), ((at(-8, 4), "lamp"), (at(-4, 7), "square"), (at(0, 10), "circle")),
              named(("low crystal", "metal piece", "socle"), .6), gives={"headlamp": 1}),
        Dials("Open the entrance with the star", "The register draws a star with five branches.", "Show the star on the lock, beside the wooden gate.",
              [Dial(down(-32, 5), 0, 2, 4, style="symbol", signs=("sun", "diamond", "star", "moon"), name="Lock")], outcome=removed(MINE, MINE_DOOR)),
        Furnish("Set four props in the gallery", "The marks avoid the weak rock.", "Press E / Y inside each golden frame.",
                cells=tuple(down(x, 0) for x in (-36, -40, -48, -52)), look="fit", models=("pit prop",)*4, ordered=True),
        Spots("Collect four slow and four quick crystals", "They do not beat at the same pace. Look in both side halls.",
              cells=tuple(down(x, z) for x, z in low+high), item=("low crystal",)*4+("high crystal",)*4),
        Sorting("Sort the crystals by their beat", "One to three: slow. Four to six: quick.", "Carry each crystal to the tray of its beat.",
                tuple((down(x, z), beat) for (x, z), beat in zip(((-46, 10), (-42, 10), (-47, 14), (-41, 14), (-46, 18), (-42, 18)), beats)),
                ((down(-39, 11), (1, 2, 3), "one"), (down(-39, 16), (4, 5, 6), "three"))),
        Dials("Make a strong crystal", "The bench wants as many of each beat.", "Two slow ones, two quick ones, then press E / Y at the press.",
              [Dial(down(-46, -14), 0, 2, 4, name="Slow crystals"), Dial(down(-42, -14), 4, 2, 4, name="Quick crystals")],
              confirm=down(-44, -10), product="strong crystal", takes={"low crystal": 2, "high crystal": 2}),
        lit(Furnish("Mark the way out with three crystals", "One light at each fork.", "Press E / Y inside each golden frame.",
                    cells=(down(-42, 2), down(-46, 2), down(-54, 2)), look="fit", models=("street lamp",)*3)),
        Winch("Wind the cable of the lift", "The crystal feeds the motor, the cable holds the cage.", "Press E / Y quickly at the winch.",
              down(-58, 0), 14, 1.5, takes={"strong crystal": 1}),
        Carry("Take the great crystal up to the post", "The cage waits in the shaft.", "Take the crystal, ride the lift, then set it down on the hill.",
              down(-62, -5), at(PIT[0]-MINE[0]+3, PIT[1]-MINE[1]-3), 1, "great crystal"),
    ])


def stair(site, step):
    x, y, z = STAIR[step]
    return site[0]+x, GROUND+y, site[1]+z


# F04.
def towers():
    at = places(TOWERS)
    tops = tuple((x+.5, GROUND+15.5, z+.5) for x, z in BEACONS)
    feet = tuple((x-5, FLOOR, z+5) for x, z in BEACONS)
    rooms = tuple((x+3, GROUND+6, z+2) for x, z in BEACONS)
    way = ((0, 0), (1, 0), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0))
    return Mission("F04", "F04 - The Lighthouses of the Land", TOWERS, [
        Sight("Survey the three towers", "The map of the village shows three rings.", "From the square, look straight at each light and press E / Y.",
              at(0, 0), tops),
        Furnish("Mend the stairs of the three towers", "Four steps are missing at the foot of each one.", "Press E / Y at the foot of each tower.",
                cells=feet, look="fit", results=lambda index, hit: tuple((stair(BEACONS[index], step), SLATE) for step in range(len(STAIR)))),
        lit(Furnish("Light the great lantern of each tower", "The round housings are at the top of the stairs.", "Press E / Y on each balcony.",
                    cells=rooms, look="fit", models=("lens stand",)*3)),
        Spots("Make three receivers of light", "A lens, a crystal and a support.", "Pick up the three parts, then press E / Y three times at the bench.",
              cells=(at(10, -3), at(12, 6), at(-4, 12)), item=("lens", "strong crystal", "wooden frame"), amount=3, station=at(-6, 4), presses=3,
              cost={"lens": 1, "strong crystal": 1, "wooden frame": 1}, product="light receiver"),
        Pipes("Feed the lanterns with the strong crystals", "A steady lamp means enough power.", "Start from the crystal: turn each cable until both lamps are lit.",
              grid(at, (9, 12, 15), (4, 7, 10)), tuple(zip(way, way[1:])), ((0, 0), 3), (((2, 0), 1), ((0, 2), 3)),
              (1, 2, 3, 0, 2, 1, 1, 3, 2), kind="power"),
        Match("Set both relay mirrors", "Their feet have the shapes drawn on the map.", "Carry each mirror to the base which bears its shape.",
              ((at(5, -13), "circle"), (at(-3, -13), "square")), ((at(-11, 8), "circle"), (at(-15, 12), "square")), named(("mirror", "mirror"), .8)),
        Dials("Turn both mirrors towards the second tower", "An eighth of a turn for one, a quarter for the other.", "Follow the golden arrows.",
              [Dial(at(-11, 8), 6, 1, 8, style="arrow", name="Mirror A", model="mirror"),
               Dial(at(-15, 12), 7, 2, 8, style="arrow", name="Mirror B", model="mirror")]),
        Dials("Turn the second tower towards the third one", "The compass is engraved on the balcony.", "Climb the northern tower and turn its lantern half a turn.",
              [Dial((BEACONS[1][0]-3, GROUND+6, BEACONS[1][1]+2), 0, 4, 8, style="arrow", name="Lantern")]),
        Hold("Keep the three towers lit", "A tower which blinks is not aligned.", "Press E / Y at the desk, then wait for the lamps.", at(0, -6), 10., lamps=3),
        Beam("Send a ray to the forest of shadows", "The receiver of the forest wakes up with the three towers.",
             "Turn the mirrors: east, south, east, then north.", at(-1, 14), 0,
             ((at(-1, 18), 3), (at(5, 18), 2), (at(5, 22), 0), (at(11, 22), 1)), (at(11, 15),)),
    ])


# F05.
def forest():
    at = places(FOREST)
    stops = (("cross", "disc", 1, "cross"), ("triangle", "circle", 0, "circle"), ("triangle", "square", 1, "triangle"), ("sheet", "bar", 0, "bar"))
    return Mission("F05", "F05 - The Forest of Shadows", FOREST, [
        Spots("Make a shadow filter for the lantern", "The dark glass of the mine will do.", "Pick up both pieces of glass, then press E / Y at the bench.",
              cells=(at(-9, 10), at(-10, 14)), item="dark glass", station=at(-11, 11), cost={"dark glass": 2}, product="veiled lantern"),
        Reveal("Find three invisible prints", "Try both lights of the lantern.", "Keys 1 and 2 change the light. Look for violet prints, then press E / Y.",
               (at(4, -4), at(10, 2), at(5, 8))),
        lit(Spots("Set three lights along the track", "The forked trees show the places.", "Press E / Y inside each golden frame.",
                  cells=(at(12, 8), at(18, 4), at(20, -4)), look="fit", model="street lamp")),
        Patch("Gather two glowing seeds", "The flowers let them fall after a soft light.", "Light each flower, wait, then pick its seed.",
              "night flower", cells=(at(13, 14), at(18, 12)), gives={"glowing seed": 3}),
        Furnish("Sow both seeds and water them", "The holes are ringed with roots.", "Press E / Y twice at each hole.",
                cells=(at(4, 16), at(8, 19)), look="fit", per=2, models=("sprout", "sprout"), takes={"glowing seed": 2}),
        Herd("Lead the shadow away from the track", "It runs from the light, and only stops against a trunk.",
             "Light the lanterns in this order: north, east, south, east, north, west.",
             at(-4, -5), 7, ((3, 3),), ((6, 5),), ((0, 6), (1, 0), (1, 3), (4, 2), (5, 4)),
             (at(-1, 3), at(4, -2), at(-1, -7), at(-6, -2)), at(4, 3)),
        Silhouettes("Shape the four shadows of the wall", "Look at the shadow, not at the stone.",
                    "Turn each stone until its shadow looks like the golden drawing.",
                    tuple((at(x, WALL+4), *stop) for x, stop in zip((-12, -7, -2, 3), stops)), FOREST[1]+WALL, outcome=removed(FOREST, HEDGE_DOOR)),
        Trail("Follow the silhouette to the hiding place", "The right shadows opened the way.", "Come close each time it stops.",
              (at(9, -5), at(14, -8), at(14, -13), at(14, -16)), "shade"),
        Signs("Take the journal of the stars", "The right chest bears the sun.", "Press E / Y at the chest with the sun.",
              "chest", (at(17, -17),), ("sun", "moon", "leaf"), (at(11, -17), at(14, -18)), gives={"star journal": 1}),
        lit(Furnish("Plant the last seed at the edge of the forest", "The ray of the third tower lights this earth.", "Press E / Y inside the golden frame, then wait.",
                    cells=(at(18, 18),), look="fit", models=("lantern tree",), wait=3., takes={"glowing seed": 1})),
    ])


# F06.
def observatory():
    at = places(OBSERVATORY)
    x0, z0 = OBSERVATORY
    patches = [[(x0+x, GROUND+PLATEAU+y, z0+z) for (x, y, z), hole in cupola() if hole == index] for index in range(4)]
    return Mission("F06", "F06 - The Observatory", OBSERVATORY, [
        Winch("Mend the hoist of the last landing", "The cable of the mine is long enough.", "Press E / Y quickly at the winch.", at(-14, -16), 15, 1.6),
        Spots("Mend the turning roof", "Four panels and a wheel. The holes show the places.",
              "Pick up the five parts, then press E / Y four times at the foot of the wall.",
              cells=(at(-14, -6), at(-12, 6), at(10, 8), at(5, 14), at(-5, 12)), item=("roof panel",)*4+("gear",), station=at(0, -2), presses=4,
              cost={"roof panel": 1}, takes={"gear": 1}, station_results=lambda hit: tuple((cell, SLATE) for cell in patches[hit])),
        Match("Assemble the telescope", "A tube, a mirror and an eyepiece: the plate has three housings.", "Carry each part to the housing which bears its shape.",
              ((at(-9, 1), "circle"), (at(8, 2), "square"), (at(2, 10), "triangle")), ((at(-4, -14), "circle"), (at(0, -17), "square"), (at(4, -14), "triangle")),
              named(("tube", "mirror", "lens stand"), .7)),
        Stars("Aim the telescope at the three fixed stars", "The journal draws a crown of three points.",
              "Keys 1 to 4 move the cross. Press E / Y on each of the three bright stars.", at(0, -11), ((1, 2), (6, 1), (4, 6)),
              ((0, 5), (3, 0), (8, 4), (2, 8), (7, 7), (5, 3))),
        Plot("Copy the three stars on the grid", "The constellation draws a triangle.", "Light the three golden squares of the board.",
             at(-3, 5), at(0, 2), ((0, 0), (2, 0), (1, 3))),
        Dials("Set the three cycles of the clock", "Each dial is worth twice the one before.", "Two, four, then eight.",
              [Dial(at(x, -9), start, goal, 8, name="Cycle") for x, start, goal in ((-4, 5, 2), (0, 1, 4), (4, 3, 8))]),
        Signs("Find why there is no day", "The journal of the stars opens a single drawer.", "In the house, press E / Y at the drawer with the book.",
              "locker", (at(17, -7),), ("book", "drop", "leaf"), (at(14, -7), at(17, -4)), gives={"plan": 1}),
        Fragments("Join the plates of the optical plan", "The curves of the rays must meet.", "Turn each half until its lines meet the other one.", at(9, 10),
                  [Dial(at(x, 10), start, 0, 4, style="arrow", name="Plate") for x, start in ((5, 3), (13, 2))]),
        Dials("Start the small model of the sky", "One mode keeps the night, the other one turns.", "Choose the cycle, then press E / Y at the lever.",
              [Dial(at(-12, 12), 0, 1, 2, style="symbol", signs=("lock", "cycle"), name="Mode")], confirm=at(-8, 14)),
        Signs("Take the plan of the great lens", "The model has unlocked the drawer with the lens.", "In the house, press E / Y at the drawer with the lens.",
              "locker", (at(14, -4),), ("lens", "book", "leaf"), (at(17, -7), at(17, -4)), gives={"lens plan": 1}),
    ])


# F07.
def works():
    at = places(WORKS)
    x0, z0 = WORKS
    shapes = ("circle", "triangle", "square", "cross", "diamond", "star")
    edge = ((0, -5), (4, -3), (4, 2), (0, 4), (-4, 2), (-4, -3))

    def lens(brush, share):
        brush.add("master lens", (x0-20.5, FLOOR+7*share, z0+15.5), 1., (brush.clock*.03 % 1., 0, 0))

    return Mission("F07", "F07 - The Great Lens", WORKS, [
        Spots("Mine twelve pieces of quartz", "White clusters surround the glassworks.",
              cells=(at(-20, -14), at(-21, -3), at(-12, 5), at(10, 7), at(19, -4), at(3, 20)), item="quartz piece", amount=2),
        Needle("Cast six panes of fine glass", "The heat rises and falls: pour at the right moment.",
               "At the furnace, press E / Y six times when the needle crosses the golden mark.", at(6, -16), 6, 1.8, takes={"quartz piece": 12}, gives={"fine pane": 6}),
        Spots("Polish the panes to ninety", "The bench counts the scratches left.", "Press E / Y at the bench until the golden mark.",
              cells=(at(-3, -16),), per=6, look="fit", desk=True, gauges=(at(-3, -16), (40, 50, 60, 70, 80, 85, 90), 90, 100)),
        Dials("Raise both supports to the ray", "The plan gives the height of the axis.", "Bring both gauges to their golden mark.",
              [Dial(at(x, -13), start, 3, 6, style="gauge", name="Height") for x, start in ((-12, 0), (-8, 5))]),
        Match("Assemble the six segments of the lens", "Each segment only fits its own mark.", "Carry each segment to the mark which bears its shape.",
              tuple((at(-14+3*index, -9), sign) for index, sign in enumerate(shapes)),
              tuple((at(x+6, z+8), shape) for (x, z), shape in zip(edge, shapes)), named(("lens segment",)*6), takes={"fine pane": 6}),
        Choose("Choose the safety filter", "The receiver refuses a ray without the right filter.", "Test the three filters, then take the one which reaches the mark.",
               (at(-13, 1), at(-9, 1), at(-5, 1)), (9, 3, 6), 6, 10, item="safety filter"),
        Focus("Bring the receiver where the rays meet", "The spot is smallest at the right distance.", "Move the receiver to eight blocks.",
              Dial(at(-13, 13), 3, 8, 12, low=2, style="gauge", name="Distance"), at(-14, 9), takes={"safety filter": 1}),
        Beam("Turn the test mirrors towards the receiver", "The ray comes along the axis of the bench.", "Turn the mirrors: east, south, then east.",
             at(13, 6), 0, ((at(13, 10), 0), (at(17, 10), 3), (at(17, 15), 2)), (at(21, 15),)),
        Tend("Keep the ray steady for ten seconds", "Centring, transmission and power, all three at once.",
             "Press E / Y at each post as soon as its sign turns gold.",
             ((at(-3, 18), "cross", 3.), (at(2, 16), "lens", 2.4), (at(7, 19), "bolt", 2.7)), 10.),
        Winch("Send the lens up to the fortress", "The winch of the deliveries is on the quay.", "Press E / Y quickly at the winch.", at(-22, 15), 16, 1.6, show=lens),
    ])


# F08.
def fortress():
    at, sky = places(CLIFF), places(KEEP, SKY)
    x0, z0 = KEEP
    a0, b0 = CLIFF

    def links(build):
        planks = build.tiles("deck")
        south = sum(any({(x0+x, z0+z), (x0+x+1, z0+z)} <= planks for x in range(-2, 2)) for z in range(17, 22))
        east = sum(any({(x0+x, z0+z), (x0+x, z0+z+1)} <= planks for z in range(-2, 2)) for x in range(17, 22))
        return ("Way to the south", south, 5), ("Way to the east", east, 5)

    def planks(build):
        for x in (0, 1):
            yield "deck", [(x0+x, SKY, z0+z) for z in range(21, 16, -1)]
        for z in (0, 1):
            yield "deck", [(x0+x, SKY, z0+z) for x in range(17, 22)]

    way = ((0, 1), (1, 1), (1, 0), (2, 0)), ((1, 1), (1, 2), (2, 2)), ((0, 1), (0, 2))
    pairs = tuple(pair for line in way for pair in zip(line, line[1:]))
    return Mission("F08", "F08 - The Fortress of the Sky", CLIFF, [
        Gearing("Mend the great lift of the cliff", "The motor has lost its middle wheel.", "Set a wheel of eight teeth in the middle.",
                ((a0-15, 16, True), (a0-12, 12, False), (a0-9, 16, True)), b0+2),
        Spots("Make a grappling hook", "A hook and a rope, in case the lift stops.", "Pick up both parts, then press E / Y at the bench.",
              cells=(at(12, 4), at(15, -3)), item=("rope", "scrap iron"), station=at(10, 9), cost={"rope": 1, "scrap iron": 1}, product="grappling hook"),
        lit(Furnish("Light the beacon of the first island", "The lift goes up under the rocks.", "Ride the lift, then press E / Y inside the golden frame.",
                    cells=(sky(0, 29),), look="fit", models=("street lamp",))),
        Build("Lay two bridges between the islands", "Two blocks wide, without a gap.", "From the first island, press N until both bridges are complete.",
              area(KEEP, -2, -2, 22, 22), ("deck",), links, planks, floor=SKY+1),
        Dials("Bring the three moving platforms together", "One, three, two: the numbers of the shore.", "Set the desks to one, three, then two.",
              [Dial(sky(-13, z), start, goal, 4, name="Platform") for z, start, goal in ((-5, 3, 1), (0, 0, 3), (5, 4, 2))],
              outcome=lambda story: [((x0+x, SKY, z0+z), SLATE) for x in range(-22, -16) for z in (-1, 0, 1)]),
        Order("Open the door of the keep", "The register of the observatory gives the order.", "Touch the sun, the star, then the moon.",
              ((sky(-5, -4), "star"), (sky(4, -4), "moon"), (sky(8, -4), "sun")), (2, 0, 1), sky(-9, -4), outcome=removed(KEEP, KEEP_DOOR, SKY)),
        Spots("Find the three modules of the sky clock", "Each island keeps one, and the keep the last.",
              cells=(sky(0, -11), sky(32, 0), sky(-32, 2)), item="clock module"),
        Crane("Set the great lens on its support", "The hook follows the arm, near or far.", "Bring the hook over the lens, press E / Y, then over its mark.",
              sky(4, 9), (x0-4, SKY+1, z0+3), ((3, 7),), ((9, 6),), model="master lens"),
        Pipes("Wake the source of the rings", "Three strong crystals share the current.", "Turn each cable until the three lamps are lit.",
              grid(sky, (5, 8, 11), (-2, 1, 4)), pairs, ((0, 1), 3), (((2, 0), 1), ((2, 2), 1), ((0, 2), 0)), (1, 2, 3, 1, 3, 2, 2, 1, 3), kind="power"),
        Hold("Open the way to the vault of the sky", "The ray must climb straight up.", "Press E / Y at the desk, wait for the lamps, then press again.",
             sky(0, 0), 6., True),
    ])


# F09.
def vault():
    at = places(VAULT, HIGH)
    systems = ((-9, -4), (-4, -9), (4, -9), (9, -4), (8, 6), (-8, 6))
    return Mission("F09", "F09 - The Mechanism of the Sky", VAULT, [
        Spots("Inspect the six parts of the mechanism", "Each desk says what is missing.", "Press E / Y at each desk.",
              cells=tuple(at(x, z) for x, z in systems), look="fit", desk=True),
        Match("Put the three modules back in the clock", "Their shapes match the three housings.", "Carry each module to the housing which bears its shape.",
              ((at(13, 8), "circle"), (at(15, 4), "square"), (at(16, -5), "triangle")), ((at(-3, 4), "circle"), (at(0, 6), "square"), (at(3, 4), "triangle")),
              named(("cog", "cog", "cog")), takes={"clock module": 3}),
        Clocks("Free both axles of the rings", "The red hands no longer follow the golden one.",
               "Set both speeds to four, then hold each ring until its red hand meets the golden one.",
               ((at(-14, -7), 2, .3, 0.), (at(14, -10), 6, .8, 0.)), 4, "wheel12"),
        Dials("Set the three dials", "Midnight, dawn and noon.", "Zero, six, then twelve.",
              [Dial(at(x, -14), start, goal, 12, step=3, style="gauge", name=name) for x, start, goal, name in
               ((-5, 6, 0, "Midnight"), (0, 12, 6, "Dawn"), (5, 3, 12, "Noon"))]),
        Furnish("Set two relay mirrors", "The free bases are outside the rings.", "Press E / Y inside each golden frame.",
                cells=(at(-17, 4), at(-13, 12)), look="fit", models=("mirror", "mirror")),
        Dials("Turn both mirrors towards the great lens", "A quarter of a turn, then an eighth.", "Follow the golden arrows.",
              [Dial(at(-17, 4), 5, 2, 8, style="arrow", name="Mirror", model="mirror"),
               Dial(at(-13, 12), 4, 1, 8, style="arrow", name="Mirror", model="mirror")]),
        Beat("Join the lights of the three lighthouses", "They must beat with the golden lamp.", "Three flashes for each beat, on the three desks.",
             [Dial(at(x, z), start, 3, 5, low=1, name="Lighthouse") for x, z, start in ((6, 13, 1), (10, 11, 5), (13, 13, 2))], at(9, 16)),
        Needle("Turn the disc of the moon by three notches", "Three marks, three stops.", "Press E / Y three times, when the needle crosses the golden mark.",
               at(-9, 0), 3, 1.6),
        Dials("Test the disc of the sun", "A model only: the world stays asleep.", "Bring the small disc half a turn away, then press E / Y at the lever.",
              [Dial(at(0, 0), 1, 4, 8, style="arrow", name="Sun", model="sun disc")], confirm=at(5, 1)),
        Carry("Take the core of the sun to the last lighthouse", "The way of light goes down to the ground.",
              "Take the core, ride down at the south, then follow the road to the lake.", at(0, -5), places(LAST)(0, 3), 1, "solar core"),
    ])


# F10.
RINGS = (BROKEN-3, 17), (18, 23), (24, 29), (30, SUMMIT-GROUND-1)


def dawn():
    at, top = places(LAST), places(TOWER, SUMMIT)
    keep = KEEP[0]+.5, SKY+8., KEEP[1]+.5
    lights = tuple((x+.5, GROUND+15.5, z+.5) for x, z in BEACONS)

    def storey(hit):
        return tuple(balcony()) if hit == len(RINGS) else tuple(ring(*RINGS[hit]))

    return Mission("F10", "F10 - Lighting the Sun Again", LAST, [
        Spots("Raise the tower up to the great lens", "The three lighthouses and the fortress must see it.",
              "Pick up the three heaps, then press E / Y five times at the foot of the tower.",
              cells=(at(-13, 7), at(13, 8), at(-16, -6)), item="square stone", amount=5, station=at(-5, 9), presses=5, cost={"square stone": 3},
              station_results=storey),
        Furnish("Set the core in the middle of the lantern", "Its place bears the circle of the archives.", "Ride the lift, then press E / Y inside the golden frame.",
                cells=(top(0, 0),), look="fit", models=("solar core",)),
        Match("Fix the three reflectors", "Each mount has its own shape.", "Carry each reflector to the mount which bears its shape.",
              ((top(-6, 7), "circle"), (top(6, 7), "square"), (top(0, -8), "triangle")), ((top(0, 8), "triangle"), (top(8, -4), "circle"), (top(-8, -4), "square")),
              named(("reflector",)*3)),
        Sight("Join the tower to the lighthouses and to the fortress", "Four lights blink over the land and in the sky.",
              "Look straight at each light and press E / Y.", top(0, 6), (*lights, keep)),
        Dials("Turn the three reflectors", "Three equal shares of the circle.", "Nothing, one third, then two thirds of a turn.",
              [Dial(top(x, z), start, goal, 6, style="arrow", name="Reflector", model="reflector") for x, z, start, goal in
               ((0, 8, 3, 0), (8, -4, 5, 2), (-8, -4, 1, 4))]),
        Dials("Check the lens and the three dials", "Midnight, dawn and noon, as in the hall of the sky.", "Zero, six, twelve, then press E / Y at the desk.",
              [Dial(top(x, z), start, goal, 12, step=3, style="gauge", name=name) for x, z, start, goal, name in
               ((-9, 0, 3, 0, "Midnight"), (-6, 4, 0, 6, "Dawn"), (9, 0, 9, 12, "Noon"))], confirm=top(6, 4)),
        Tend("Charge the sun to one hundred", "A link which weakens stops the charge.", "Press E / Y at each post as soon as its sign turns gold.",
             ((top(0, 10), "one", 2.1), (top(10, 2), "two", 2.6), (top(0, -10), "three", 2.4), (top(-10, 2), "tower", 2.8)), 20.),
        Pulses("Warn the three keepers", "Their lanterns answer: two, one, three.", "Press E / Y twice, wait; once, wait; three times.",
               top(-4, 7), top(-6, 9), (2, 1, 3)),
        Dials("Choose the hour of the dawn", "The day must begin with its beginning, not with noon.", "Six, then press E / Y at the desk.",
              [Dial(top(4, 7), 12, 6, 12, step=2, style="gauge", name="Hour")], confirm=top(7, 5)),
        Hold("Pull the lever of the first dawn", "Everything is ready. No one alive has seen what comes.", "Press E / Y at the lever.", top(0, 5), 3., lamps=3),
    ])


def missions():
    every = [refuge(), village(), mine(), towers(), forest(), observatory(), works(), fortress(), vault(), dawn()]
    every[7].flag, every[8].flag = (KEEP[0]+5, SKY+1, KEEP[1]+5), (VAULT[0]+8, HIGH+1, VAULT[1]-14)
    return every


def extension():
    """Free building around the village, by day at last."""
    x, z = VILLAGE
    return Build("Build a village for the day", "Houses need windows now.", None, (x-44, z-44, x+44, z+44),
                 ("wall", "door", "roof", "glass", "pillar", "bed", "slab", "deck", "tray", "soil", "lintel", "skylight", "flower", "fern",
                  "palm", "lamp"), None, lambda build: (), looks={"wall": PLASTER, "roof": TILE, "pillar": GILT})
