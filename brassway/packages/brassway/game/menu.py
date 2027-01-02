"""The title screen, the pause menu, the settings and the list of controls. Says what was chosen; the game does it."""
from .panel import BRASS, DIM, Panel, WIDE
from .settings import CHOICES, Settings

BUTTON, TALL, STEP = 300., 36., 43.
SUBSCREENS = "help", "settings"        # reached from the title or the pause, and left back to it
HELP = ("help_walk", "help_run", "help_look", "help_act", "help_lift", "help_build", "help_book", "help_pause", "help_save")


class Menu:
    def __init__(self):
        self.panel = Panel()
        self.settings = Settings()
        self.saved = False          # a game can be resumed
        self.open("title")

    def open(self, screen):
        """`screen`: "title", "pause", "help", "settings" or "" to play."""
        self.screen, self.choice, self.note = screen, 0, ""
        self.back = "title"         # screen left for the list of controls
        self.fresh = True           # the key that opened the menu does not act in it

    def sub(self, screen):
        """Opens one of the screens which lead back where they were called from."""
        back = self.screen
        self.open(screen)
        self.back = back

    def names(self):
        if self.screen == "title":
            return [*(["continue"] if self.saved else []), "new", "settings", "help", "quit"]
        if self.screen == "pause":
            return ["resume", "save", "load", "settings", "help", "title", "quit"]
        return [*CHOICES, "back"] if self.screen == "settings" else ["back"]

    def keys(self):
        """Keys to keep while the menu is open; Escape stays free on the title to leave the talk."""
        return ["up", "down", "enter", *(["escape"] if self.screen != "title" else [])]

    def draw(self, ui, tr, shape):
        """Returns the name of the button chosen, or ""."""
        names, chosen = self.names(), ""
        self.choice = (self.choice + ui.key("down") - ui.key("up")) % len(names)
        if ui.key("enter"):
            chosen = names[self.choice]
        elif ui.key("escape") and not self.fresh and self.screen != "title":
            chosen = "back" if self.screen in SUBSCREENS else "resume"
        self.fresh = False
        panel = self.panel
        panel.begin(ui, shape)
        chosen = self.controls(tr, names, chosen) if self.screen == "help" else self.buttons(tr, names, chosen)
        panel.end()
        return chosen

    def heading(self, tr, top):
        panel = self.panel
        panel.text("BRASSWAY" if self.screen == "title" else tr("menu_" + self.screen), WIDE / 2, top + 42, BRASS,
                   3.2 if self.screen == "title" else 2.)
        if self.screen == "title":
            panel.text(tr("subtitle"), WIDE / 2, top + 80, DIM, 1.1)

    def buttons(self, tr, names, chosen):
        panel = self.panel
        head = 100. if self.screen == "title" else 72.
        high = head + STEP * len(names) + 34
        x, top = (WIDE - BUTTON) / 2, (panel.high - high) / 2
        panel.plate(x - 40, top, BUTTON + 80, high)
        self.heading(tr, top)
        for i, name in enumerate(names):
            label = self.settings.label(tr, name) if name in CHOICES else tr("menu_" + name)
            if panel.button(label, x, top + head + STEP * i, BUTTON, TALL, i == self.choice, name):
                chosen = name
        if self.note:
            panel.text(self.note, WIDE / 2, top + high - 20, BRASS, .95)
        return chosen

    def controls(self, tr, names, chosen):
        panel = self.panel
        high = 72 + 30 * len(HELP) + 86
        top = (panel.high - high) / 2
        panel.plate(230, top, WIDE - 460, high)
        self.heading(tr, top)
        for i, key in enumerate(HELP):
            panel.text(tr(key), WIDE / 2, top + 88 + 30 * i)
        if panel.button(tr("menu_back"), (WIDE - BUTTON) / 2, top + high - 58, BUTTON, TALL, True, "back"):
            chosen = names[0]
        return chosen
