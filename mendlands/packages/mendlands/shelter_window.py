"""The window of the inhabitants, opened from a shelter: who lives here, what newcomers wait for, when they come."""
from .arrivals import AHEAD
from .toolbar import GOOD, PALE, SHORT, TEXT
from .town_panel import doing
from .window import MARGIN, WIDE, Window

FACE = 56.              # units of a portrait
ROW = 3                 # portraits in a row


class ShelterWindow(Window):
    title, key = "inhabitants", "J"

    def fill(self, tr, game, shelter):
        town = game.world.settlement
        arrivals = town.arrivals
        y = self.heading(tr("inhabitants"), 58, tr("beds_taken", len(town.agents), arrivals.beds))
        for n, agent in enumerate(town.agents):
            x, top = MARGIN + n % ROW * 190, y + n // ROW * (FACE + 10)
            if self.button(f"person{agent.id}", agent.name, x, top, FACE):
                game.follow(agent)
            self.text(agent.name, x + FACE + 2, top + 18, TEXT, .85)
            self.text(doing(tr, town, agent), x + FACE + 2, top + 38, PALE, .70)
        y += -(-len(town.agents) // ROW) * (FACE + 10) + 6
        days, minutes = divmod(arrivals.wait, 1440)
        y = self.heading(tr("newcomers"), y, "" if arrivals.full or not arrivals.welcome else tr("next_arrival", days, minutes // 60))
        if arrivals.full:
            self.text(tr("camp_full"), MARGIN, y + 10, GOOD, .85)
            return
        values = {"free_bed": (max(0, arrivals.beds - len(town.agents)),), "enough_water": (AHEAD, 1000 * arrivals.water, 1000 * arrivals.needed), "enough_food": (AHEAD, arrivals.town.meals.food, arrivals.rations), "enough_work": ()}
        for name, met in arrivals.conditions.items():
            self.text(tr(name, *values[name]), MARGIN, y + 10, GOOD if met else SHORT, .85)
            self.text(tr("met" if met else "missing"), WIDE - MARGIN, y + 10, GOOD if met else SHORT, .8, "left")
            if not met:
                self.text(tr("get_" + name), MARGIN, y + 29, PALE, .75)
                y += 18
            y += 26
        if self.words(tr("close_camp" if arrivals.welcome else "open_camp"), MARGIN, y + 6):
            arrivals.welcome = not arrivals.welcome
