"""The window of the old tank: what each way to raise it takes, then its controls while it is on the cable."""
import textwrap

from .hoist import HEAP, MASS, MOST, RATIOS, WAYS
from .toolbar import EDGE, GOOD, PALE, SHORT, TEXT
from .window import MARGIN, WIDE, Window

VIEW = 174., 134., 27., 215., 9.       # of the gantry, for Game.stand()
LINE = 66
PICTURES = {"winch": "pump", "weight": "gravel", "arms": "person1"}


class HoistWindow(Window):
    title, key = "old_tank", "6"

    def __init__(self):
        super().__init__()
        self.pull = self.brake = False      # the player holds this button now
        self.wanted = None                  # way to begin, or "stop"

    def fill(self, tr, game, hoist):
        view = game.things.hoist
        self.pull = self.brake = False
        y = self.told(tr("tank_story", MASS), 62)
        if hoist.up:
            self.told(tr("tank_is_up"), y + 6, GOOD)
        elif view.busy:
            self.controls(tr, hoist, view, y + 6)
        else:
            self.choices(tr, game, hoist, y + 6)

    def told(self, text, y, color=TEXT):
        for line in textwrap.wrap(text, LINE):
            self.text(line, MARGIN - 8, y + 8, color, .84)
            y += 20
        return y

    def choices(self, tr, game, hoist, y):
        gantry = hoist.gantry
        if not gantry:
            if self.words(tr("build_gantry"), MARGIN, y):
                hoist.build()
                game.stand(*VIEW)
            y = self.told(tr("gantry_why"), y + 36, PALE)
        elif not gantry.built:
            y = self.told(tr("gantry_rises", 100 * gantry.done / gantry.plan.effort), y, SHORT)
        if hoist.broken:
            if self.words(tr("mend_cable"), MARGIN, y + 4) and not hoist.mend():
                self.caption = tr("no_scrap"), WIDE / 2, y + 40
            y += 40
        for way in WAYS:
            y = self.way(tr, game, hoist, way, y + 10)

    def way(self, tr, game, hoist, way, y):
        """What a way takes, its settings and the button to try it."""
        y = self.heading(tr("way_" + way), y)
        self.picture(PICTURES[way], MARGIN, y, 62)
        x, lacking = MARGIN + 76, hoist.lacks(way)
        for n, line in enumerate(textwrap.wrap(tr("way_" + way + "_help"), 54)):
            self.text(line, x - 8, y + 8 + 17 * n, PALE, .74)
        low = y + 62
        if way == "weight":
            self.setting(tr("tub_weighs", hoist.counterweight), x, low, lambda by: setattr(hoist, "heaps", min(MOST, max(0, hoist.heaps + by))), tr("heap_more", HEAP), tr("heap_less", HEAP))
        elif way == "arms":
            def turn(by):
                hoist.ratio = RATIOS[min(len(RATIOS) - 1, max(0, RATIOS.index(hoist.ratio) + by))]
            self.setting(tr("tackle_pulls", hoist.ratio, hoist.force / 9.81), x, low, turn, tr("strand_more"), tr("strand_less"))
        else:
            self.text(tr("winch_there" if hoist.winch else "needs_winch"), x - 8, low + 14, GOOD if hoist.winch else SHORT, .8)
        if lacking:
            self.text(tr(lacking), MARGIN - 8, low + 44, SHORT, .78)
        elif self.words(tr("try_it"), MARGIN, low + 32):
            self.wanted = way
            game.stand(*VIEW)
        return low + 62

    def setting(self, text, x, y, change, more, less):
        self.text(text, x - 8, y + 14, TEXT, .82)
        for icon, by, label, at in (("down", -1, less, WIDE - 92), ("up", 1, more, WIDE - 56)):
            if self.button(icon, label, at, y, 30):
                change(by)

    def controls(self, tr, hoist, view, y):
        """While the tank hangs: its height, what the cable suffers, and the buttons which are held."""
        y = self.heading(tr("way_" + view.way), y)
        for name, part, color in (("raised_so_far", view.raised, GOOD), ("cable_strain", min(1., view.strain), "#D0563C" if view.strain > .6 else SHORT)):
            self.text(tr(name, 100 * part), MARGIN - 8, y + 10, TEXT, .85)
            self.box(MARGIN, y + 22, WIDE - 2 * MARGIN, 12, "#11171A")
            if part > .005:
                self.box(MARGIN, y + 22, (WIDE - 2 * MARGIN) * part, 12, color)
            y += 48
        self.pull = view.way != "weight" and self.held(tr("reel_in"), MARGIN, y + 8, "#5E4A26")
        self.brake = view.way == "weight" and self.held(tr("hold_back"), MARGIN, y + 8, "#5E4A26")
        y = self.told(tr("hoist_tip_" + view.way), y + 84, PALE)
        if self.words(tr("let_down"), MARGIN, y + 10):
            self.wanted = "stop"

    def held(self, text, x, y, color):
        """A large button. True as long as it is held."""
        wide, high = WIDE - 2 * MARGIN, 58
        over = self.over(x, y, wide, high)
        self.box(x, y, wide, high, color if over else "#2C363C", EDGE)
        self.text(text, WIDE / 2, y + high / 2, TEXT, 1.15, "center")
        return over and self.down
