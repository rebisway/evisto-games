"""Drawing of what the valley of seeds has besides the places: the wheels of the mills, which turn with the flow, and the cereals which grow wild."""
from array import array
import math
from random import Random

from . import models_vale
from .cereals import DAYS
from .land import here
from .mill import Mill
from .shapes import THING
from .turns import pitch, product, yaw

TURNS = .9              # radians a second with the usual flow
TUFTS = 110             # of a place where everything stands
WIDE = 9.               # metres around the middle of such a place
TUFT = .78              # metres between two tufts of a row
LOOKS = {"einkorn": models_vale.cereal_gold, "emmer": models_vale.cereal_gold, "lentils": models_vale.lentil}
SIZES = {"einkorn": .92, "emmer": 1.12, "lentils": 1.15}


def crops(field):
    """(model, x, height, z, turn, scale) of what grows in a field, row by row: green, then golden."""
    if field.stage < 0:
        return
    part, size = field.age / DAYS, SIZES[field.crop]
    step = field.stage / 8
    for row in range(models_vale.RIDGES):
        z = (row - (models_vale.RIDGES - 1) / 2) * models_vale.GAP
        for n in range(12):
            k = row * 31 + n * 17
            x = (n - 5.5) * TUFT + .12 * (k % 5 - 2)
            if field.crop == "lentils":
                make, high = models_vale.lentil, .35 + .75 * step
            elif part < .3:
                make, high = models_vale.cereal_young, .5 + 1.6 * step
            else:
                make, high = models_vale.cereal_gold if part > .72 + .012 * (k % 9) else models_vale.cereal_green, .55 + .5 * step
            yield make, x, models_vale.SOIL + .06, z + .05 * (k % 3 - 1), 2.4 * n + row, size * high * (.92 + .04 * (k % 5))


class ValeView:
    def __init__(self):
        self.angle = 0.
        self.shown, self.kept = None, []

    def forget(self):
        self.shown = None

    def draws(self, things, ui, town, dt):
        """[(element of scene3d, what its copies are)]"""
        found = self.wild(town, things.brush)
        mills = [(number, place) for number, place in enumerate(town.yard.places) if place.built and isinstance(place, Mill)]
        if not mills:
            return found
        share = town.river.share
        self.angle = (self.angle + TURNS * math.sqrt(share) * dt) % math.tau if share else self.angle
        places = array("f")
        x, y, z = models_vale.AXLE
        for _, place in mills:
            a, b = place.at(x, z)
            places.extend((a, place.floor(town.terrain) + y, b, 1., *product(yaw(place.turn), pitch(self.angle))))
        return found + [({"model": models_vale.mill_wheel, "transforms": places, "color": THING, "params": (1, 0, 0, 0)}, ("place", [number for number, _ in mills]))]

    def wild(self, town, brush):
        """The wild plants, as many as are left."""
        state = town.stands, [round(20 * part) for part in town.stands.share], town.terrain.version, brush
        if self.shown != state:
            self.shown, self.kept = state, []
            for number, crop in enumerate(here.WILD):
                rng, places = Random(number + 3), array("f")
                a, b = town.stands.spot(number)
                for n in range(TUFTS):
                    away, turn = WIDE * math.sqrt(rng.random()), rng.uniform(0, math.tau)
                    x, z, size = a + away * math.cos(turn), b + away * math.sin(turn), rng.uniform(.65, .95)
                    if n < TUFTS * town.stands.share[number]:
                        places.extend((x, town.terrain.height(x, z), z, size * SIZES[crop], *yaw(turn)))
                if places:
                    self.kept.append(({"model": LOOKS[crop], "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None))
        return list(self.kept)
