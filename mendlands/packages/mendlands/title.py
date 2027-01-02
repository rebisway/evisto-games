"""The title and its menu: go on, begin again, choose a land, load a saved game or quit. The game waits under it. Its picture comes from tools/make_title.py."""
import time

from .land import LANDS
from .saving import KEPT
from .texts import translator
from .toolbar import EDGE, PALE, SHORT, TEXT, Panel

PICTURE = "assets/title.jpg"
WIDE, HIGH = 1680., 924.            # units of the picture
BUTTON, TALL, STEP = 400., 56., 68.     # of the menu
LOWEST = 890.                       # under its last button
LIST, ROW = 700., 44.               # of the saved games


class Title(Panel):
    def __init__(self):
        super().__init__()
        self.shown = True
        self.versions = None        # saved games, the newest first; asked once each time the menu opens
        self.listed = False         # they are shown
        self.choosing = False       # the lands are shown
        self.land = LANDS[0]        # the one whose games are shown
        self.unread = False         # the last one chosen could not be read

    def draw(self, ui, game):
        """Whether the title is there, in place of the game."""
        if game.menu:
            self.shown, self.versions, game.menu = True, None, False
        if not self.shown:
            return False
        ui.capture_keys(keys=["space", "enter", "escape"])
        if self.versions is None:
            self.versions, self.listed, self.choosing, self.unread = game.saving.versions(ui) or [], False, False, False
            self.land = self.versions[0]["land"] if self.versions else LANDS[0]
        tr = translator(ui.lang)
        self.begin(ui, WIDE, HIGH)
        ui.sprite(PICTURE, (WIDE / 2, HIGH / 2), width=WIDE, height=HIGH)
        (self.saves if self.listed else self.lands if self.choosing else self.menu)(ui, tr, game)
        self.end()
        before = game.world
        game.ask(ui, tr)
        if game.world is not before:
            self.shown = False
        return True

    def choice(self, text, y, first=False):
        """A button of the menu. True when it is clicked."""
        x = (WIDE - BUTTON) / 2
        over = self.over(x, y, BUTTON, TALL)
        self.box(x, y, BUTTON, TALL, "#5E4A26F0" if over else "#1B2A33E0", EDGE if over or first else "#5F7680")
        self.text(text, WIDE / 2, y + TALL / 2, TEXT, 1.35, "center")
        return over and self.clicked

    def menu(self, ui, tr, game):
        goes_on = game.begun or bool(self.versions)
        names = ["menu_go_on", "new_game", *(["menu_load"] if self.versions else []), "menu_quit"] if goes_on else ["begin", "menu_lands", "menu_quit"]
        chosen = None
        for n, name in enumerate(names):
            if self.choice(tr(name), LOWEST - (len(names) - n) * STEP, not n):
                chosen = name
        if game.asking:             # the question takes the clicks and the keys
            return
        if ui.key("space") or ui.key("enter"):
            chosen = names[0]
        elif ui.key("escape") and game.begun:
            chosen = "menu_go_on"
        if chosen in ("begin", "menu_go_on"):
            self.shown = False
        elif chosen in ("new_game", "menu_lands"):
            self.choosing = True
        elif chosen == "menu_load":
            self.listed = True
        elif chosen == "menu_quit":
            ui.quit()

    def lands(self, ui, tr, game):
        """The lands, in the order of the campaign. A game which has begun is only left after a question."""
        high = 86 + STEP * len(LANDS) + TALL
        x, y = (WIDE - LIST) / 2, LOWEST - 12 - high
        self.box(x - 20, y, LIST + 40, high, "#11171AE8", "#5F7680")
        self.text(tr("menu_lands"), x - 8, y + 26, EDGE, 1.3)
        self.text(tr("menu_lands_help"), x - 8, y + 54, PALE, .85)
        y += 74
        for number, land in enumerate(LANDS, 1):
            over = self.over(x, y, LIST, TALL) and not game.asking
            self.box(x, y, LIST, TALL, "#5E4A26" if over else "#24333B", EDGE if over else None)
            self.text(tr("menu_land", number, tr("land_" + land)), x + 14, y + TALL / 2, TEXT, 1.25)
            if over and self.clicked:
                game.wanted = land
                if game.begun or self.versions:
                    game.asking = True
                else:
                    game.restart(land)
                    self.shown = False
            y += STEP
        if not game.asking and (self.choice(tr("menu_back"), LOWEST - 24 - TALL) or ui.key("escape")):
            self.choosing = False

    def saves(self, ui, tr, game):
        """The saved games of a land, one on each line; the names of the lands above them when there are several."""
        kept = [saved for saved in self.versions if saved["land"] == self.land]
        lands = [land for land in LANDS if any(saved["land"] == land for saved in self.versions)]
        high = 128 + ROW * (len(kept) + (len(lands) > 1)) + TALL
        x, y = (WIDE - LIST) / 2, LOWEST - 12 - high
        self.box(x - 20, y, LIST + 40, high, "#11171AE8", "#5F7680")
        self.text(tr("menu_load"), x - 8, y + 26, EDGE, 1.3)
        self.text(tr("menu_unread") if self.unread else tr("menu_kept", KEPT), x - 8, y + 54, SHORT if self.unread else PALE, .85)
        y += 74
        if len(lands) > 1:
            wide = LIST / len(lands)
            for n, land in enumerate(lands):
                over = self.over(x + n * wide, y, wide - 6, ROW - 6)
                self.box(x + n * wide, y, wide - 6, ROW - 6, "#5E4A26" if over or land == self.land else "#1B2A33", EDGE if land == self.land else None)
                self.text(tr("land_" + land), x + (n + .5) * wide, y + ROW / 2 - 3, TEXT, 1., "center")
                if over and self.clicked:
                    self.land = land
            y += ROW
        for n, saved in enumerate(kept):
            over = self.over(x, y, LIST, ROW - 6)
            self.box(x, y, LIST, ROW - 6, "#5E4A26" if over else "#24333B", EDGE if over else None)
            self.text(saved["label"], x + 6, y + ROW / 2 - 3, TEXT, 1.05)
            self.text(time.strftime("%d/%m/%Y  %H:%M", time.localtime(saved["time"])), x + LIST - 14, y + ROW / 2 - 3, PALE, .95, "left")
            if over and self.clicked:
                self.unread = not game.load(ui, saved["version"], not n, saved["land"])
                self.shown = self.unread
            y += ROW
        if self.choice(tr("menu_back"), LOWEST - 24 - TALL) or ui.key("escape"):
            self.listed = False
