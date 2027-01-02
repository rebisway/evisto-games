"""Drawing of the road, of the soiled terrace and of the works of the lake, on the relief as it is."""
from array import array
import math

from . import models_forest, models_market
from .lake_view import lake_skin
from .land import PIECE, here
from .pollution import CLEAN, SIDE, WORST, leaked
from .road import WIDE
from .shapes import NUMBERS, THING
from .turns import yaw

LIFT = .07              # metres above the ground
STEP = 1.               # metres of a square of the terrace
SHOWN = .52             # risk from which the oil is seen on the ground
RUBBLE = models_market.rubble0, models_market.rubble1, models_market.rubble2


class Skin:
    """A thin layer over the ground. The shader gives it a ragged edge where its strength is about a half, see shader.py."""

    lift = 0.               # metres above the other layers

    def __init__(self, terrain):
        self.terrain, self.vertices = terrain, array("f")

    def grid(self, columns, rows, point, strength, paint, stones=0.):
        """`point(i, j)` gives x and z, `strength(x, z, i, j)` what there is of it, from 0 to 1."""
        height, made = self.terrain.height, []
        for j in range(rows + 1):
            for i in range(columns + 1):
                x, z = point(i, j)
                slope = (height(x - .4, z) - height(x + .4, z)) / .8, (height(x, z - .4) - height(x, z + .4)) / .8
                size, left = math.hypot(*slope, 1), min(1., max(0., strength(x, z, i, j)))
                made.append((left, (x, height(x, z) + LIFT + self.lift, z, slope[0] / size, 1 / size, slope[1] / size, NUMBERS[paint] + .02 + .96 * left, stones)))
        row = columns + 1
        for j in range(rows):
            for i in range(columns):
                corners = [made[j * row + i], made[(j + 1) * row + i], made[(j + 1) * row + i + 1], made[j * row + i + 1]]
                if max(left for left, _ in corners) > 0:
                    for k in (0, 1, 2, 0, 2, 3):
                        self.vertices.extend(corners[k][1])


def road_skin(terrain, road):
    """The two tracks of the cleared pieces, and the gravel of the firm ones."""
    skin = Skin(terrain)
    columns, rows, half = 14, 4, WIDE / 2 + 1.
    for number in road.cleared:
        x, z, heading = here.ROAD_PIECES[number]
        firm = number in road.firm
        first, last = (number - 1 in road.firm, number + 1 in road.firm) if firm else (True, True)

        def point(i, j, x=x, z=z, heading=heading):
            aside, along = half * (2 * i / columns - 1), PIECE * (j / rows - .5)
            return x + aside * math.cos(heading) + along * math.sin(heading), z - aside * math.sin(heading) + along * math.cos(heading)

        def strength(x, z, i, j, firm=firm, first=first, last=last):
            aside = abs(half * (2 * i / columns - 1))
            if not firm:
                return .62 - 1.1 * abs(aside - .85)
            return min(1., .5 + (WIDE / 2 - aside)) * (1 if first or j else .3) * (1 if last or j < rows else .3)
        skin.grid(columns, rows, point, strength, "gravel" if firm else "mud", float(firm))
    return skin.vertices


def soil_skin(terrain, soil):
    """The oil on the ground, then the bare earth or the compost of the pieces which were worked on."""
    skin = Skin(terrain)
    if not here.SOILED:
        return skin.vertices
    COLUMNS, ROWS = here.SOILED_SIZE
    corner = here.SOILED[0] - COLUMNS * SIDE / 2, here.SOILED[1] - ROWS * SIDE / 2

    def risk(x, z):
        i, j = (min(count - 1, max(0, int((v - start) / SIDE))) for v, start, count in ((x, corner[0], COLUMNS), (z, corner[1], ROWS)))
        number = j * COLUMNS + i
        return leaked(x, z) * soil.risk[number] / soil.first[number]
    skin.grid(int(COLUMNS * SIDE / STEP), int(ROWS * SIDE / STEP), lambda i, j: (corner[0] + STEP * i, corner[1] + STEP * j),
              lambda x, z, i, j: .5 + 1.6 * (risk(x, z) - SHOWN), "oil")
    for number, (x, z) in enumerate(here.SOILED_SPOTS):
        dug = soil.first[number] > WORST and soil.risk[number] < CLEAN
        if dug or number in soil.fed:
            skin.grid(8, 8, lambda i, j, x=x, z=z: (x + .8 * (i - 4), z + .8 * (j - 4)),
                      lambda a, b, i, j, x=x, z=z: .5 + .45 * (SIDE / 2 + .1 - math.hypot(max(0, abs(a - x) - 1.4), max(0, abs(b - z) - 1.4)) - 1.4), "mud" if dug else "soil")
    return skin.vertices


class GroundView:
    def __init__(self):
        self.meshes = {}        # by name: the mesh, and what it was made for
        self.shown, self.kept = None, []

    def forget(self):
        self.shown = None

    def skin(self, ui, name, make, terrain, ground):
        """The mesh of a layer, made again when the ground changes. None when there is nothing to see."""
        state = terrain.version, ground, ground.changes
        mesh, known, empty = self.meshes.get(name, (None, None, True))
        if known != state:
            vertices = make(terrain, ground)
            empty = not vertices
            if vertices and mesh is None:
                mesh = ui.mesh_upload(vertices)
            elif vertices:
                ui.mesh_update(mesh, vertices)
            self.meshes[name] = mesh, state, empty
        return None if empty else mesh

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)]"""
        terrain, road, soil, lake = town.terrain, town.road, town.soil, town.lake
        slopes = town.slopes
        state = terrain.version, slopes, slopes.changes, slopes.ordered, road, road.changes, soil, soil.changes, lake, lake.changes, things.brush
        if self.shown != state:
            self.shown, self.kept = state, []
            groups = {}

            def put(make, x, z, turn, scale=1.):
                groups.setdefault(make, array("f")).extend((x, terrain.height(x, z), z, scale, *yaw(turn)))
            if here.FUEL_DEPOT:
                put(models_market.fuel_depot, *here.FUEL_DEPOT)
            for number, (x, z, heading) in enumerate(here.ROAD_PIECES):
                if number not in road.cleared:
                    put(RUBBLE[number % 3], x, z, number * 1.9)
                elif number % 4 == 0:
                    for side in (-1, 1):
                        put(models_market.marker, x + side * 2.3 * math.cos(heading), z - side * 2.3 * math.sin(heading), heading)
            for number in soil.known:
                risk = soil.risk[number]
                put(models_market.flag_bad if risk > WORST else models_market.flag_poor if risk > CLEAN else models_market.flag_good,
                    here.SOILED_SPOTS[number][0] - 1.6, here.SOILED_SPOTS[number][1] - 1.6, .6 + .3 * (number % 3))
            for number, (x, z, up) in enumerate(slopes.spots):
                if number in slopes.held:       # two rows of bundles on a piece, along the slope
                    for ahead in (-1.3, 1.2):
                        put(models_forest.fascine, x + ahead * math.sin(up), z + ahead * math.cos(up), up, 1.08)
                elif number in slopes.known:
                    put(models_market.flag_poor if number < slopes.steep else models_market.flag_good, x, z, .6 + .3 * (number % 3), 1.5)
                elif slopes.ordered:
                    put(models_market.marker, x, z, up)
            self.kept = [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None) for make, places in groups.items()]
            for name, make, ground in (("road", road_skin, road), ("soil", soil_skin, soil), ("lake", lambda terrain, lake: lake_skin(Skin(terrain), lake), lake)):
                if (mesh := self.skin(ui, name, make, terrain, ground)) is not None:
                    self.kept.append(({"mesh": mesh, "color": THING, "params": (1, -1, 0, 0), "blend": True, "pick": False, "shadow": False}, None))
        return self.kept
