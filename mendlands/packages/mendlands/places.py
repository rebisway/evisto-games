"""What the player has built: what it costs, where one stands to use it, what it holds."""
from dataclasses import dataclass
import math

from .land import here
from .stock import Stock

# kg of each kind in 20 kg of mixed waste
SORTED = {"scrap_metal": 5, "scrap_wood": 4, "organic_waste": 3, "scrap_glass": 2, "scrap_plastic": 2, "gravel": 2, "scrap_rubber": 1, "inert_residue": 1}
LOT = sum(SORTED.values())
UNSORTED = {"sorting": 250, "recycler": 800}        # kg of mixed waste which these take in advance


@dataclass(frozen=True)
class Plan:
    cost: dict          # kg of each kind
    effort: int         # against the speed of the tools, see agents.TOOLS
    capacity: int       # kg
    solid: tuple        # circles nobody walks through: x, z, radius
    front: float        # metres from the middle to where one stands, towards +z
    half: tuple         # half sizes of the ground it covers


PLANS = {"depot": Plan({}, 0, 250, (), 0, (3.2, 1.7)),
         "storage": Plan({"scrap_wood": 15, "gravel": 12}, 50, 2000, tuple((x, z, 1.3) for x in (-1, 1) for z in (-1, 1)), 3.6, (2.1, 2.1)),
         "sorting": Plan({"scrap_wood": 40, "scrap_metal": 20}, 200, 500, ((-1.6, -.5, 1.9), (1.6, -.5, 1.9)), 2.6, (3., 2.)),
         "craft_shop": Plan({"scrap_wood": 60, "scrap_metal": 20}, 300, 500, ((-1.6, -.5, 1.9), (1.6, -.5, 1.9)), 2.6, (3., 2.)),
         "shelter": Plan({"scrap_wood": 40, "scrap_metal": 10}, 180, 0, tuple((x, z, 1.2) for x in (-.9, .9) for z in (-.9, .9)), 3., (2.1, 2.1)),
         "garden": Plan({"scrap_wood": 8, "organic_waste": 6}, 100, 40, tuple((x, 0, 2.3) for x in (-3.4, -1.2, 1.2, 3.4)), 3.6, (5., 2.5)),
         "nursery": Plan({"scrap_wood": 35, "organic_waste": 10, "gravel": 8}, 180, 0, tuple((x, -.4, 1.5) for x in (-1.5, 0, 1.5)), 2.7, (2.9, 1.9)),
         "pen": Plan({"scrap_wood": 35, "scrap_metal": 6}, 180, 40, tuple((x, 0, 2.6) for x in (-2.2, 0, 2.2)), 4., (4.2, 3.2)),
         "solar": Plan({"scrap_glass": 30, "scrap_metal": 40}, 200, 0, ((-1.3, 0, 1.4), (1.3, 0, 1.4)), 2.7, (2.7, 1.6)),
         "market": Plan({"scrap_wood": 60, "gravel": 40, "scrap_metal": 20}, 300, 600, ((-1.9, -.7, 1.8), (0, -.7, 1.8), (1.9, -.7, 1.8)), 3., (3.3, 2.6)),
         "rain_sheet": Plan({"scrap_metal": 12, "scrap_wood": 8}, 50, 0, ((-.6, 0, 1.2), (.6, 0, 1.2)), 2.1, (1.4, 1.1)),
         "filter_bed": Plan({"gravel": 30, "scrap_wood": 12, "organic_waste": 6}, 140, 0, ((-1.2, 0, 1.5), (1.2, 0, 1.5)), 2.6, (2.6, 1.6)),
         "composter": Plan({"scrap_wood": 30, "scrap_metal": 8}, 140, 400, tuple((x, -.2, 1.1) for x in (-1.3, 0, 1.3)), 2.3, (2.3, 1.4)),
         "vault": Plan({"scrap_metal": 50, "gravel": 60}, 260, 2000, tuple((x, -.2, 1.7) for x in (-1.6, 0, 1.6)), 3., (3., 2.)),
         "lookout": Plan({"scrap_wood": 40, "scrap_glass": 10}, 180, 0, ((0, 0, 1.7),), 2.9, (1.7, 1.7)),
         "field": Plan({"scrap_wood": 6, "organic_waste": 8}, 110, 260, tuple((x, z, 2.5) for x in (-2.5, 2.5) for z in (-2.5, 2.5)), 5.9, (5., 5.)),
         "seed_bank": Plan({"scrap_wood": 30, "scrap_glass": 10, "gravel": 10}, 160, 0, tuple((x, 0, 1.5) for x in (-1., 1.)), 2.6, (2.1, 1.7)),
         "mill": Plan({"board": 48, "scrap_metal": 26, "gravel": 40}, 340, 500, tuple((x, z, 1.5) for x in (-1.2, 1.2) for z in (-1.3, 1.3)), 3.5, (2.4, 2.5)),
         "bakery": Plan({"gravel": 60, "scrap_wood": 20, "scrap_metal": 8}, 220, 300, ((-1.1, -.3, 1.6), (1.1, -.3, 1.6)), 2.7, (2.5, 1.9)),
         "washer": Plan({"scrap_metal": 50, "gravel": 30, "scrap_plastic": 6}, 240, 900, tuple((x, -.3, 1.5) for x in (-1.6, 0, 1.6)), 2.9, (3., 1.9)),
         "battery": Plan({"scrap_metal": 45, "scrap_plastic": 10}, 160, 0, ((-.7, 0, 1.1), (.7, 0, 1.1)), 2.4, (1.7, 1.2)),
         "wheel": Plan({"board": 32, "scrap_metal": 24}, 240, 0, ((-.9, -.4, 1.1), (.9, -.4, 1.1)), 2.6, (1.9, 1.5)),
         "recycler": Plan({}, 0, 1500, tuple((x, -.5, 1.9) for x in (-3.4, -1.2, 1.2, 3.4)), 3.2, (5., 2.)),
         "mechanic": Plan({}, 0, 900, tuple((x, -.5, 1.9) for x in (-3.4, -1.2, 1.2, 3.4)), 3.2, (5., 2.)),
         "quarters": Plan({}, 0, 0, tuple((x, -.6, 1.7) for x in (-3.4, -1.2, 1.2, 3.4)), 3.2, (5., 2.)),
         "gantry": Plan({"board": 24, "scrap_metal": 24}, 240, 0, ((-1.4, 0, .6), (1.4, 0, .6), (0, 0, .8)), 3.6, (2.2, 2.)),
         "big_tank": Plan({}, 0, 0, ((-.8, 0, 1.2), (.8, 0, 1.2)), 2.2, (1.6, 1.2)),
         "garage": Plan({"scrap_wood": 70, "scrap_metal": 40, "gravel": 20}, 320, 0, (*((side * 2.5, z, .5) for side in (-1, 1) for z in (-2.2, 0, 2.2)), *((x, -2.4, .7) for x in (-1.5, 0, 1.5))), 4.2, (2.9, 2.9)),
         "water_tower": Plan({"scrap_wood": 50, "scrap_metal": 30}, 260, 0, ((0, 0, 1.4),), 2.6, (1.1, 1.1))}
SLEEPERS = 3            # beds of a shelter, twice as many once it is improved
ALONE = "gantry",        # built at the only place where it is of use, see hoist.py
TO_BUILD = tuple(kind for kind, plan in PLANS.items() if plan.cost and kind not in ALONE)


class Place(Stock):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, plan=None):
        self.kind, self.x, self.z, self.turn, self.done = kind, x, z, turn, done
        self.plan = plan or PLANS[kind]
        super().__init__(self.plan.capacity, held)
        self.under_way = 0      # effort of those who are building it
        self.improved = False   # see improvements.py
        self.belted = False     # a conveyor takes what it gives, see belts.py
        self.busy = False       # somebody is sorting or making something here

    def at(self, x, z):
        """Point of the map for a point given from the middle."""
        s, c = math.sin(self.turn), math.cos(self.turn)
        return self.x + x * c + z * s, self.z + z * c - x * s

    @property
    def front(self):
        return here.HOME if self.kind == "depot" else self.at(0, self.plan.front)

    @property
    def solid(self):
        return tuple((*self.at(x, z), radius) for x, z, radius in self.plan.solid)

    @property
    def corners(self):
        wide, deep = self.plan.half
        return tuple(self.at(x * wide, z * deep) for x in (-1, 0, 1) for z in (-1, 0, 1))

    def floor(self, terrain):
        """Altitude of the floor: that of the highest corner, so that no ground comes through."""
        return max(terrain.height(*point) for point in self.corners) - .04

    @property
    def built(self):
        return self.done >= self.plan.effort

    @property
    def missing(self):
        """kg of each kind the site has not received yet."""
        return {} if self.built else {kind: kg - self.held.get(kind, 0) for kind, kg in self.plan.cost.items() if kg > self.held.get(kind, 0)}

    def available(self, kind):
        """kg which can be taken to another place."""
        return self.free(kind) if self.built else 0

    def room_for(self, kind):
        if not self.built:
            return self.missing.get(kind, 0) - self.awaited.get(kind, 0)
        if self.kind in UNSORTED:
            return min(self.room, UNSORTED[self.kind] - self.held.get(kind, 0) - self.awaited.get(kind, 0)) if kind == "mixed_waste" else 0
        return self.room

    def build(self, effort):
        """Some work is done. The materials become the building at the end."""
        self.done = min(self.plan.effort, self.done + effort)
        if self.built:
            self.held.clear()

    def sort(self, kg):
        """Mixed waste which was promised becomes its parts, in whole kilograms as close as can be to their shares."""
        self.take("mixed_waste", kg)
        parts = {kind: part * kg // LOT for kind, part in SORTED.items()}
        nearest = sorted(SORTED, key=lambda kind: -(SORTED[kind] * kg % LOT))
        for kind in nearest[:kg - sum(parts.values())]:
            parts[kind] += 1
        for kind, part in parts.items():
            if part:
                self.held[kind] = self.held.get(kind, 0) + part


def first_depot(held):
    return Place("depot", *here.DEPOT, held=held)
