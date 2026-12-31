"""The window of the order of work: five families, the first at the top, which two arrows move."""
import textwrap

from .chores import Boil, Build, Cook, Craft, Dig, Drink, Harvest, Haul, Lay, Pump, Sort, Sow, Water
from .garden import Garden
from .herds import Collect, Fill, Mow
from .groundwork import Spread, Work
from .toolbar import EDGE, PALE, SHORT, TEXT
from .window import MARGIN, WIDE, Window

ROW, PICTURE, ARROW = 84., 64., 34.      # units
LINE = 72                   # letters in a line
PICTURES = {"water": "bucket", "food": "vegetables", "sites": "build", "road": "road", "waste": "collect"}


def family(agent):
    """The family of what somebody does, or None."""
    chore = agent.item
    if chore is None:
        return "waste" if agent.load else None
    if isinstance(chore, Drink):
        return None
    if isinstance(chore, (Work, Spread)):
        return "road"
    if isinstance(chore, (Cook, Sow, Harvest, Mow, Fill, Collect)) or isinstance(getattr(chore, "site", getattr(chore, "target", None)), Garden):
        return "food"
    if isinstance(chore, (Dig, Water, Boil, Lay, Pump)) or isinstance(chore, Craft) and chore.name == "filter":
        return "water"
    return "sites" if isinstance(chore, (Haul, Build, Sort, Craft)) else "waste"


class PrioritiesWindow(Window):
    title, key = "priorities", "L"

    def fill(self, tr, game, priorities):
        town = game.world.settlement
        y = self.heading(tr("priorities_help"), 58)
        for n, name in enumerate(tuple(priorities.order)):
            self.picture(PICTURES[name], MARGIN, y + 6, PICTURE)
            x = MARGIN + PICTURE + 14
            self.text(f"{n + 1}. {tr('work_' + name)}", x, y + 18, EDGE if n == 0 else TEXT, 1.)
            self.text(tr("work_" + name + "_help"), x, y + 40, PALE, .75)
            people = ", ".join(agent.name for agent in town.agents if family(agent) == name)
            self.text(tr("at_work", people) if people else tr("nobody_there"), x, y + 58, TEXT if people else PALE, .75)
            for k, (icon, by, last) in enumerate((("up", -1, 0), ("down", 1, len(priorities.order) - 1))):
                if self.button(icon, tr("do_sooner" if by < 0 else "do_later"), WIDE - MARGIN - (2 - k) * (ARROW + 6), y + 20, ARROW, dim=n == last):
                    priorities.move(name, by)
            y += ROW
        for n, line in enumerate(textwrap.wrap(tr("always_first"), LINE)):
            self.text(line, MARGIN - 8, y + 14 + 19 * n, SHORT, .78)
