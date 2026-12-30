"""Hidden keepsakes of the campaigns: places, texts and models."""

from .voxels import BRONZE, VIOLET
from .world import COPPER, LIT, WATER

REACH = 1.9
CRATE = .8                   # side of the crates to push


class Secret:
    """`cell` is the free cell which holds it, `side` its direction in the area named by `region`.

    With `plates`, it stays hidden until each of these cells carries one of the `crates`.
    """

    def __init__(self, region, cell, side, name, note, crates=(), plates=()):
        self.region, self.cell, self.side, self.name, self.note = region, cell, side, name, note
        self.crates, self.plates = crates, plates


VALLEY = (
    Secret("A01", (1010, 73, 984), "west", "Child's whistle", "Someone taught the birds of the camp this very tune."),
    Secret("A02", (1031, 73, 1057), "northwest", "Weaver's comb", "Forty names are carved on it, one for each weaver."),
    Secret("A03", (1044, 73, 1123), "north", "Smith's thimble", "Too small for a hand: it capped the first key."),
    Secret("A04", (1052, 73, 1170), "southeast", "Clay fish", "It was thrown in the basins to wish for rain."),
    Secret("A05", (1056, 73, 1246), "east", "Star button", "The watchers wore one for each night without clouds."),
    Secret("A06", (1048, 73, 1313), "south", "Miner's candle", "It never burned: it was kept for the day of the return."),
    Secret("A07", (1031, 73, 1449), "northwest", "Copper beetle", "Lightning struck it twice. It still hums a little."),
    Secret("A08", (1058, 73, 1499), "southeast", "Kite ribbon", "The first islands were reached by the wind alone."),
    Secret("A09", (1063, 102, 1640), "northeast", "Blank page", "The last archivist left room for your story."),
    Secret("A10", (1036, 102, 1722), "northwest", "House key", "It opens a door in the city beyond the portal."),
    Secret("A07", (1035, 73, 1424), "southwest", "Porter's hook", "Two crates, two plates: the porters weighed every load.",
           ((1034, 73, 1423), (1036, 73, 1426)), ((1038, 73, 1426), (1032, 73, 1422))),
)
ORMA = (
    Secret("B01", (68, 96, 105), "southwest", "Mission badge", "The name on it was scratched out on purpose."),
    Secret("B02", (111, 80, 235), "west", "Glass bead", "Lightning on sand makes them. There were storms here."),
    Secret("B03", (302, 83, 188), "east", "River pebble", "Polished by a stream nobody has seen for ages."),
    Secret("B04", (280, 78, 296), "northwest", "Fossil seed", "It looks like the ones the ship carried."),
    Secret("B05", (412, 89, 246), "west", "Tuning fork", "It gives the first note of the station."),
    Secret("B06", (526, 92, 302), "southeast", "Toy digger", "Even the builders of machines had children."),
    Secret("B07", (343, 87, 399), "southwest", "Wind chime", "It had been silent since the air went thin."),
    Secret("B08", (248, 78, 501), "west", "Amber bee", "The planet had its own bees, long ago."),
    Secret("B09", (566, 106, 569), "east", "Star chart", "One star is circled: the sun of the refugees."),
    Secret("B10", (351, 83, 381), "northwest", "Painted stone", "A house, a tree, two suns. The same dream as yours."),
    Secret("B02", (189, 61, 246), "east", "Cargo seal", "It closed a crate which nobody came to collect.",
           ((187, 61, 244), (190, 61, 248)), ((192, 61, 248), (186, 61, 247))),
)
REALMS = (
    Secret("C01", (113, 61, 192), "northwest", "Mason's plumb", "It still points to the middle of the world."),
    Secret("C02", (280, 65, 139), "northeast", "Reed flute", "Three holes: rain, river and sea."),
    Secret("C03", (376, 88, 84), "south", "Glass tear", "The mountain wept it on the day of the breaking."),
    Secret("C04", (492, 78, 241), "northeast", "Paper bird", "It has crossed the abyss more often than anyone."),
    Secret("C05", (488, 62, 310), "southeast", "Pocket prism", "A child kept a rainbow in it."),
    Secret("C06", (428, 64, 430), "southeast", "Moth lantern", "It shines only for those who do not look at it."),
    Secret("C07", (253, 61, 437), "southwest", "Iron rose", "The guardian made it, one petal a century."),
    Secret("C08", (101, 62, 431), "west", "Wooden acorn", "Carved to replace the one which was planted."),
    Secret("C09", (161, 65, 270), "southeast", "Stopped watch", "It shows the minute when the world broke."),
    Secret("C10", (318, 64, 258), "southeast", "Knotted cord", "Ten strands, one knot. Someone knew."),
    Secret("C10", (243, 61, 286), "west", "Toll token", "The keepers of the roots weighed every traveller.",
           ((241, 61, 285), (245, 61, 287)), ((247, 61, 285), (239, 61, 287))),
)

DROWNED = (
    Secret("D01", (66, 61, 110), "southwest", "Bottled letter", "The ink is gone, but the wax still bears a kiss."),
    Secret("D02", (164, 61, 151), "south", "Net weight", "A small clay seal, polished by a thousand tides."),
    Secret("D03", (212, 48, 90), "southwest", "Captain's thimble", "He mended his own sails, and told no one."),
    Secret("D04", (346, 55, 248), "northeast", "Roof garden key", "Someone grew tomatoes above the seventh street."),
    Secret("D05", (450, 61, 134), "southwest", "Keeper's harmonica", "It knows one tune, and the wind hums it back."),
    Secret("D06", (440, 61, 310), "northwest", "Tin submarine", "A toy. The drawing on your slate has the same nose."),
    Secret("D07", (504, 15, 414), "west", "Black pearl", "The deepest light of the whole sea."),
    Secret("D08", (188, 61, 485), "north", "Knitted gull", "Made on the first quiet evening of the town."),
    Secret("D09", (425, 36, 529), "northwest", "Engineer's ring", "Inside: we will give it all back."),
    Secret("D10", (274, 43, 322), "northeast", "Tram ticket", "Return trip, never used."),
    Secret("D06", (472, 61, 276), "southeast", "Dockers' token", "Two crates carried together, one meal shared.",
           ((468, 61, 272), (474, 61, 272)), ((470, 61, 276), (474, 61, 276))),
)


MECHANICAL = (
    Secret("E01", (136, 61, 115), "north", "Apprentice's cap", "Too large for a child, too small for a master."),
    Secret("E02", (176, 61, 246), "west", "Miller's whistle", "It called the water, and the water came."),
    Secret("E03", (308, 61, 146), "northwest", "Stoker's coin", "Flattened by the last train which ever left."),
    Secret("E04", (462, 61, 136), "north", "Blown fuse", "It gave its life for a village dance."),
    Secret("E05", (570, 62, 254), "northeast", "Chalk stub", "Someone wrote on the wall: neither, and yet."),
    Secret("E06", (540, 61, 388), "east", "Faulty gear", "Thirteen teeth. Nobody ever knew why."),
    Secret("E07", (328, 75, 596), "southwest", "Season ticket", "Valid on every line, for as long as the land walks."),
    Secret("E08", (223, 61, 550), "southwest", "Tin heart", "An automaton had asked for one."),
    Secret("E09", (123, 61, 412), "west", "Surveyor's plumb line", "It never hung quite straight. Now you know why."),
    Secret("E10", (368, 31, 364), "southeast", "First screw", "Everything else was built around it."),
    Secret("E10", (337, 61, 367), "southwest", "Builders' oath", "Whoever wakes it will not stop it.",
           ((340, 61, 362), (342, 61, 366)), ((337, 61, 363), (341, 61, 369))),
)

LIGHTHOUSE = (
    Secret("F01", (81, 73, 106), "west", "Star of tin", "Someone hung it over a bed, so as not to forget."),
    Secret("F02", (245, 64, 216), "southeast", "Baker's candle", "It burned for one hour each year, for no given reason."),
    Secret("F03", (106, 61, 310), "northwest", "Canary's bell", "The bird never left. It only sang at certain hours."),
    Secret("F04", (396, 61, 132), "east", "Keeper's logbook", "Nothing to report, nothing to report, nothing to report."),
    Secret("F05", (452, 68, 256), "southwest", "Shadow puppet", "A paper rooster. No one remembers what it called."),
    Secret("F06", (614, 78, 348), "northeast", "Smoked glass", "For looking at something too bright to be looked at."),
    Secret("F07", (505, 68, 498), "east", "Glass sunflower", "Its maker had never seen the flower follow anything."),
    Secret("F08", (465, 107, 556), "northeast", "Cloud pilot's glove", "The other one fell. It may be falling still."),
    Secret("F09", (235, 133, 527), "northwest", "Stopped watch", "It has been right twice a day, whatever a day is."),
    Secret("F10", (331, 61, 344), "west", "Child's drawing", "A house, a tree, and in the corner a yellow circle with rays."),
    Secret("F09", (240, 61, 532), "northwest", "Founders' wager", "One day it will turn again. They all signed.",
           ((236, 61, 528), (244, 61, 527)), ((238, 61, 535), (242, 61, 535))),
)


def shrine(valley):
    """A gem on its base, as (centre, extent, material) boxes around the middle of the cell."""
    metal, gem = (COPPER, WATER) if valley else (BRONZE, VIOLET)
    yield (0, -.44, 0), (.5, .12, .5), metal
    yield (0, -.34, 0), (.3, .1, .3), metal
    for size, height in ((.14, -.2), (.26, -.08), (.32, .06), (.22, .2), (.1, .31)):
        yield (0, height, 0), (size, .13, size), gem
    for x in (-.2, .2):
        yield (x, -.24, 0), (.06, .2, .06), LIT
