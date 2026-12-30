"""The window of the store: what the whole camp has, wherever it is kept. A tool shows who uses it, a seed is taken to be planted."""
from .place_view import PILES
from .window import MARGIN, WIDE, Window

ROW = 5                     # pictures in a row of materials
STOCK, TOOL, SEED = 100., 72., 84.


class StoreWindow(Window):
    title, key = "store", "I"

    def fill(self, tr, game, place):
        town = game.world.settlement
        y = self.stocks(tr, town.yard, self.heading(tr("materials"), 58, tr("filled", town.yard.total, town.yard.capacity)))
        y = self.tools(tr, game, town, self.heading(tr("tools"), y + 2, tr("tools_help")))
        y = self.seeds(tr, game, town.nature.seeds, self.heading(tr("seeds"), y + 28, tr("seeds_help")))
        self.text(tr("barrels", 1000 * town.watering.barrels.volume), 10, y + 40)

    def stocks(self, tr, yard, y):
        for n, kind in enumerate(PILES):
            where = {}
            for place in yard.places:
                if kg := place.held.get(kind, 0):
                    name = tr("first_depot" if place.kind == "depot" else place.kind)
                    where[name] = where.get(name, 0) + kg
            total = sum(where.values())
            places = " · ".join(tr("amount", name, kg) for name, kg in where.items())
            self.button(kind, f"{tr(kind)} · {places}" if total else tr(kind), MARGIN + n % ROW * (WIDE - 2 * MARGIN - STOCK) / (ROW - 1), y + n // ROW * 108, STOCK,
                        badge=tr("weight", total), dim=not total)
        return y + 108 * -(-len(PILES) // ROW)

    def tools(self, tr, game, town, y):
        """One of each from the founders, then those of the workshop. A click looks at who has it."""
        x = MARGIN
        for name, owner in town.tools.items():
            agent = None if owner is None else town.agents[owner]
            label = tr("tool_used", tr(name), agent.name) if agent else tr("tool_free", tr(name))
            if self.button(name, label, x, y, TOOL, on=bool(agent), badge=agent.name if agent else "") and agent:
                game.follow(agent)
            x += TOOL + 10
        x, y = MARGIN, y + TOOL + 8
        for name, free in (("wheelbarrow", town.barrows_left), ("bucket", town.yard.count("bucket") - len(town.watering.targets)),
                           ("pipe", town.pipes.free), ("pump", town.pipes.free_pumps)):
            made = town.yard.count(name)
            self.button(name, tr("tools_left", tr(name), free, made), x, y, TOOL, badge=str(made), dim=not made)
            x += TOOL + 10
        return y + TOOL

    def seeds(self, tr, game, seeds, y):
        for n, (kind, count) in enumerate(seeds.items()):
            if self.button(kind, tr(kind), MARGIN + n * (SEED + 14), y, SEED, badge=str(count), dim=not count) and count:
                game.clear()
                game.planting = kind
        return y + SEED
