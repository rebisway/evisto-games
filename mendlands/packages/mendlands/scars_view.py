"""Drawing of what the scarred land has besides its houses: the edge of the closed zones, and the path of memory."""
from array import array
import math

from . import models_market, models_scars
from .ground_view import Skin
from .land import PIECE, here
from .shapes import THING
from .turns import yaw
from .zones import ASKED, KNOWN, OPEN, UNKNOWN

EDGES = {UNKNOWN: models_scars.zone_old, KNOWN: models_scars.zone_mapped, ASKED: models_scars.zone_visited}
SIDE = 4.               # metres between two posts
WIDE = 1.7              # metres of the path


class ScarsView:
    def __init__(self):
        self.shown, self.kept, self.mesh = None, [], None

    def forget(self):
        self.shown = None

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)]"""
        zones, trail, terrain = town.zones, town.trail, town.terrain
        if not here.ZONES:
            return []
        state = zones, zones.changes, trail.changes, trail.ordered, terrain.version, things.brush
        if self.shown == state:
            return self.kept
        self.shown, self.kept = state, []
        groups = {}

        def put(make, x, z, turn, what=None):
            groups.setdefault((make, what), array("f")).extend((x, terrain.height(x, z), z, 1., *yaw(turn)))
        for number, (x, z, radius) in enumerate(here.ZONES):
            zone = zones.states[number]
            if zone == OPEN:
                continue
            make = EDGES.get(zone) or (models_scars.zone_fence if number in zones.fenced else models_scars.zone_mapped)
            count = round(math.tau * radius / SIDE)
            for n in range(count):
                a = math.tau * n / count
                # a piece goes along x from its post to the next one
                put(make, x + radius * math.sin(a), z + radius * math.cos(a), a + math.pi / count, number)
        for number, (x, z, heading) in enumerate(trail.spots):
            if number in trail.laid:
                if number % 7 == 3:
                    put(models_scars.bench, x - 1.9 * math.cos(heading), z + 1.9 * math.sin(heading), heading - math.pi / 2)
            elif trail.ordered:
                put(models_market.marker, x, z, heading)
        self.kept = [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": what is not None}, what if what is None else ("zone", [what] * (len(places) // 8))) for (make, what), places in groups.items()]
        skin = Skin(terrain)
        for number in trail.laid:
            x, z, heading = trail.spots[number]

            def point(i, j, x=x, z=z, heading=heading):
                aside, along = WIDE * (i / 4 - 1), PIECE * 1.15 * (j / 4 - .5)
                return x + aside * math.cos(heading) + along * math.sin(heading), z - aside * math.sin(heading) + along * math.cos(heading)
            skin.grid(8, 4, point, lambda a, b, i, j: .5 + .9 * (WIDE / 2 - abs(WIDE * (i / 4 - 1))), "gravel", 1.)
        if skin.vertices:
            if self.mesh is None:
                self.mesh = ui.mesh_upload(skin.vertices)
            else:
                ui.mesh_update(self.mesh, skin.vertices)
            self.kept.append(({"mesh": self.mesh, "color": THING, "params": (1, -1, 0, 0), "blend": True, "pick": False, "shadow": False}, None))
        return self.kept
