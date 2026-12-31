"""Drawing of the work in the wood: the marks of what is ordered, the stumps, the trees which fall."""
from array import array
import math

from . import models_plant
from .plants import KINDS
from .shapes import THING
from .turns import product, yaw

LASTS = 2.6             # seconds from the last stroke to the ground, then on it
LANDS = 1.7
SEEN = 160.             # metres from the eye


def leaning(heading, angle):
    """The turn which tips a tree over towards a heading."""
    s = math.sin(angle / 2)
    return math.cos(heading) * s, 0., -math.sin(heading) * s, math.cos(angle / 2)


class ForestView:
    def __init__(self):
        self.begun = {}         # when each tree began to fall, by its place

    def draws(self, things, ui, town, eye, sees):
        """[(element of scene3d, None)]"""
        terrain, forest, found = town.terrain, town.forest, []
        for name, tint in (("fell", 1.), ("gather", .7)):
            for x, z in forest.marks[name]:
                at = x, terrain.height(x, z), z
                plant = forest.plant((x, z))
                if plant and sees(*at, 2) and math.dist(at, eye) < SEEN:
                    found.append((things.mark(ui, at, tint * (.55 + 2 * KINDS[plant.kind][2] * plant.size)), None))
        places = array("f")
        for x, z, trunk, *_ in forest.stumps:
            if trunk > .02:
                places.extend((x, terrain.height(x, z) - .03, z, trunk / models_plant.STUMP, *yaw(x + z)))
        if places:
            from .things import in_picture
            group = in_picture(({"model": models_plant.stump, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None), sees)
            found += things.by_distance(ui, group, eye) if group else []
        return found

    def falling(self, forest, time):
        """[(plant, turn)] of the trees which are falling now."""
        found = []
        for plant, heading in forest.falling:
            since = time - self.begun.setdefault((plant.x, plant.z), time)
            if since < LASTS:
                t = min(1., since / LANDS)
                bounce = .035 * math.sin(14 * (since - LANDS)) * math.exp(-5 * (since - LANDS)) if since > LANDS else 0.
                found.append((plant, product(leaning(heading, 1.5 * t ** 2.6 - abs(bounce)), yaw(plant.turn))))
        forest.falling = [(plant, heading) for plant, heading in forest.falling if time - self.begun[plant.x, plant.z] < LASTS]
        self.begun = {(plant.x, plant.z): self.begun[plant.x, plant.z] for plant, _ in forest.falling}
        return found
