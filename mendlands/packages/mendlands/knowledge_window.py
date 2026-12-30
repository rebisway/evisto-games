"""The window of the knowledge: what the camp has learned, what is left to do to learn more, and what it improves."""
from .improvements import IMPROVEMENTS
from .knowledge import KNOWLEDGE, LATER
from .missions_window import amount
from .toolbar import GOOD, PALE, SHORT, TEXT
from .town_panel import amounts
from .window import MARGIN, WIDE, Window

PICTURE = 60.


class KnowledgeWindow(Window):
    title, key = "knowledge", "K"

    def fill(self, tr, game, learned):
        town, y = game.world.settlement, 58
        for knowledge in KNOWLEDGE:
            known = knowledge.name in learned.known
            y = self.heading(tr("know_" + knowledge.name), y, tr("learned" if known else "to_learn"))
            for goal in knowledge.goals if not known else ():
                value = learned.progress(knowledge, goal)
                color = GOOD if value >= goal.target else TEXT
                self.text(tr("learn_" + goal.name), MARGIN, y + 10, color, .85)
                self.text(amount(tr, goal, value), WIDE - MARGIN, y + 10, color, .85, "left")
                y += 24
            for kind in knowledge.opens:
                self.improvement(tr, game, town, kind, known, y)
                y += PICTURE + 8
            y += 8
        self.text(tr("know_later", ", ".join(tr("know_" + name) for name in LATER)), MARGIN, y + 10, PALE, .8)

    def improvement(self, tr, game, town, kind, known, y):
        """A building with what its improvement brings. A click looks at the first one which has not got it."""
        places = [place for place in town.yard.places if place.kind == kind and place.built]
        old = [place for place in places if not place.improved]
        if self.button(kind, tr(kind), MARGIN, y, PICTURE, on=bool(known and old), dim=not known) and places:
            game.look_at((old or places)[0].x, (old or places)[0].z)
            game.clear()
            game.chosen = "place", town.yard.places.index((old or places)[0])
        x = MARGIN + PICTURE + 14
        self.text(tr("better_" + kind), x, y + 14, TEXT if known else PALE, .88)
        self.text(amounts(tr, IMPROVEMENTS[kind].cost), x, y + 35, PALE, .75)
        if places:
            self.text(tr("improved_count", len(places) - len(old), len(places)), x, y + 52, SHORT if known and old else PALE, .72)
