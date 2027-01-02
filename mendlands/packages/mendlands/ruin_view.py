"""Drawing of the ruins and of their shadows, which follow the ground."""
from array import array
from functools import lru_cache
import math

from . import models_camp, models_excavator, models_forest, models_giant, models_landfill, models_machines, models_plant, models_scars, models_vale, models_works
from .land import here
from .machines import HEAP
from .ruins import SOLID, TREES
from .shadows import SHADOW, ground_color
from .shapes import THING
from .terrain import SUN
from .turns import yaw

REACH = 36.         # metres around the middle of a ruin which hold all of it and its shadow
HIGH = {"bucket_wheel": 20., "foundry": 20., "chimney": 32., "gasometer": 13.}     # metres, for those above the 11 m of the others
LIFT = .06          # metres of a shadow above the ground
SINK = .2           # metres a ruin may go down so that none of its feet hangs in the air
STAGES = 6          # looks of a ruin while it is taken apart
STEP, THIN = .8, .3 # metres between the points of a shadow, and of that of a thin thing
MAKERS = {name: getattr(module, name) for module in (models_giant, models_machines, models_plant, models_camp, models_excavator, models_forest, models_works, models_landfill, models_vale, models_scars) for name in SOLID if hasattr(module, name)}
# parts which make the shadows: two points (x, height, z) and a half width
HALL = (((-9., 6.6, 0), (9., 6.6, 0), 6.4), ((-9., 0, 0), (9., 0, 0), 6.8))
HOUSE = ((-3.6, 2.9, 0), (3.6, 2.9, 0), 3.), ((-4.4, 0, 0), (4.4, 0, 0), 3.1)
VILLAGE = "old_barn", "forge", "school"
CASTERS = {**dict.fromkeys(VILLAGE, HOUSE), "cenotaph": (((0, 0, 0), (0, 2.5, 0), .5),), "old_mill": (((-2., 0, -2.3), (2., 0, -2.3), .4), ((-2., 2., -2.3), (2., 2., -2.3), .5), ((2.2, 1.9, -2.), (2.2, 1.9, 2.), .5), ((4.4, .5, .1), (4.4, 1.6, .1), .5)), "sluice": (((-.72, .5, 0), (.72, .5, 0), .5), ((-.72, 1.2, 0), (.72, 1.2, 0), .3)), "machine_hall": HALL, "sorting_hall": HALL, "lodging_hall": HALL, "foundry": (((0, 0, 0), (0, 15., 0), 3.6), ((-9.2, 0, -5.), (-9.2, 10., -5.), 1.7), ((-9.2, 0, 5.), (-9.2, 10., 5.), 1.7)), "hauler": (((0, 0, -3.4), (0, 0, 3.), 1.3), ((0, 1.6, -3.2), (0, 1.6, .2), 1.2), ((0, 2.6, .8), (0, 2.6, 1.6), 1.)), "chimney": (((0, 0, 0), (0, 29., 0), 1.7),),
           "gasometer": (((0, 0, 0), (0, 6.5, 0), 6.2),), "portal": (((-10.5, 9., 0), (10.5, 9., 0), .9), ((-9.5, 0, 0), (-9.5, 8.6, 0), .5), ((9.5, 0, 0), (9.5, 8.6, 0), .5)), "old_panels": (((-6., 1.2, -2.), (6., 1.2, -2.), 1.2), ((-6., 1.2, 2.), (6., 1.2, 2.), 1.2)),
           "crusher": (((0, 0, 0), (0, 7, 0), 3.),), "conveyor": (((0, 1, -13), (0, 9, 13), 1.3),), "heap": (((0, 0, 0), (0, 2.2, 0), 3.6),),
           "silos": (((-2.4, 0, -1.5), (-2.4, 9, -1.5), 2.), ((2.4, 0, -1.5), (2.4, 9, -1.5), 2.), ((-6, 1, 3.3), (3, 1, 5), 2.)),
           "wreck": (((0, .5, -10), (1, .8, 9.5), 1.5),), "excavator": (((0, 0, -1), (0, 0, 1), 2.3), ((0, 0, -.5), (0, 2.6, -.5), 2.2), ((.8, 2.5, 2), (2., 2.5, 6), .8)),
           "loader": (((0, 0, -1.6), (0, 0, 3.2), 2.), ((0, 0, -1.6), (0, 2.2, -1.6), 1.5), ((0, 0, .4), (0, 2.6, .4), 1.3)), "truck": (((0, 0, -2.8), (0, 0, 2.6), 1.9), ((0, 0, -2.4), (0, 2.6, -2.4), 1.5), ((0, 0, 1.8), (0, 2.6, 1.8), 1.5), ((0, 2.4, -2.4), (0, 2.6, 1.8), 1.5)), "wagon": (((0, .3, -.8), (0, .9, .8), .9),),
           "rolls": (((0, 0, 0), (0, 2, 0), 1.8),), "drums": (((0, .5, 0), (0, 3.4, 0), 2.4), ((5.6, .5, 1.8), (5.6, 3.4, 1.8), 2.3)),
           "bucket_wheel": (((0, 0, -2), (0, 0, 2), 5.), ((0, 0, 0), (0, 6, -2), 4.), ((0, 4, 3), (0, 4, 22), 1.4), ((1.7, 1, 24), (1.7, 8, 24), 1.8), ((0, 7, -5), (0, 9, -17), 1.9),
                            ((0, 6, 0), (0, 19, -1.5), 1.6)),
           "office": (((0, 0, 0), (0, 5, 0), 4.6),), "burnt_tree": (((0, 0, 0), (0, 6.8, 0), .22), ((0, 1.6, 0), (0, 5.2, 0), .55)), "sawmill": (((-2.6, 3., 0), (2.6, 3., 0), 2.2), ((-2., .5, -3.3), (1.4, .5, -3.3), .7)), "dead_tree": (((0, 0, 0), (0, 4.4, 0), .30), ((0, 2.7, 0), (-.7, 4.2, -1.3), .20), ((0, 2.1, 0), (1.2, 3.1, .9), .20), ((0, 3.3, 0), (-1.2, 4.2, .7), .18), ((0, 3.7, 0), (.9, 5., -.7), .18), ((0, 4.2, 0), (.2, 5.6, .5), .17)), "old_pump": (((0, 0, -.6), (0, 0, 1.2), .5), ((0, 0, -.25), (0, .95, -.25), .30)), "workshop": (((0, 1, -5), (0, 3, 5), 6.5),)}


class RuinView:
    def __init__(self):
        self.shown = {}         # for each ruin: the ground, the brush and the stage it was made for
        self.draws, self.patches = {}, {}

    def forget(self):
        self.shown.clear()

    def visible(self, things, ui, town, camera, sees):
        """[(element of scene3d, what its copy is)] of the ruins which may be in the picture."""
        found, terrain = [], town.terrain
        for number, (ruin, kg, whole) in enumerate(zip(here.RUINS, town.holding, town.whole)):
            stage = math.ceil(STAGES * kg / whole) if whole else STAGES
            if number in town.machines.heaps:
                stage = math.ceil(STAGES * town.machines.heaps[number] / HEAP)
            if not stage or number in town.machines.gone:
                continue
            mended = any(engine.number == number and engine.works for engine in (town.machines.panels, *town.machines.halls))
            state = terrain.version, things.brush, stage
            if self.shown.get(number) != state:
                self.shown[number] = state
                self.draws[number] = self.make(things, ui, terrain, number, ruin, stage / STAGES)
                self.clean(things, ui, town)
            middle, (body, *shadow) = self.draws[number]
            name = ruin.kind if stage == STAGES else f"{ruin.kind}@{stage}"
            if sees(*middle, REACH) and not camera.hidden(terrain, middle[0], middle[1] + HIGH.get(ruin.kind, 11.), middle[2], REACH):
                make = getattr(models_scars if ruin.kind in VILLAGE else models_works, ruin.kind + "_mended") if mended else MAKERS[ruin.kind]
                mesh = things.far_mesh(ui, name + "_mended" * mended, make, math.dist(middle, camera.eye) / ruin.scale, stage / STAGES)
                found += ({**body[0], "mesh": mesh}, body[1]), *shadow
        return found

    def clean(self, things, ui, town):
        """Forget the meshes of the stages which are over."""
        used = {f"{ruin.kind}@{math.ceil(STAGES * kg / whole)}" for ruin, kg, whole in zip(here.RUINS, town.holding, town.whole) if whole} | {f"heap@{n}" for n in range(1, STAGES)}
        for name in [name for name in things.meshes if "@" in name and name.split(" ")[0] not in used]:
            ui.mesh_release(things.meshes.pop(name))

    def make(self, things, ui, terrain, number, ruin, share):
        height = terrain.height(ruin.x, ruin.z)
        lowest = min(terrain.height(*ruin.place(x, z)) for x, z, _ in SOLID[ruin.kind])
        middle = ruin.x, max(lowest, height - SINK) - .04, ruin.z
        vertices = ground_shadow(terrain, ruin, share)
        count = len(vertices) // 8
        x, z = sum(vertices[::8]) / count, sum(vertices[2::8]) / count
        if number in self.patches:
            ui.mesh_update(self.patches[number], vertices)
        else:
            self.patches[number] = ui.mesh_upload(vertices)
        return middle, (({"transforms": array("f", (*middle, ruin.scale, *yaw(ruin.turn))),
                          "color": THING, "params": (things.light(terrain, ruin.x, ruin.z), 0, 0, 0)}, ("ruin", [number])),
                        ({"mesh": self.patches[number], "color": ground_color(terrain, x, z, things.brush), "params": SHADOW, "pick": False}, None))


def ground_shadow(terrain, ruin, share=1.):
    """Piece of ground under the shadows of all the parts, in metres of the map, `share` being what is left of their height. They make a single mesh: one drawn over
    another would hide it. The first uv is 0 where the shadow is full, 1 at its edge."""
    parts, step = [], THIN if ruin.kind in (*TREES, "old_pump") else STEP
    for *ends, wide in CASTERS[ruin.kind]:
        flat = []
        for x, y, z in ends:
            x, z = ruin.place(x, z)
            y *= share
            flat += x - SUN[0] / SUN[1] * y * ruin.scale, z - SUN[2] / SUN[1] * y * ruin.scale
        parts.append((*flat, wide * ruin.scale))

    def away(x, z):
        nearest = 1.5
        for ax, az, bx, bz, wide in parts:
            dx, dz = bx - ax, bz - az
            t = min(1., max(0., ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz or 1.)))
            nearest = min(nearest, math.hypot(x - ax - t * dx, z - az - t * dz) / wide)
        return nearest if nearest > 1 else max(0., (nearest - .5) / .5)

    @lru_cache(maxsize=None)
    def corner(i, j):
        x, z = i * step, j * step
        y = terrain.height(x, z)
        nx, nz = y - terrain.height(x + .5, z), y - terrain.height(x, z + .5)
        n = math.sqrt(nx * nx + nz * nz + .25)
        return x, y + LIFT, z, nx / n, .5 / n, nz / n, away(x, z), 0.

    x0, x1 = min(min(p[0], p[2]) - p[4] for p in parts), max(max(p[0], p[2]) + p[4] for p in parts)
    z0, z1 = min(min(p[1], p[3]) - p[4] for p in parts), max(max(p[1], p[3]) + p[4] for p in parts)
    vertices = array("f")
    for j in range(int(z0 / step), int(z1 / step) + 1):
        for i in range(int(x0 / step), int(x1 / step) + 1):
            square = corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)
            if min(point[6] for point in square) < 1:
                for k in (0, 1, 2, 0, 2, 3):
                    vertices.extend(square[k])
    return vertices
