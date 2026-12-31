"""The window which sums up the commands: the mouse, the keys of the view, then those of the tools and of the windows."""
from .toolbar import EDGE, TEXT
from .window import MARGIN, WIDE, Window

# sections: name of their title in the texts, and how many lines "command_<section>_<number>" they have
SECTIONS = (("mouse", 6), ("view", 5), ("time", 4), ("tools", 7), ("windows", 6), ("walk", 6))
ROW, AFTER = 17.5, 2.       # units of a line, and after a section
ACTION = 208.               # where what a key does is written


class Commands:
    kind = "commands"           # name of their window, see Game.windows


class CommandsWindow(Window):
    title, key = "commands", "F1"

    def fill(self, tr, game, _):
        y = 52
        for section, count in SECTIONS:
            self.text(tr("commands_" + section), 10, y + 10, EDGE, .92)
            self.box(MARGIN, y + 20, WIDE - 2 * MARGIN, 1, "#46545B")
            y += 23
            for n in range(1, count + 1):
                key, action = tr(f"command_{section}_{n}").split("|")
                self.text(key, MARGIN - 8, y + ROW / 2, TEXT, .78)
                self.text(action, ACTION, y + ROW / 2, "#C3CDCF", .78)
                y += ROW
            y += AFTER
