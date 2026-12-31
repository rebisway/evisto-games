"""Boards beside the objectives: a drawing and a halo tell what to do, without a word.

A building site shows its plan and its contents. The other boards show the objects to bring, what they become, or the
signs of the action. The content comes from the objective, so that each new mission gets its board.
"""

from collections import Counter
from functools import lru_cache
from itertools import groupby
import math
import re

from .building import ROOFS, STRIPS, Build
from .campaign import AWAKENING, SAVE_KEY
from .finale import cuboid
from .hints import objective
from .item_models import MODELS, ALIASES, faces
from .surroundings import upload
from .world import LIT, WATER

BASE = 32                    # first material of the items, see hotbar.py
WOOD, PINE, SLATE, PALE, COPPER, GOLD, DARK, GREEN, CYAN, ORANGE, VIOLET, CREAM = range(BASE, BASE+12)
WIDE, TALL, MIDDLE = 3., 1.9, 2.05           # face of a board, and its height above the ground
REACH = 110.                 # the board shows up to there, and its column of light from NIGH on
NIGH = 30.
TESTS = 60                   # views tried at most for one place, which bounds the time of a search
CLEAR = 5.                   # least distance to the player when a board appears
EYE = 1.6                    # height of the eyes of the player
AFAR = 40.                   # beyond it, the view of the player does not matter yet

GRAIN = 20                   # squares on a side of a drawing
PENS = dict(zip("wnspogkecfvm", range(BASE, BASE+12)))
# Drawings, in layers: ink (- cuts out), then c disc (centre, radius), r rectangle (two corners), p polygon,
# or l line (width, points). The y axis goes down.
ICONS = {
    "hand": "m r 5 4 7 12;m r 8 2 10 12;m r 11 2 13 12;m r 14 4 16 12;m r 5 10 16 16;m r 7 16 14 19;m l 2.6 3 10 6 14",
    "hammer": "w l 2.6 5 18 12 8;s p 6 3 14 2 19 7 16 10 12 7 7 7",
    "arrow": "g r 1 8 11 12;g p 10 3 19 10 10 17",
    "gear": "o l 3 10 1 10 19;o l 3 1 10 19 10;o l 3 3.6 3.6 16.4 16.4;o l 3 3.6 16.4 16.4 3.6;o c 10 10 7;- c 10 10 3",
    "drop": "c c 10 13 6;c p 10 1 15.4 10.5 4.6 10.5;p l 1.4 7 13 8 15.5",
    "bolt": "g p 12 1 4 11 9 11 7 19 16 8 11 8 14 1",
    "sun": "g l 1.8 10 0 10 20;g l 1.8 0 10 20 10;g l 1.8 3 3 17 17;g l 1.8 3 17 17 3;- c 10 10 6.6;g c 10 10 5",
    "lamp": "g c 10 8 6;g r 7 12 13 14;s r 7 14 13 15;s r 7 16 13 17;s r 8 18 12 19;m l 1.2 8 7 9 9.5 10 7 11 9.5 12 7",
    "leaf": "e p 18 2 8 3 3 8 3 14 6 17 12 17 17 12;w l 1.6 1 19 13 7",
    "tree": "w r 8.5 13 11.5 19;e p 10 0 16 7 4 7;e p 10 4 17 11 3 11;e p 10 8 18 15 2 15",
    "flower": "e l 1.6 10 10 10 19;e p 10 17 16 13 15 17;v c 10 3.5 2.8;v c 5.8 6.5 2.8;v c 14.2 6.5 2.8;v c 7.4 11 2.8;v c 12.6 11 2.8;g c 10 7.4 2.4",
    "fire": "f c 10 13 6;f p 11 0 16 11 4.5 11;f p 4 5 8 12 4 13;g c 10 15 3.4;g p 10 7 13 14 7 14",
    "wind": "p l 2 1 7 12 7 14 5 13 2.5 10.5 2.5;p l 2 1 11 17 11 19 8.5 17.5 6;p l 2 1 15 11 15 13 17 11 19 9 18.4",
    "crystal": "c p 10 0 16 6 13 19 7 19 4 6;p p 10 0 12 7 10 18 8 7",
    "ore": "s p 3 9 8 3 15 5 18 12 15 17 5 17 2 14;f c 7 9 1.8;f c 13 9 2;f c 9 14 1.8",
    "eye": "p p 0 10 5 5 10 3.6 15 5 20 10 15 15 10 16.4 5 15;c c 10 10 4.6;k c 10 10 2.2",
    "search": "w l 3.4 12 12 18 18;p c 8 8 7;c c 8 8 4.8;p l 1.4 5.4 7.6 7.6 5.4",
    "path": "n l 3.6 2 18 9 16 6 11 13 8 11 3;f p 11 1 19 3.5 11 6;p r 10 0 12 9",
    "note": "v l 1.8 7 15 7 3 16 2 16 13;v l 3 7 4 16 3;v c 5 15.5 3;v c 14 13.6 3",
    "scales": "g r 9 2 11 17;g l 1.8 2 5 18 5;g r 5 17 15 19;o p 0 12 8 12 6 15 2 15;o p 12 12 20 12 18 15 14 15;p l .9 4 5 1 12;p l .9 4 5 7 12;p l .9 16 5 13 12;p l .9 16 5 19 12",
    "dial": "g l 1.8 2 15 4 13;g l 1.8 1 8 4 9;g l 1.8 5 2 7 5;g l 1.8 15 2 13 5;g l 1.8 19 8 16 9;g l 1.8 18 15 16 13;s c 10 11 6.4;p c 10 11 4.8;f l 2.2 10 11 13.4 6.4",
    "clock": "n c 10 10 9.5;m c 10 10 7.6;k l 1.8 10 4 10 10 14 12",
    "switch": "s r 5 1 15 19;k r 7 3 13 17;e r 7.6 3.6 12.4 10;p r 9 5 11 8",
    "pipe": "s l 5 0 5 10 5 10 15 20 15;c l 1.8 0 5 10 5 10 15 20 15;p r 2 1 4 9;p r 16 11 18 19",
    "crate": "n r 1 1 19 19;w r 3 3 17 17;n l 2.4 3 3 17 17;n l 2.4 3 17 17 3",
    "up": "g p 10 1 18 10 2 10;g r 7 9 13 19",
    "down": "g p 10 19 18 10 2 10;g r 7 1 13 11",
    "fish": "c p 1 10 6 5.4 11 5.4 15 10 11 14.6 6 14.6;c p 13 10 19 4 18 10 19 16;k c 5.4 9 1.2;p l 1 9 7 10 10 9 13",
    "wave": "c l 2.2 0 7 3 4 7 7 10 4 13 7 17 4 20 7;c l 2.2 0 13 3 10 7 13 10 10 13 13 17 10 20 13;c l 2.2 0 19 3 16 7 19 10 16 13 19 17 16 20 19",
    "boat": "n p 0 13 20 13 16 19 4 19;w r 9 1 11 13;m p 12 2 18 11 12 11;m p 8 4 8 11 3 11",
    "house": "m r 4 9 16 19;o p 10 1 19 10 1 10;w r 8 13 12 19;c r 13 12 15 14",
    "tower": "p p 7 5 13 5 15 19 5 19;s r 5 4 15 6;g r 8 1 12 4;k r 9 8 11 10;k r 8.6 14 11.4 19",
    "door": "p r 3 0 17 20;w r 5 2 15 20;n r 6 4 14 10;n r 6 12 14 18;g c 13 11 1.2",
    "opened": "p r 3 0 17 20;k r 5 2 15 20;e p 5 2 9 5 9 20 5 20",
    "bed": "n r 0 5 2 18;n r 18 9 20 18;c r 2 11 18 15;m r 2 8 8 11;c r 8 9 18 11",
    "roof": "o l 3.4 0 13 10 4 20 13;s r 4 13 6 18;s r 14 13 16 18",
    "wall": "s r 0 2 20 18;k r 0 7 20 8;k r 0 12 20 13;k r 9 2 10 7;k r 4 8 5 12;k r 14 8 15 12;k r 9 13 10 18",
    "person": "m c 10 4 3.6;c p 6 8 14 8 16 14 4 14;n r 6 13 9.4 20;n r 10.6 13 14 20",
    "page": "m r 3 1 17 19;k r 5 4 15 5;k r 5 8 15 9;k r 5 12 13 13;f c 13 16 1.4",
    "star": "g p 10 0 12.6 7 20 7.4 14 12 16.4 19.4 10 15 3.6 19.4 6 12 0 7.4 7.4 7",
    "moon": "p c 9 10 9;- c 13.4 8 7.4",
    "heart": "f c 5.6 6.6 5;f c 14.4 6.6 5;f p 1.4 9.4 18.6 9.4 10 19;g c 5.6 5.6 1.6",
    "pair": "e r 0 5 7 15;g r 13 5 20 15;p l 2 7.6 10 12.4 10;p p 7 10 10 7 10 13;p p 13 10 10 7 10 13",
    "puzzle": "m r 1 6 14 19;m c 7.5 5 3;f r 14 6 20 19;m c 15 12.5 2.8",
    "hook": "s r 8.6 0 11.4 8;s l 2.8 10 8 14 11 13 16 9 18 5 15;g r 6 5 14 8",
    "animal": "n r 5 8 16 14;n r 1 4 6 9;n p 1 5 2 0 4 4;n p 4 5 6 0 7 5;n r 5 14 7 19;n r 14 14 16 19;n l 1.6 15 9 19 6;k c 3 6 .9",
    "train": "s r 7 7 20 14;o r 13 1 20 8;c r 15 3 18 6;s r 8 2 10 7;k c 4 16 2.8;k c 10.5 16 2.8;k c 16.5 16 2.8;s r 1 9 7 14;p c 4 16 1.4;p c 10.5 16 1.4;p c 16.5 16 1.4",
    "bridge": "n r 0 7 20 10;s c 10 19 9;- c 10 19 6.4;s r 0 10 3 19;s r 17 10 20 19;w r 0 4 20 5;w r 2 4 3 7;w r 9 4 11 7;w r 17 4 18 7",
    "link": "g c 6 10 5.4;- c 6 10 3;o c 14 10 5.4;- c 14 10 3;g l 2.2 9 5.6 11.2 8",
    "robot": "s r 4 6 16 14;c r 6 8 9 11;c r 11 8 14 11;s r 9 2 11 6;f c 10 2 1.8;p r 5 15 15 20;s r 1 15 4 19;s r 16 15 19 19",
    "drill": "g r 5 0 15 5;s p 4 5 16 5 10 20;k l 1.2 5 8 14 10;k l 1.2 7 12 12.4 13.6",
    "check": "e l 3.6 2 11 8 17 18 4",
    "rocket": "p p 10 0 14 6 14 14 6 14 6 6;c c 10 7 2;o p 6 10 2 16 6 15;o p 14 10 18 16 14 15;f p 7 15 13 15 10 20",
    "bee": "p c 6 5.4 4;p c 14 5.4 4;g c 10 12 6;k r 4 9.6 16 11.2;k r 4 13 16 14.6;g r 9 3 11 6",
    "shadow": "v c 10 8 7.4;v r 2.6 8 17.4 17;v p 2.6 16 8 16 5 20;v p 7 16 13 16 10 20;v p 12 16 17.4 16 15 20;g c 7.4 8 1.6;g c 12.8 8 1.6",
    "on": "s r 2 15 18 19;e l 3 10 15 15 4;e c 15.4 3.6 3",
    "off": "s r 2 15 18 19;f l 3 10 15 5 4;f c 4.6 3.6 3",
    "lit": "g l 1.6 0 8 20 8;g l 1.6 2 0 18 16;g l 1.6 18 0 2 16;- c 10 8 7.4;g c 10 8 5.4;s r 7.4 14 12.6 15.4;s r 7.4 16.4 12.6 17.8",
    "dark": "s c 10 8 5.4;k c 10 8 4;s r 7.4 14 12.6 15.4;s r 7.4 16.4 12.6 17.8",
    "step": "m p 4 2 10 2 10 8 17 10 17 13 4 13;g r 1 16 19 19",
    "leg": "s r 6 0 11 7;g c 8.5 8 3;s r 6 9 11 16;s p 5 15 11 15 18 18 18 20 5 20",
    "socle": "c c 10 4 3.6;s r 3 9 17 12;p r 5 12 15 17;s r 3 17 17 20",
    "crucible": "f r 4 4 16 8;s p 2 6 18 6 15 16 5 16;s r 5 17 15 19;f p 5 6 15 6 12 9 8 9",
}
DIGITS = ("####.##.##.####", ".#.##..#..#.###", "###..#####..###", "###..####..####", "#.##.####..#..#",
          "####..###..####", "####..####.####", "###..#..#..#..#", "####.#####.####", "####.####..####")
# What each kind of objective asks for.
ACTIONS = {
    "Dials": "dial", "Switches": "switch", "Order": "link", "Choose": "search", "Locate": "search", "Hold": "hand", "Tend": "hand",
    "Route": "path", "Pipes": "pipe", "Gears": "gear", "Web": "link", "Match": "pair", "Loads": "scales", "Passage": "path",
    "Logic": "switch", "Beam": "sun", "Winch": "up", "Carry": "hand", "Echo": "wave", "Grow": "hammer", "Gearing": "gear",
    "Needle": "dial", "Trail": "path", "Assembly": "hammer", "Flow": "wave", "Signs": "page", "Seek": "search", "Recall": "eye",
    "Conveyor": "arrow", "Program": "robot", "Clocks": "clock", "Melody": "note", "Pour": "drop", "Rays": "sun", "Silhouettes": "shadow",
    "Pairs": "pair", "Ages": "clock", "Fishing": "fish", "Fragments": "puzzle", "Pulses": "note", "Beat": "note", "Crane": "hook",
    "Talk": "person", "Patch": "leaf", "Sight": "eye", "Sail": "wind", "Tarp": "drop", "Flight": "path", "Sweep": "eye", "Maze": "path",
    "Bloom": "flower", "Slide": "arrow", "Swing": "clock", "Cord": "path", "Leaks": "drop", "Hover": "down", "Tank": "drop",
    "Boiler": "fire", "Haul": "train", "Latch": "switch", "Counter": "switch", "Tour": "path", "Crew": "robot", "Bend": "dial",
    "Descent": "down", "Crossing": "path", "Cover": "lamp", "Sorting": "pair", "Reveal": "search", "Herd": "shadow", "Stars": "star",
    "Plot": "star", "Focus": "sun",
}
# Things named by the objectives, as patterns.
THINGS = tuple((re.compile(rf"\b(?:{words})", re.I), icon) for words, icon in (
    ("suns?\\b|sunlight|ray|light\\b(?! and)|lights\\b|solar", "sun"), ("lamps?\\b|lanterns?|beacon|torch|milestone", "lamp"),
    ("water|spring|fountain|tank|jar|flood|rain|sea\\b|pump", "drop"), ("wind\\b|air\\b|breath|sail|oxygen|current|windmill|glider", "wind"),
    ("batter|power|cable|electr|reactor|dynamo|motor|breaker|generator", "bolt"), ("fire|heat|forge|furnace|boiler|lava|pressure|hearth", "fire"),
    ("wheel|gear|transmission|crank|machine|engine|turbine|conveyor", "gear"), ("crystal|quartz|prism|glass|lens|pane|mirror|shard", "crystal"),
    ("ores?\\b|copper|iron|silicon|ingot|coal|metal|scrap|stone|lode|vein|rocks?\\b|obsidian|fossil", "ore"),
    ("plant|germ|leaf|leaves|harvest|seed|algae|garden|crop|fruit|food|mushroom|forest", "leaf"), ("flower|pollinat", "flower"),
    ("tree|timber|wood|driftwood|plank", "tree"), ("fish|creature", "fish"), ("boat|raft|sail|hull|shuttle|ship|submarine|port\\b|quay|platform", "boat"),
    ("wreck|sonar|buoy|tide|whirlpool|reef|rift", "wave"), ("door|gate|hatch|shutter|lock", "door"), ("station|tower|mast|antenna|summit|lighthouse|probe", "tower"),
    ("maps?\\b|chart|plans?\\b|drawing|journal|archive|file|plates?\\b", "page"), ("bell|melody|sound|beat|rhythm", "note"), ("clock|pendulum", "clock"),
    ("stars?\\b|sky|satellite|telescope", "star"), ("moon|night", "moon"), ("shadow|silhouette", "shadow"), ("heart|unity", "heart"),
    ("animal|bird|grazers|deer|nest", "animal"), ("locomotive|train|rail|wagon", "train"), ("bridge|road|jetty", "bridge"),
    ("automaton|guardian|titan|drone", "robot"), ("drill|quarry|mine\\b", "drill"), ("crate|containers?|parts?\\b", "crate"),
    ("keeper|survivor|colony|trades", "person"), ("rocket|fleet|launch", "rocket"), ("scales|weights|balanc", "scales"), ("lift|hoist|raise", "up"),
    ("pipe|conduit", "pipe"), ("town|house|home|village|hut|workshop|base\\b", "house"),
))
NUMBERS = {word: value for value, word in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split()) if value > 1}
NUMBERS.update(sixteen=16, twenty=20, thirty=30)
CONTENTS = {"bed": "bed", "battery": "bolt", "recycler": "wind", "service": "switch", "beacon": "lamp", "lamp": "lamp", "hive": "bee",
            "fern": "tree", "palm": "tree", "bulb": "tree", "reed": "leaf", "flower": "flower", "door": "door", "firebrick": "fire",
            "tray": "leaf", "soil": "leaf", "deck": "bridge", "track": None, "slab": None, "basin": "drop", "dam": "wall", "pillar": None}
INKS = {"wall": PALE, "pillar": PALE, "glass": CYAN, "door": GOLD, "tray": GREEN, "soil": GREEN, "slab": SLATE, "track": SLATE, "deck": PINE,
        "basin": CYAN, "dam": PALE, "firebrick": COPPER, "bed": ORANGE, "battery": GOLD, "recycler": CYAN, "service": VIOLET, "beacon": GOLD,
        "hive": GOLD, "fern": GREEN, "palm": GREEN, "bulb": VIOLET, "reed": GREEN, "flower": VIOLET, "lamp": GOLD, "plank": PINE, "post": PALE}
# Boards of the other worlds whose objective says too little through its kind and its words. None starts a second line.
STORY = {
    "B01.10": ("hand", "lamp", "clock"), "B02.5": ("hand", "crate", 3), "B02.8": ("wind", "arrow", "bolt"), "B02.10": ("hand", "bolt"),
    "B03.2": ("search", "drop", 4), "B03.8": ("hand", "drop", "check"), "B03.10": ("hand", "drop", "house"), "B04.8": ("hand", "leaf", "clock"),
    "B04.9": ("hand", "leaf", 10), "B04.10": ("hand", "leaf", "clock"), "B05.2": ("search", "tower", 3), "B05.4": ("path", "gear"),
    "B05.10": ("hand", "page"), "B06.1": ("search", "ore", 3), "B06.3": ("dial", "ore", "fire"), "B06.5": ("gear", "arrow"),
    "B06.6": ("dial", "ore", "pair"), "B06.10": ("hand", "gear", "clock"), "B07.3": ("search", "drop", "wind"), "B07.10": ("hand", "drop"),
    "B08.1": ("link", "drop", 3), "B08.8": ("hand", "bee", "flower"), "B08.10": ("hand", "tree", "clock"), "B10.2": ("bolt", "drop", "arrow", "house"),
    "B10.6": ("hand", "lamp", 3), "B10.8": ("sun", "arrow", "rocket"), "B10.9": ("door", "arrow", "person"),
    "C01.6": ("link", "page", 4), "C01.10": ("hand", "ore", "star"), "C02.7": ("dial", "eye", 3), "C02.10": ("hand", "drop", "star"),
    "C03.1": ("path", "fire"), "C03.9": ("hand", "door"), "C03.10": ("link", "fire", "star"), "C04.4": ("search", "wind", 3),
    "C04.10": ("hand", "wind", "star"), "C05.10": ("hand", "sun", "star"), "C06.10": ("hand", "shadow", "star"), "C07.2": ("hand", "fire"),
    "C07.10": ("hand", "ore", "star"), "C08.9": ("hand", "drop", "leaf"), "C08.10": ("hand", "leaf", "star"), "C09.3": ("dial", "sun"),
    "C09.6": ("eye", "clock"), "C09.10": ("hand", "clock", "star"), "C10.1": ("path", "star", 9),
    "C10.6": ("star", "pair", "hammer"), "C10.9": ("hand", "scales", "clock"),
    "D01.10": ("hammer", "house", "up", "wave"), "D02.4": ("hammer", "crate"), "D03.4": ("wave", "search", "boat"), "D04.1": ("search", "tower", 3),
    "D04.5": ("hammer", "wall", 3), "D06.10": ("wave", "search", "down"), "D07.6": ("eye", "note", "hand"), "D08.4": ("drop", "arrow", "person"),
    "D08.10": ("hand", "link", "down"), "D10.1": ("search", "wave", 3), "D10.6": ("hammer", "path", 2),
    "D10.7": ("search", "house", "wave"), "D10.10": ("hand", "wave", "down"),
    "E01.9": ("link", "gear", "up"), "E01.10": ("hand", "gear", "door", "up"), "E02.3": ("gear", "pair"), "E02.4": ("gear", "arrow", "gear", 2),
    "E02.7": ("dial", "drop", 6, "gear", 12), "E02.8": ("gear", "pipe", "tree"), "E02.9": ("hand", "tree", 5), "E03.4": ("pair", "dial", "fire"),
    "E03.5": ("fire", "dial", "check"), "E03.9": ("pipe", "train"), "E04.5": ("bolt", "arrow", "house"), "E04.8": ("hand", "lamp", "house", 4),
       "E06.6": ("link", "robot"),
    "E06.8": ("search", "crate", "arrow"), "E07.4": ("switch", "train", "lamp"), "E07.7": ("hand", "gear", "up"), "E07.8": ("hammer", "tower", "link", "tower"),
    "E08.1": ("hammer", "robot", 4), "E08.4": ("pair", "eye"), "E08.5": ("page", "arrow", "robot"), "E08.10": ("bolt", "arrow", "robot", 2),
    "E09.3": ("hammer", "hook"), "E09.5": ("gear", "robot"), "E09.9": ("dial", "robot"), "E10.2": ("hand", "bolt", 3),
    "E10.6": ("link", "robot", "down"), "E10.7": ("hammer", "dial"), "E10.9": ("search", "path"), "E10.10": ("hand", "robot", "up"),
    "F01.5": ("hand", "fire", "house", 4), "F01.8": ("hand", "lamp", 3), "F02.8": ("person", "arrow", "hand"), "F03.2": ("pair", "lamp"),
    "F03.4": ("hammer", "tree", 4), "F03.8": ("hand", "crystal", 3), "F04.2": ("hammer", "up", "tower", 3), "F04.3": ("hand", "lamp", "tower", 3),
    "F05.3": ("hand", "lamp", 3), "F05.6": ("lamp", "arrow", "shadow"), "F06.1": ("hand", "gear", "up"), "F06.7": ("search", "sun", "moon"),
    "F07.3": ("hand", "crystal", "check"), "F07.6": ("search", "crystal"), "F08.3": ("hand", "lamp"), "F08.9": ("pipe", "sun"),
    "F09.1": ("search", "gear", 6), "F09.3": ("clock", "gear", 2), "F09.5": ("hand", "crystal", 2), "F10.2": ("hand", "sun", "arrow", "lamp"),
    "B01.3": (("battery", 1), "arrow", "wind"), "B02.6": (("cable", 5), "arrow", "bolt"), "B07.2": (("probe", 3), "arrow", "tower"),
    "B07.5": (("air module", 3), "arrow", "tower"), "B09.6": (("satellite", 1), "arrow", "rocket"), "C01.9": (("earth crystal", 3), "arrow", "star"),
    "C03.8": (("glowing alloy", 3), "arrow", "fire", "link"), "C07.3": ("eye", ("ore", 5), "pair"), "C08.3": (("remedy", 3), "arrow", "animal"),
    "C09.2": (("gear", 1), "hammer", "clock"), "C10.10": (("heart", 1), "arrow", "star"), "D01.3": (("driftwood", 1), "hammer", "boat"),
    "D01.4": (("driftwood", 3), "hammer", "drop"), "D02.6": (("rope", 4), "hammer", "wind", "boat"),
    "D02.7": (("canvas sail", 1), ("rudder blade", 1), "hammer", "boat"), "D04.2": (("city key", 1), "arrow", "door"),
    "D05.6": (("rotor", 1), "arrow", "wave"), "D06.3": (("hull ring", 6), ("sea ore", 2), "hammer", "boat"), "D07.8": (("adapter", 1), "arrow", "door"),
    "D08.7": (("food", 12), "pair", "person"), "D09.5": ("eye", ("regulator valve", 3), "dial"), "D09.10": ("hand", "check", "clock"),
    "E01.3": (("old timber", 2), "hammer", "house"), "E04.2": (("copper ore", 12), "dial", "bolt"), "E10.8": ("switch", "robot", "check"),
    "F01.10": (("portable beacon", 1), "arrow", "house"), "F02.9": (("medallion", 1), "dial", "door"), "F03.9": (("strong crystal", 1), "arrow", "up"),
    "F05.5": (("glowing seed", 2), "arrow", "drop"), "F05.10": (("glowing seed", 1), "arrow", "tree"), "F07.2": (("quartz piece", 12), "fire", "dial", "crystal"),
    "F07.5": (("fine pane", 6), "pair", "crystal"), "F07.7": (("safety filter", 1), "arrow", "sun"), "F09.2": (("clock module", 3), "pair", "clock"),
    "F10.7": ("hand", "sun", "bolt", 100), "F10.9": ("dial", "clock", "sun"), "F10.10": ("hand", "sun", "up"),
    "B01.6": ("hammer", "wall", 3), "B03.3": ("page", "drop", 4, "arrow", "search"), "B04.2": ("search", "leaf", 3, "arrow", "check"),
    "B06.2": ("search", "ore", "arrow", "drill"), "B06.7": ("dial", "gear", None, "crate", "down", "arrow", "bolt"),
    "B06.9": ("dial", "gear", "arrow", "ore", 10), "B07.9": ("dial", None, "drop", "scales", "fire"),
    "C05.4": ("sun", "arrow", "crystal", "arrow", "sun", 3), "C05.5": ("sun", 3, "arrow", "crystal", "arrow", "sun"), "C06.8": ("dial", "person", 3),
    "C10.5": ("socle", 9, "pipe", "arrow", "crucible"), "C10.7": ("dial", "socle", 9, "scales"),
    "D09.7": ("search", "page", None, "wave", "arrow", "down"), "E03.7": ("dial", "gear", 2), "E04.4": ("search", "gear", "arrow", "bolt", 10),
    "E04.10": ("bolt", "scales", "house", 3), "E05.1": ("hand", "eye", 2, "arrow", "lamp"),
    "E05.2": ("on", "on", "arrow", "lit", None, "on", "off", "arrow", "dark"),
    "E05.3": ("on", "off", "arrow", "lit", None, "off", "off", "arrow", "dark"), "E05.4": ("on", "arrow", "dark", None, "off", "arrow", "lit"),
    "E05.5": ("step", "arrow", "lit", None, "path", "arrow", "lit"), "E05.6": ("step", 3, "arrow", "lit"),
    "E05.8": ("on", "off", "off", "arrow", "lit", None, "on", "off", "on", "arrow", "dark"),
    "E05.9": ("person", "arrow", "opened", None, "person", "crate", "arrow", "door"),
    "E05.10": ("on", "on", "on", "arrow", "opened", None, "off", "off", "on", "arrow", "door"), "E06.7": ("dial", "arrow", "robot", "path", 4),
    "E06.9": ("dial", None, "gear", "scales", "gear", "scales", "gear"), "E07.2": ("pipe", "train", "arrow", "house", 2),
    "E10.4": (1, "arrow", 2, "arrow", 3, None, "lamp", "leg", "heart"), "B09.9": ("search", "path", "arrow", "rocket"), "F05.2": ("search", "path", 3), "F09.4": ("dial", "gear", 3),
    "F10.3": ("hammer", "crystal", 3), "F10.5": ("dial", "crystal", 3, "arrow", "sun"),
}
# Boards of the valley, by district and objective: icons, objects as (name, number), or numbers.
VALLEY = {
    "awakening": {0: ("path", "leaf", "drop"), 1: (("wood", 12), ("flint", 2)), 2: ("hammer", ("axe", 1)), 4: ("hammer", ("campfire", 1)), 5: (("coal", 4), "drop"),
                  6: ("page", 3), 7: ("dial", "page"), 8: ("search", ("tablet", 1)), 9: (("tablet", 1), "arrow", "door")},
    "forgotten-village": {"square": ("search", "tower"), "rubble": ("ore", 5), "bucket": ("search", ("bucket", 1)), "well": (("bucket", 1), "arrow", "drop"),
                          "flax": ("leaf", 6), "rope": ("leaf", 6, "arrow", ("rope", 1)), "bridge": ("hammer", "bridge", 6), "fragments": ("search", "puzzle", 3),
                          "map_table": ("puzzle", "wave"), "statue": ("person", "sun"), "lever": (("rope", 1), "arrow", "door"), "ledger": ("page", "fire")},
    "ancient-forge": {"outcrop": ("search", "ore", 4), "copper": (("copper", 8),), "iron": (("iron", 8),), "wood": (("wood", 1),), "clay": (("clay", 1),),
                      "bench": (("copper", 1), "hammer", ("reinforced pickaxe", 1)), "hearth": (("wood", 1), "fire", ("charcoal", 1)), "kiln": ("fire", "dial"), "mold": (("alloy", 1), "arrow", ("key mold", 1)),
                      "anvil": ("hammer", ("temple key", 1)), "console": (("temple key", 1), "arrow", "door")},
    "water-temple": {"gate": (("temple key", 1), "arrow", "door"), "bench": ("hammer", ("bucket", 1)), "spring": (("bucket", 1), "drop"), "intake": ("ore", 3),
                     "channel": ("wall", 6), "wheel": ("gear", 6), "conduit": ("pipe", 3), "basin": ("drop", "scales"), "valve": ("drop", "dial"),
                     "crystal": ("hand", ("blue crystal", 1)), "generator": (("blue crystal", 1), "arrow", "bolt")},
    "observatory": {"ramp": ("hammer", "up", 4), "bench": (("lens", 2), "hammer", ("spyglass", 1)), "lens": ("search", "crystal", 3), "dome": (("copper panel", 8), "arrow", "roof"),
                    "mounts": ("crystal", "arrow", "eye"), "telescope": ("star", "dial"), "chart": ("star", "page"), "mirror": ("moon", "dial"),
                    "projector": ("lamp", "page"), "map": ("page",)},
    "depths": {"equipment": ("hand", ("metal pick", 1), ("headlamp", 1)), "hoist": ("gear", "down"), "support": ("hammer", "tree", 4), "drawbridge": ("crate", "scales", "bridge"),
               "crystals": (("conducting crystal", 4),), "plaques": ("page", 3), "guide": (("conducting crystal", 2), "arrow", "lamp"), "junction": ("path", "search"), "generator": (("conducting crystal", 1), "arrow", "bolt")},
    "power-grid": {"plans": ("page",), "survey": ("search", "tower", 5), "wire": ("hammer", ("conductor", 1)), "generator": ("bolt", 2), "segment": (("conductor", 1), "link"),
                   "frequency": ("bolt", "dial"), "regulator": ("scales", "bolt"), "switches": ("switch", "bolt"), "pylon": ("tower",), "distribution": ("switch", "check")},
    "floating-islands": {"stone": (("lightstone", 6),), "bench": (("lightstone", 1), "hammer", ("grappling hook", 1)), "counterweight": ("crate", "scales"), "lift": ("up",), "return_beacon": ("lamp",),
                         "module": ("hand", ("navigation module", 1)), "grapple": (("grappling hook", 1), "arrow", "link"), "launcher": ("hammer", "wind", 4),
                         "beacon": ("lamp", 3), "land": ("down",), "ring": ("dial", 3), "chest": ("crate",)},
    "ancient-memory": {"gate": ("door",), "capsules": ("search", ("memory capsule", 5)), "projector": ("crystal", 2, "arrow", "eye"), "register": ("page",),
                       "plans": ("search", "page", 3), "prototype": ("hammer", "gear", 4), "calibration": ("eye", "note", "hand"), "return_mode": ("switch",), "sentinel": ("person",)},
    "great-return": {"depot": ("page", 6), "worksite": ("hammer", "tower"), "feeds": ("bolt", 5), "replicas": (("replica crystal", 3), "arrow", "tower"), "rings": ("dial", 3),
                     "key_socket": (("central key", 1), "arrow", "door"), "clear": ("ore", 6), "beacon": ("lamp",), "console": ("switch", "check")},
}


# Content of a board: icons, (object, number) and numbers, from left to right.
def named(goal, taken=()):
    """Icons of the things which an objective names, in the order of its words."""
    found = sorted((match.start(), icon) for pattern, icon in THINGS for match in (pattern.search(goal),) if match)
    return [icon for icon in dict.fromkeys(icon for _, icon in found) if icon not in taken]


def number(goal):
    return next((NUMBERS[word] for word in re.findall(r"[a-z]+", goal.lower()) if word in NUMBERS), None)


def drawn(name):
    """Whether an object has a model of its own."""
    return ALIASES.get(name, name) in MODELS


def content(task, story):
    """What the board of an objective shows."""
    known = STORY.get(f"{story.mission.name}.{story.step+1}") if hasattr(story, "mission") else None
    if type(task).__name__ == "Order" and (not known or known[0] == "link"):
        # One sign after the other, above what they make.
        steps = [part for index in range(len(task.order)) for part in ("arrow", index+1)][1:]
        things = [part for part in known[1:] if not isinstance(part, int)] if known else named(task.goal, ("link",))[:2]
        return (*steps, *([None, *things] if things else ()))
    if known:
        return known
    action = ACTIONS.get(type(task).__name__)
    goal, count = task.goal, number(task.goal)
    things = named(goal, (action,))
    objects = Counter()
    if getattr(task, "items", None):
        for index in range(len(task.cells(story))):
            if task.item(index):
                objects[task.item(index)] += task.amount*task.per
    objects = objects or Counter(getattr(task, "cost", None) or task.takes)
    shown = [(name, amount) for name, amount in objects.items() if drawn(name)][:3]
    product = getattr(task, "product", None)
    if product or shown:
        result = shown or things[:1]
        if not shown and count:
            result = [*result, count]
        if product:
            result = [*result, "hammer", (product, getattr(task, "count", 1)) if drawn(product) else (things or ["gear"])[-1]]
        else:
            # Objects to find come after the action, objects to use come before their place.
            taken = getattr(task, "look", "") == "take" or action
            result = [action or "hand", *result] if taken else [*result, "arrow", (things or ["hand"])[0]]
        return tuple(result)
    first = action or ("hand" if getattr(task, "look", "") == "take" else "hammer")
    return (first, *things[:2], *([count] if count else []))


# Drawing of a board, facing +z.
def block(vertices, center, extent, material):
    """A box, with x to the right of the reader: the view shows the x axis to the left."""
    cuboid(vertices, (-center[0], *center[1:]), extent, material)


def covers(shape, values, x, y):
    """Whether a shape of a drawing covers a point."""
    if shape == "c":
        return math.hypot(x-values[0], y-values[1]) <= values[2]
    if shape == "r":
        return values[0] <= x <= values[2] and values[1] <= y <= values[3]
    points = list(zip(values[shape == "l"::2], values[1+(shape == "l")::2]))
    if shape == "l":
        for (a, b), (c, d) in zip(points, points[1:]):
            along = max(0., min(1., ((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
            if math.hypot(x-a-along*(c-a), y-b-along*(d-b)) <= values[0]/2:
                return True
        return False
    inside = False
    for (a, b), (c, d) in zip(points, points[1:]+points[:1]):
        if (b > y) != (d > y) and x < a+(y-b)*(c-a)/(d-b):
            inside = not inside
    return inside


@lru_cache(None)
def strokes(name):
    """Rows of a drawing: (row, first column, number of columns, material)."""
    layers = []
    for layer in ICONS[name].split(";"):
        ink, shape, *values = layer.split()
        layers.append((PENS.get(ink), shape, [float(value) for value in values]))
    layers.reverse()
    result = []
    for row in range(GRAIN):
        inks = [next((ink for ink, shape, values in layers if covers(shape, values, column+.5, row+.5)), None) for column in range(GRAIN)]
        column = 0
        for ink, run in groupby(inks):
            size = len(list(run))
            if ink is not None:
                result.append((row, column, size, ink))
            column += size
    return result


def draw_icon(vertices, name, x, y, size, depth=.09):
    step = size/GRAIN
    for row, column, wide, ink in strokes(name):
        block(vertices, (x+(column+wide/2-GRAIN/2)*step, y+(GRAIN/2-row-.5)*step, depth), (wide*step, step, .05), ink)


def draw_number(vertices, value, x, y, size):
    """Digits on five rows. Return their width."""
    step, digits = size/5, str(value)
    for place, digit in enumerate(digits):
        for index, mark in enumerate(DIGITS[int(digit)]):
            if mark == "#":
                block(vertices, (x+(place*4+index % 3+.5)*step, y+(2-index//3)*step, .09), (step, step, .06), PALE)
    return (len(digits)*4-1)*step


def draw_object(vertices, name, x, y, size):
    from .render import quad

    for corners, normal, material in faces(name):
        quad(vertices, tuple((a*size/2-x, y+b*size/2, .16+c*size*.14) for a, b, c in corners), normal, BASE+material)


def width(part):
    if isinstance(part, int):
        return .24*len(str(part))+.12
    if isinstance(part, tuple):
        return .74+(.24*len(str(part[1]))+.06 if part[1] > 1 else 0)
    return .5 if part == "arrow" else .74


def draw_parts(vertices, parts, x, y, room, scale=None):
    """The parts centred in the room, on two lines when they are many."""
    if None in parts:
        cut = parts.index(None)
        lines = parts[:cut], parts[cut+1:]
        scale = min(1.05, *(room/sum(map(width, line)) for line in lines))
        for line, high in zip(lines, (.4, -.4)):
            draw_parts(vertices, line, x, y+high, room, scale)
        return
    total = sum(map(width, parts))
    if scale is None and total > room*1.25:
        cut = min(range(1, len(parts)), key=lambda index: abs(sum(map(width, parts[:index]))-total/2))
        draw_parts(vertices, parts[:cut], x, y+.4, room)
        draw_parts(vertices, parts[cut:], x, y-.4, room)
        return
    scale = scale or min(1.05, room/total)
    at = x-total*scale/2
    for part in parts:
        wide = width(part)*scale
        if isinstance(part, int):
            draw_number(vertices, part, at+.06*scale, y, .34*scale)
        elif isinstance(part, tuple):
            block(vertices, (at+.37*scale, y, .06), (.68*scale, .68*scale, .04), CREAM)
            draw_object(vertices, part[0], at+.37*scale, y, .56*scale)
            if part[1] > 1:
                draw_number(vertices, part[1], at+.76*scale, y-.1*scale, .3*scale)
        else:
            draw_icon(vertices, part, at+wide/2, y, (.42 if part == "arrow" else .66)*scale)
        at += wide


def frame(vertices, site):
    for x in (-WIDE/2+.12, WIDE/2-.12):
        block(vertices, (x, (MIDDLE+TALL/2)/2, -.1), (.16, MIDDLE+TALL/2, .16), WOOD)
    block(vertices, (0, MIDDLE, 0), (WIDE, TALL, .1), DARK)
    for y in (-1, 1):
        block(vertices, (0, MIDDLE+y*(TALL/2-.04), .06), (WIDE, .08, .08), PINE)
    for x in (-1, 1):
        block(vertices, (x*(WIDE/2-.04), MIDDLE, .06), (.08, TALL, .08), PINE)
    if site:
        # Striped barrier and two lamps: work in progress.
        for index in range(12):
            block(vertices, ((index-5.5)*WIDE/12, MIDDLE-TALL/2-.2, .03), (WIDE/12, .22, .1), ORANGE if index % 2 else PALE)
        for x in (-1, 1):
            block(vertices, (x*(WIDE/2-.12), MIDDLE+TALL/2+.12, -.05), (.22, .24, .22), ORANGE)


def plan_board(plan, quarter):
    """Site seen from above, the way the reader of the board sees it, and its contents."""
    plan = [(kind, [tuple(cell) for cell in cells]) for kind, cells in plan]
    right, down = ((-1, 0), (0, 1), (1, 0), (0, -1))[quarter], ((0, 1), (1, 0), (0, -1), (-1, 0))[quarter]
    order = {kind: 0 for kind in (*STRIPS, "basin")}
    ink, counts = {}, Counter(kind for kind, _ in plan)
    for kind, cells in sorted(plan, key=lambda piece: order.get(piece[0], 1)):
        if kind not in ROOFS:
            for x, _, z in cells:
                ink[x*right[0]+z*right[1], x*down[0]+z*down[1]] = INKS.get(kind, PALE)
    parts = [(icon, sum(counts[kind] for kind in counts if CONTENTS.get(kind) == icon)) for icon in
             dict.fromkeys(CONTENTS.get(kind) for kind in counts) if icon]
    if any(kind in ROOFS for kind in counts):
        parts.append(("roof", 1))

    def build(vertices):
        frame(vertices, True)
        side = .95 if parts else 0.
        low = [min(cell[axis] for cell in ink) for axis in (0, 1)] if ink else [0, 0]
        high = [max(cell[axis] for cell in ink) for axis in (0, 1)] if ink else [0, 0]
        step = min((WIDE-.4-side)/(high[0]-low[0]+1), (TALL-.35)/(high[1]-low[1]+1), .26)
        for (x, z), material in ink.items():
            block(vertices, ((x-(low[0]+high[0])/2)*step-side/2, MIDDLE-(z-(low[1]+high[1])/2)*step, .08), (step*.88, step*.88, .06), material)
        rows = parts[:4]
        for row, (icon, amount) in enumerate(rows):
            y = MIDDLE+((len(rows)-1)/2-row)*.42
            draw_icon(vertices, icon, WIDE/2-.75, y, .36)
            if amount > 1:
                draw_number(vertices, amount, WIDE/2-.5, y, .24)

    return build


def parts_board(parts):
    def build(vertices):
        frame(vertices, False)
        draw_parts(vertices, parts, 0, MIDDLE, WIDE-.4)

    return build


def halo(vertices):
    for index in range(28):
        angle = math.tau*index/28
        if index % 7:
            block(vertices, (2.25*math.cos(angle), 2.25*math.sin(angle), -.25), (.17, .17, .08), LIT)


def aura(vertices):
    for a in range(-10, 11):
        reach = math.sqrt(110-a*a)*.25
        block(vertices, (0, a*.25, -.32), (2*reach, .25, .02), LIT)


def column(vertices):
    """Light above a distant board, for the player who looks for the next place."""
    block(vertices, (0, 34, 0), (.7, 60, .7), LIT)


# Place of a board.
def sees(solid, eye, point):
    """Whether no block stands between the eye and the face of a board."""
    steps = max(1, int(math.dist(eye, point)*2))
    return not any(solid(*(math.floor(a+(b-a)*step/steps) for a, b in zip(eye, point))) for step in range(1, steps))


def find(solid, target, reference, near, away, taken=(), area=None, seen=True, floor=True):
    """Free place close to a target, on the side of a reference point: (x, y, z), or None.

    `area` is kept clear, `seen` asks for a view from the reference point, `floor` for ground under the board.
    """
    tx, ty, tz = (math.floor(value) for value in target)
    known, tests = {}, 0
    block_at = solid

    def solid(*cell):
        if cell not in known:
            known[cell] = block_at(*cell)
        return known[cell]

    eye = reference[0], reference[1]+EYE, reference[2]
    places = []
    for a in range(-away, away+1):
        for c in range(-away, away+1):
            far, close = math.hypot(a, c), math.hypot(tx+a+.5-reference[0], tz+c+.5-reference[2])
            if near <= far <= away and close >= CLEAR:
                places.append((far+.45*close, tx+a, tz+c))
    for _, x, z in sorted(places):
        if (any(math.hypot(x-a, z-c) < 2.4 for a, c in taken)
                or area and area[0]-2 <= x <= area[2]+2 and area[1]-2 <= z <= area[3]+2):
            continue
        for y in (ty, ty+1, ty-1, ty+2, ty-2, ty-3, ty-4):
            if ((not floor or solid(x, y-1, z))
                    and not any(solid(x+i, y+h, z+k) for i in (-1, 0, 1) for k in (-1, 0, 1) for h in range(3))):
                if not seen or sees(solid, eye, (x+.5, y+MIDDLE, z+.5)):
                    return x+.5, float(y), z+.5
                tests += 1
                if tests == TESTS:
                    return None
                break
    return None


class Board:
    """The board of the present objective, kept until the next one."""

    def __init__(self):
        self.key = self.place = self.make = self.build = self.drawn = None
        self.yaw, self.side = 0., None
        self.tried = None        # last position of the player who has not seen the board yet, else None

    def choose(self, session):
        """Key of the objective, with what makes its board, or None."""
        if session.save_key == SAVE_KEY:
            goal = objective(session)
            if not goal:
                return None
            mission, key, cell = goal
            district = session.campaign.districts[mission]
            if mission == AWAKENING and key == 3:
                x, z = session.world.site
                return (mission, key), district.position((x+2, 1, z+2)), 5, lambda quarter: plan_board(
                    [("bed" if kind == "bed" else "post" if place[1] < 3 else "roof", [place]) for place, kind in session.world.shelter.plan()], quarter)
            parts = VALLEY.get(mission, {}).get(key)
            return parts and ((mission, key), district.position(cell), 3, lambda quarter: parts_board(parts))
        story = session.world
        if story.over:
            return None
        task, key = story.current, (story.index, story.step)
        if isinstance(task, Build):
            x0, z0, x1, z1 = task.area
            return key, task.center(), max(x1-x0, z1-z0)//2+2, lambda quarter: plan_board(list(task.plan_of(task)), quarter)
        target = task.target(story, session.position) if task.guided else None
        if target is None:
            # The place itself has to be found: the board stands at the site of the mission, or in front of the player there.
            x, y, z = session.position
            a, c = story.mission.site
            if math.hypot(a-x, c-z) > AFAR and not story.step:
                target = a, session.campaign.height(a, c)+1, c
            else:
                target = x+4*math.sin(session.yaw), y, z+4*math.cos(session.yaw)
        return key, target, 3, lambda quarter: parts_board(content(task, story))

    def update(self, session):
        """Set the board when the objective changes. It turns to the player until it is seen from close."""
        story = session.world
        key = (story.index, story.step, story.over) if hasattr(story, "missions") else None
        chosen = None
        if key is None:
            chosen = self.choose(session)
            key = chosen and chosen[0]
        position = tuple(session.position)
        if key != self.key:
            self.key, self.place, self.side, self.tried = key, None, None, None
            chosen = chosen or self.choose(session)
            if chosen:
                self.make = chosen[3]
                self.place, seen = self.settle(session, chosen, position)
                if self.place:
                    self.face(position)
                    self.tried = None if seen else position
        elif self.place and self.tried:
            self.face(position)
            if math.dist(self.place, position) > AFAR*.75 or math.dist(self.tried, position) < 3:
                return
            self.tried = position
            x, y, z = self.place
            if sees(self.solid(session), (position[0], position[1]+EYE, position[2]), (x, y+MIDDLE, z)):
                self.tried = None
                return
            chosen = chosen or self.choose(session)
            place, seen = self.settle(session, chosen, position) if chosen else (None, False)
            if seen:
                self.place, self.tried = place, None
                self.face(position)

    def face(self, position):
        self.yaw = math.atan2(position[0]-self.place[0], position[2]-self.place[2])
        side = round(self.yaw/(math.pi/2)) % 4
        if side != self.side:
            self.side, self.build = side, self.make(side)

    @staticmethod
    def solid(session):
        world = session.campaign
        return getattr(world, "solid", None) or (lambda x, y, z: world.block(x, y, z) not in (None, WATER))

    def settle(self, session, chosen, position):
        """Best place of a board, and whether the player sees it from close."""
        story, solid, (_, target, near, _) = session.world, self.solid(session), chosen
        taken, area = [], None
        if hasattr(story, "missions"):
            if isinstance(story.current, Build):
                area = story.current.area
            else:
                cells = getattr(story.current, "cells", None)
                taken = [(cell[0], cell[2]) for cell in (*(cells(story) if callable(cells) else ()), *story.current.consoles())]
        if math.dist(target, position) <= AFAR:
            for reach, kept in ((5, taken), (9, ())):
                place = find(solid, target, position, near, near+reach, kept, area)
                if place:
                    return place, True
        for reach, kept in ((5, taken), (9, ())):
            place = find(solid, target, position, near, near+reach, kept, area, seen=False)
            if place:
                return place, False
        # No ground there: beside the player, else afloat near the target.
        place = find(solid, position, position, 5, 9, taken, area)
        return (place, True) if place else (find(solid, target, position, near, near+9, (), area, False, False), False)

    def draws(self, ui, session, params):
        """Scene draws of the board and of its halo. `params` depends on the place, or is None for the valley."""
        meshes, clock = session.finale_meshes, ui.time()
        name = ("board", session.save_key, self.key, self.side)
        if self.drawn not in (None, name) and self.drawn in meshes.handles:
            ui.mesh_release(meshes.handles.pop(self.drawn))
        self.drawn = name
        if not self.place:
            return []
        x, y, z = self.place
        shade = params(self.place)
        draws, away = [], math.dist(self.place, session.position)
        if away > NIGH:
            draws.append({"mesh": upload(ui, meshes, ("board column",), column), "at": self.place, "params": shade, "blend": True,
                          "scale": max(1., away/90),        # as wide to the eye from anywhere
                          "color": f"#ffffff{round(min(1., (away-NIGH)/40)*110):02x}"})
        if away > REACH:
            return draws
        turn = self.yaw/math.tau
        middle = (x, y+MIDDLE, z)
        beat = 1+.04*math.sin(clock*2.2)
        draws += [{"mesh": upload(ui, meshes, name, self.build), "at": self.place, "turn": (turn, 0, 0), "params": shade},
                  {"mesh": upload(ui, meshes, ("board halo",), halo), "at": middle, "scale": beat, "turn": (turn, 0, 0), "params": shade}]
        for index in range(3):
            draws.append({"mesh": upload(ui, meshes, ("board aura",), aura), "at": middle, "scale": (.8+.22*index)*beat, "turn": (turn, 0, 0),
                          "params": shade, "blend": True, "color": f"#ffffff{26-6*index:02x}"})
        return draws
