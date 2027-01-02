"""Drawing of the conveyors, the pieces which are still to be fitted, and what they carry."""
from array import array
import math

from . import models_landfill, models_market, models_waste, models_works, models_yard
from .belts import PIECE
from .shapes import THING
from .turns import yaw

SPEED = .9              # metres a second
APART = 2.2             # metres between two things carried
CARRIED = {"scrap_metal": models_waste.sheets, "scrap_wood": models_waste.planks, "board": models_yard.board, "gravel": models_yard.gravel, "organic_waste": models_yard.organic, "compost": models_landfill.compost, "scrap_glass": models_yard.glass_crate,
           "scrap_plastic": models_yard.plastic, "scrap_rubber": models_yard.tyres, "inert_residue": models_yard.residue, "sand": models_yard.sand, "charcoal": models_yard.charcoal}


class BeltView:
    def __init__(self):
        self.shown, self.kept = None, []

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)]"""
        belts, terrain = town.belts, town.terrain
        if not belts.lines:
            return []
        state = belts, belts.changes, terrain.version, [belt.done for belt in belts.lines]
        if self.shown != state:
            self.shown, self.kept = state, []
            for number, belt in enumerate(belts.lines):
                turn, groups = yaw(belt.heading), {}
                for n in range(belt.pieces):
                    x, z = belt.middle(n)
                    fitted = n < belt.done
                    groups.setdefault(models_works.belt_piece if fitted else models_market.marker, array("f")).extend((x, terrain.height(x, z), z, belt.long / belt.pieces / PIECE if fitted else 1., *turn))
                self.kept += [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0)}, ("belt", [number] * (len(places) // 8))) for make, places in groups.items()]
        found = list(self.kept)
        for belt in belts.lines:
            make = belt.moving and CARRIED.get(belt.moving)
            if make:
                places = array("f")
                for n in range(int(belt.long / APART)):
                    x, z = belt.at((n * APART + SPEED * things.time) % belt.long)
                    places.extend((x, terrain.height(x, z) + models_works.TABLE + .04, z, .42, *yaw(belt.heading + math.pi / 2 + .3 * (n % 3 - 1))))
                found.append(({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None))
        return found
