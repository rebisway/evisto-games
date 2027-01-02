"""Drawing of what lies on the mountain of waste, of its flags, and of the black water with its ditches."""
from array import array
import math
from random import Random

from . import models_landfill, models_market, models_waste
from .ground_view import Skin
from .land import PIECE, here
from .shadows import lean
from .shapes import THING
from .turns import product, yaw

STREWN = 620            # things on the mountain when it is whole
THICK = .35             # metres of waste under which nothing sticks out
LOOKS = (models_landfill.junk, models_landfill.litter, models_landfill.litter, models_waste.sack, models_waste.cartons, models_landfill.junk, models_waste.sheets, models_landfill.litter)
POOL = 7.               # metres of the pool around a source which runs


class MountainView:
    def __init__(self):
        self.shown, self.kept = None, []
        self.places, self.of = [], None         # of the things strewn on it, and the mountain they are on
        self.mesh = None

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)]"""
        mountain, ditches, terrain = town.mountain, town.ditches, town.terrain
        if not here.MOUNTAIN:
            return []
        state = mountain, mountain.changes, ditches.changes, mountain.ordered, ditches.ordered, terrain.version, town.nature.version // 8
        if self.shown != state:
            self.shown, self.kept = state, []
            groups = {}

            def put(make, x, z, turn, scale=1., sink=0.):
                groups.setdefault(make, array("f")).extend((x, terrain.height(x, z) - sink, z, scale, *product(lean(terrain, x, z), yaw(turn))))
            self.strew(mountain)
            for n, (x, z, turn, size) in enumerate(self.places):
                if mountain.over(x, z) > THICK:
                    put(LOOKS[n % len(LOOKS)], x, z, turn, size, .05)
            for number in mountain.known:
                put(models_market.flag_bad if mountain.left else models_market.flag_good, *mountain.spot(number), .6 + number, 2.2)
            for number, ((x, z, heading), _) in enumerate(ditches.spots):
                if number not in ditches.dug and ditches.ordered:
                    put(models_market.marker, x, z, heading)
            self.kept = [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None) for make, places in groups.items()]
            vertices = self.water(terrain, mountain, ditches)
            if vertices:
                if self.mesh is None:
                    self.mesh = ui.mesh_upload(vertices)
                else:
                    ui.mesh_update(self.mesh, vertices)
                self.kept.append(({"mesh": self.mesh, "color": THING, "params": (1, -1, 0, 0), "blend": True, "pick": False, "shadow": False}, None))
        return self.kept

    def strew(self, mountain):
        """Where things lie, chosen once."""
        if self.of is mountain:
            return
        rng, self.of, self.places = Random(77), mountain, []
        x, z, radius, _ = here.MOUNTAIN
        while len(self.places) < STREWN:
            away, turn = 1.2 * radius * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            self.places.append((x + away * math.sin(turn), z + away * math.cos(turn), rng.uniform(0, math.tau), rng.uniform(.9, 1.7)))

    @staticmethod
    def water(terrain, mountain, ditches):
        """The pools around the sources as long as they are not led away, then the ditches: bare earth, gravel, and a thin black thread."""
        skin = Skin(terrain)
        strength = ditches.strength
        for way, points in enumerate(here.DITCHES):
            x, z = points[0]
            held = ditches.holds(way)
            if strength > .02 and not held:
                count = int(2 * POOL)
                skin.grid(count, count, lambda i, j, x=x, z=z: (x + i - POOL, z + j - POOL),
                          lambda a, b, i, j, x=x, z=z: 1.15 - math.hypot(a - x + 1.2 * math.sin(.7 * b), b - z + math.sin(.9 * a)) / (POOL * (.35 + .5 * strength)), "oil")
        for number, ((x, z, heading), way) in enumerate(ditches.spots):
            if number not in ditches.dug:
                if strength > .02 and number % 20 < 5:          # it runs along the slope
                    skin.grid(6, 4, lambda i, j, x=x, z=z, heading=heading: place(x, z, heading, 2. * (2 * i / 6 - 1), PIECE * (j / 4 - .5)),
                              lambda a, b, i, j: .95 - 1.1 * abs(2 * i / 6 - 1) + .2 * math.sin(1.7 * a + b), "oil")
                continue
            firm = number in ditches.firm
            skin.grid(8, 4, lambda i, j, x=x, z=z, heading=heading: place(x, z, heading, 1.5 * (2 * i / 8 - 1), PIECE * (j / 4 - .5)),
                      lambda a, b, i, j: 1.05 - .8 * abs(2 * i / 8 - 1) ** 2, "gravel" if firm else "soil", float(firm))
            if firm and strength > .02:
                skin.lift = .10
                skin.grid(4, 4, lambda i, j, x=x, z=z, heading=heading: place(x, z, heading, .45 * (2 * i / 4 - 1), PIECE * (j / 4 - .5)), lambda a, b, i, j: 1. - .55 * abs(2 * i / 4 - 1), "oil")
                skin.lift = 0.
        return skin.vertices


def place(x, z, heading, aside, along):
    return x + aside * math.cos(heading) + along * math.sin(heading), z - aside * math.sin(heading) + along * math.cos(heading)
