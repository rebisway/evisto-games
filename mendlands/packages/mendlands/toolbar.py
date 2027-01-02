"""Painted buttons, on the bar above the scene and in the windows. Their name and their key show under the pointer."""
import math
import time

from .flora import pictured

SHEET = "assets/icons.png"
COLUMNS, ROWS = 10, 16
# places in the picture, row by row, made by probes/icons.py then tools/make_icons.py
ICONS = ("pause", "play", "speed", "day", "quality", "view_above", "view_eyes", "view_behind", "view_fly", "who",
         "menu", "collect", "plant", "build", "craft_shop", "take_apart", "give_up", "turn_place", "birch", "bush",
         "pine", "spruce", "oak", "storage", "sorting", "basin", "board", "wheelbarrow", "bucket", "person0",
         "person1", "person2", "scrap_wood", "scrap_metal", "scrap_rubber", "gravel", "mixed_waste", "organic_waste", "scrap_glass", "scrap_plastic",
         "inert_residue", "tongs", "rake", "hammer", "saw", "spade", "store", "pipe", "pump", "sand",
         "charcoal", "filter", "rain_sheet", "water_tower", "missions", "shelter", *(f"person{n}" for n in range(3, 9)), "knowledge", "improve", "garden", "vegetables",
         "market", "road", "soil", "soiled_earth", "meals", "animals", "priorities", "up", "down", "journal", "lake", "filter_bed", "fish", "sound", "sound_off", "kit", "search", "papers", "mound", "garage", "loader", "tank", "commands", "pen", "rabbits", "birds", "deer", "energy", "solar", "gather", "valve", "reserve", "nursery", "slopes", "battery", "wheel", "belt", "compost", "composter", "vault", "lookout", "mountain", "ditches", "pickaxe",
         "grain", "flour", "bread", "mill", "bakery", "field", "seed_bank", "river", "stands", "lentils",
         "beech", "larch", "juniper", "willow", "robinia", "poplar", "elder", "baobab", "fever_tree", "acacia", "palm", "thorn", "olive", "almond", "umbrella_pine", "cypress", "cistus",
         "jay", "stag", "hare", "kingfisher", "coypu", "weaver", "warthog", "gazelle", "hoopoe", "goat",
         "lime", "apple", "aspen", "hornbeam", "wild_rose", "horse", "marmot", "stork", "zones", "trail", "washer")
PAINTED = COLUMNS * max(0, ROWS - 10)      # first icon probes/icons.py paints: the window only holds the last ten rows
PLATE, OVER, CHOSEN, EDGE = "#2C363C", "#3D4B53", "#5E4A26", "#FFC84A"
TEXT, PALE, GOOD, SHORT = "#F0F0EC", "#9BB0B4", "#9BC48A", "#E8A33D"
FREE = 1400.                # units of the bar before its figures
LETTER = 9.6                # mean width of a letter of size 1, in the units of a panel 1682 wide
WIDE, HIGH = 1682., 102.     # units of the bar
SIDE, STEP = 56., 61.       # of a button, and from one to the next
LINE, LOWER = 71., 91.      # heights of the two lines under them
MESSAGE = 1230.             # units of a message, before the figures
NAMED, LEAST = 176., 165.   # from a portrait with its name to the next, and the least it needs


class Panel:
    """A flat drawing which takes clicks, measured from its top left corner."""
    lights = ()             # names of the buttons which shine, see opening.py

    def __init__(self):
        self.down = False

    def begin(self, ui, wide, high, background=None, fill=False):
        """`fill`: the drawing takes the room there is, its shape being about this one."""
        self.ui, self.wide, self.high = ui, wide, high
        ui.begin_canvas((0, wide), (0, high), height=None if fill else high / wide, background=background, mouse=True)
        pointer = ui.mouse()
        self.pointer = (pointer[0], high - pointer[1]) if pointer else None
        pressed = bool(pointer and pointer[2])
        self.clicked, self.down = pressed and not self.down, pressed
        self.caption = None

    def end(self):
        """The caption comes last, over the rest."""
        if self.caption:
            text, x, y = self.caption
            half = .5 * LETTER * len(text) + 8
            x = min(self.wide - half, max(half, x))
            y = min(self.high - 12, y)
            self.box(x - half, y - 11, 2 * half, 22, "#11171A", EDGE)
            self.text(text, x, y, TEXT, .9, "center")
        self.ui.end_canvas()

    def over(self, x, y, wide, high):
        return bool(self.pointer) and 0 <= self.pointer[0] - x < wide and 0 <= self.pointer[1] - y < high

    def box(self, x, y, wide, high, fill, edge=None):
        top, low = self.high - y, self.high - y - high
        self.ui.polygon([(x, low), (x + wide, low), (x + wide, top), (x, top)], fill, edge or fill, 1.5)

    def frame(self, x, y, wide, high, color):
        """Four thick lines."""
        for a, b, w, h in ((x, y, wide, 4), (x, y + high - 4, wide, 4), (x, y, 4, high), (x + wide - 4, y, 4, high)):
            self.box(a, b, w, h, color)

    def text(self, text, x, y, color=TEXT, size=1., align="right"):
        """`align` is the side of the point where the text is."""
        self.ui.label(text, (x, self.high - y), color, size, align)

    def picture(self, name, x, y, side, opacity=1.):
        n = ICONS.index(pictured(name))
        self.ui.sprite(SHEET, (x + side / 2, self.high - y - side / 2), width=side, height=side, part=(n % COLUMNS, n // COLUMNS, COLUMNS, ROWS), opacity=opacity)

    def button(self, name, label, x, y, side, on=False, badge="", dim=False):
        """A painted button. True when it is clicked."""
        over = self.over(x, y, side, side)
        lit = name in Panel.lights
        self.box(x, y, side, side, CHOSEN if on else OVER if over else PLATE, EDGE if on or over else None)
        if lit:
            away = 1.5 + 1.5 * math.sin(6 * time.perf_counter())
            self.frame(x - away, y - away, side + 2 * away, side + 2 * away, EDGE)
        grown = 3 if over else 0
        self.picture(name, x + 2 - grown, y + 2 - grown, side - 4 + 2 * grown, .45 if dim else 1.)
        if badge:
            wide = LETTER * .8 * len(badge) + 7
            self.box(x + side - wide, y + side - 17, wide, 17, "#11171A")
            self.text(badge, x + side - wide / 2, y + side - 8.5, TEXT, .75, "center")
        if over:
            self.caption = label, x + side / 2, y + side + 14
        return over and self.clicked


class Toolbar(Panel):
    """The bar: its buttons follow each other from the left, the figures are on the right."""

    def begin(self, ui):
        super().begin(ui, WIDE, HIGH)
        self.x, self.apart = 0., STEP

    def add(self, name, label, key=None, **look):
        """The next button. True when it is clicked, or when its key is pressed."""
        clicked = self.button(name, f"{label} ({key})" if key else label, self.x, 1, SIDE, **look)
        self.x += STEP
        return bool(clicked or key and len(key) == 1 and self.ui.key(key.lower()))

    def make_room(self, count, after):
        """Share what is free between `count` portraits and the buttons `after` them, for these not to run into the figures."""
        room = (FREE - after * STEP - self.x) / count
        self.apart = min(NAMED, room) if room > LEAST else min(STEP, room)

    def gap(self):
        self.x += 16

    def person(self, number, name, doing, on):
        """A portrait, with what the person is doing when there is room to tell it. True when it is clicked."""
        clicked = self.button(f"person{number}", f"{name} : {doing}", self.x, 1, min(SIDE, self.apart - 3), on=on)
        if self.apart > STEP:
            self.text(name, self.x + SIDE, 19, TEXT, .85)
            self.text(doing, self.x + SIDE, 39, PALE, .70)
        self.x += self.apart
        return clicked

    def advice(self, text, skip):
        """A line under the buttons, and the words which put an end to it. True when they are clicked."""
        self.text(text, 0, LINE, EDGE, .88)
        wide = 7.6 * len(skip) + 16
        x = min(FREE - 90 - wide, 8.8 * len(text) + 16)
        over = self.over(x, LINE - 10, wide, 20)
        self.box(x, LINE - 10, wide, 20, OVER if over else PLATE)
        self.text(skip, x + wide / 2, LINE, TEXT if over else PALE, .75, "center")
        return over and self.clicked

    def message(self, text, color, y):
        """A line under the buttons, smaller when it is long."""
        room = MESSAGE if y == LINE else WIDE - 10
        self.text(text, 0, y, color, min(.86, room / (9.6 * len(text) + 1)))

    def caption_lines(self, text, color):
        """The words of a scene, on as many lines as they need."""
        size, lines = 1.45, [""]
        most = (WIDE - 340) / (LETTER * .92 * size)
        most = min(most, len(text) / math.ceil(len(text) / most) + 9)       # lines of about the same length
        for word in text.split():
            if len(lines[-1]) + len(word) >= most:
                lines.append("")
            lines[-1] = f"{lines[-1]} {word}".strip()
        for n, line in enumerate(lines):
            self.text(line, WIDE / 2, HIGH / 2 - 4 + 32 * (n - (len(lines) - 1) / 2), color, size, "center")

    def figures(self, *lines):
        for n, (text, color) in enumerate(lines):
            self.text(text, WIDE, 9 + 19 * n, color, .85, "left")
