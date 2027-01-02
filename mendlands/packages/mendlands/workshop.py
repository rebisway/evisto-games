"""The workshop: what the player has made there, from what the camp has sorted."""
from collections import Counter
from dataclasses import dataclass

from .garden import Garden
from .market import Market
from .places import Place
from .rainwater import BigTank, RainSheet, Tower

LONGEST = 8             # orders waiting in a workshop


@dataclass(frozen=True)
class Recipe:
    inputs: dict        # kg of each kind
    outputs: dict       # the same; a tool is not stored, it is ready to be used
    effort: int         # kg of what hands sort in the same time, see agents.HANDS
    burnt: int = 0      # kg which go up in smoke
    oven: bool = False  # baked in the bakery, never made in a workshop

    @property
    def by_fire(self):
        """Whether it is made on the fire of the camp."""
        return self.burnt > 0 and not self.oven

    @property
    def tool(self):
        return not self.outputs


RECIPES = {"board": Recipe({"scrap_wood": 20}, {"board": 16, "organic_waste": 4}, 60),
           "wheelbarrow": Recipe({"board": 12, "scrap_metal": 8, "scrap_rubber": 2}, {}, 120),
           "pickaxe": Recipe({"scrap_metal": 8, "scrap_wood": 4}, {}, 80),
           "bucket": Recipe({"scrap_metal": 3}, {}, 40),
           "pipe": Recipe({"scrap_plastic": 4, "scrap_metal": 1}, {}, 30),
           "pump": Recipe({"scrap_metal": 16, "scrap_rubber": 2}, {}, 200),
           "sand": Recipe({"gravel": 12}, {"sand": 10, "inert_residue": 2}, 40),
           "charcoal": Recipe({"scrap_wood": 15}, {"charcoal": 5}, 80, 10),
           "kit": Recipe({"scrap_metal": 12, "scrap_rubber": 3}, {}, 160),
           "filter": Recipe({"scrap_metal": 6, "sand": 10, "charcoal": 5}, {}, 100),
           "bread": Recipe({"flour": 5, "scrap_wood": 3}, {"bread": 7}, 40, 1, True)}
MADE_HERE = tuple(name for name, recipe in RECIPES.items() if not recipe.oven)        # in a workshop


class Workshop(Place):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, orders=(), made=()):
        super().__init__(kind, x, z, turn, held, done)
        self.orders = list(orders)      # names of recipes, the first to be made first
        self.making = None              # the one somebody works on, still among the orders
        self.made = Counter(dict(made))     # tools made here

    def needed(self, kind):
        """kg the orders ask for, without the one which is being made."""
        return (sum(RECIPES[name].inputs.get(kind, 0) for name in self.orders)
                - (RECIPES[self.making].inputs.get(kind, 0) if self.making else 0))

    def available(self, kind):
        return max(0, self.free(kind) - self.needed(kind)) if self.built else 0

    def lacking(self, kind):
        """kg still to be brought for the orders."""
        return max(0, self.needed(kind) - self.free(kind) - self.awaited.get(kind, 0))

    def room_for(self, kind):
        return min(self.room, self.lacking(kind)) if self.built else super().room_for(kind)

    @property
    def wanted(self):
        """The kinds the orders still lack, without those which are being made here."""
        coming = {kind for name in self.orders for kind in RECIPES[name].outputs}
        kinds = dict.fromkeys(kind for name in self.orders for kind in RECIPES[name].inputs) if self.built else ()
        return [kind for kind in kinds if kind not in coming and self.lacking(kind)]

    @property
    def ready(self):
        """The first order which can be made at once, or None."""
        if self.busy:
            return None
        return next((name for name in self.orders if all(self.free(kind) >= kg for kind, kg in RECIPES[name].inputs.items())), None)

    def order(self, name):
        """Ask for something. Whether there is room for one more order."""
        if len(self.orders) >= LONGEST:
            return False
        self.orders.append(name)
        return True

    def hurry(self, names):
        """Make these orders before the others."""
        self.orders.sort(key=lambda name: name not in names)

    def cancel(self, name):
        """Take back the last order of this kind, unless it is being made."""
        if self.orders.count(name) > (self.making == name):
            self.orders.reverse()
            self.orders.remove(name)
            self.orders.reverse()

    def make(self, name):
        """The work on an order is done: what was promised becomes something else."""
        recipe = RECIPES[name]
        for kind, kg in recipe.inputs.items():
            self.take(kind, kg)
        for kind, kg in recipe.outputs.items():
            self.held[kind] = self.held.get(kind, 0) + kg
        if recipe.tool:
            self.made[name] += 1
        self.orders.remove(name)


def new_place(kind, *values):
    """A place of this kind, with the same values as those of its class."""
    from .cereals import Field
    from .herds import Pen
    from .mill import Bakery, Mill
    from .nursery import Nursery
    from .washer import Washer
    from .waste_places import Composter, Vault
    return {"craft_shop": Workshop, "mechanic": Workshop, "water_tower": Tower, "big_tank": BigTank, "rain_sheet": RainSheet, "garden": Garden, "pen": Pen, "nursery": Nursery, "composter": Composter, "vault": Vault, "field": Field, "mill": Mill, "bakery": Bakery, "washer": Washer, "market": Market}.get(kind, Place)(kind, *values)
