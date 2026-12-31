"""Drawing of the works of the lake: its spring, its outlet, the water which runs down, the planted pieces of its banks."""
from array import array
import math

from . import models_lake, models_market
from .lake import OUTFLOW, OUTLET, PIECE, SOURCE, SPRING, WAY
from .pond import POND
from .shapes import THING
from .turns import yaw

FALLING = "#70000080"       # tells the shader that a water runs, see shader_nature.py
STEP = .5                   # metres between two points of a stream
LONGEST = 46.               # metres of a stream
DROP = .9                   # metres under the ground of the end of the outlet
SPROUTED = 1.5              # days after which the plants hide the mulch
LIFT = .09                  # metres of a stream above the ground
AHEAD = math.atan2(OUTFLOW[0] - WAY[-2][0], OUTFLOW[1] - WAY[-2][1])


def downhill(height, x, z, end, stop=-math.inf):
    """Points from one place to where the ground does not go down any more, `end` metres further at most, or under a level."""
    found, long, way = [(x, z)], 0., None
    while long < end and height(x, z) > stop:
        slope = height(x - .6, z) - height(x + .6, z), height(x, z - .6) - height(x, z + .6)
        steep = math.hypot(*slope)
        if steep < .02:
            break
        aim = slope[0] / steep, slope[1] / steep
        way = aim if way is None else (.6 * way[0] + .4 * aim[0], .6 * way[1] + .4 * aim[1])
        size = math.hypot(*way) or 1.
        x, z, long = x + STEP * way[0] / size, z + STEP * way[1] / size, long + STEP
        found.append((x, z))
    return found


def ribbon(terrain, points, start=None, wide=(.28, .75)):
    """A stream along these points. `start` is the altitude it falls from. The length of the normal is how much water there is."""
    vertices, corners, along, y = array("f"), [], 0., start
    last = len(points) - 1
    for n, (x, z) in enumerate(points):
        a, b = points[max(0, n - 1)], points[min(last, n + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        size = math.hypot(dx, dz) or 1.
        ground = terrain.height(x, z) + LIFT
        former = y if y is not None else ground
        y = ground if start is None else max(ground, start - .55 * (STEP * n) ** 2)      # it falls freely until it meets the ground
        along += math.hypot(STEP, former - y)
        half = wide[0] + (wide[1] - wide[0]) * min(1., n * STEP / 9)
        left = min(1., (last - n) * STEP / 6 + .02)
        corners.append([(x + side * half * dz / size, y - .03 * abs(side), z - side * half * dx / size, side, along, left) for side in (-1, 0, 1)])
    for one, two in zip(corners, corners[1:]):
        for k in (0, 1):
            for x, y, z, side, far, left in (one[k], two[k], two[k + 1], one[k], two[k + 1], one[k + 1]):
                vertices.extend((x, y, z, 0, left, 0, 11 + side, far))
    return vertices


class LakeView:
    def __init__(self):
        self.streams = {}           # by name: mesh, and the state it was made for
        self.shown, self.kept = None, []

    def forget(self):
        self.shown = None

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)]: what stands."""
        terrain, lake = town.terrain, town.lake
        state = terrain.version, lake, lake.changes, things.brush
        if self.shown != state:
            self.shown, self.kept = state, []
            groups = {}

            def put(make, x, z, turn, scale=1., y=None):
                groups.setdefault(make, array("f")).extend((x, terrain.height(x, z) if y is None else y, z, scale, *yaw(turn)))
            put(models_lake.spring, *SPRING, math.atan2(POND[0] - SPRING[0], POND[1] - SPRING[1]))
            for number in range(SOURCE):
                if number not in lake.opened:
                    put((models_market.rubble0, models_market.rubble1, models_market.rubble2)[number % 3], *lake.spots[number], number * 1.7, .62)
            if lake.dug or lake.firm:
                put(models_lake.intake, *WAY[0], math.atan2(WAY[1][0] - WAY[0][0], WAY[1][1] - WAY[0][1]))
            if len(lake.firm) == len(OUTLET):
                put(models_lake.outfall, *OUTFLOW, AHEAD, y=terrain.height(*OUTFLOW) - DROP)
            elif lake.ordered:
                for n, (x, z, heading) in enumerate(OUTLET):
                    if n not in lake.dug:
                        put(models_market.marker, x, z, heading)
            self.kept = [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None) for make, places in groups.items()]
        return self.kept

    def waters(self, ui, town, eye, sees, time):
        """The elements of the streams, once the water runs."""
        terrain, lake, found = town.terrain, town.lake, []
        wanted = []
        if lake.runs:
            wanted.append(("spring", SPRING, (terrain.version, terrain.water)))
        if lake.linked and lake.full:
            wanted.append(("fall", OUTFLOW, terrain.version))
        for name, (x, z), state in wanted:
            mesh, known = self.streams.get(name, (None, None))
            if known != (lake, state):
                if name == "spring":
                    made = ribbon(terrain, downhill(terrain.height, x + .3, z + .5, 14., terrain.water - .1), wide=(.22, .4))
                else:
                    points = downhill(terrain.height, x + 1.2 * math.sin(AHEAD), z + 1.2 * math.cos(AHEAD), LONGEST)
                    made = ribbon(terrain, [(x + .5 * math.sin(AHEAD), z + .5 * math.cos(AHEAD)), *points], terrain.height(x, z) - DROP - .1)
                if mesh is None:
                    mesh = ui.mesh_upload(made)
                else:
                    ui.mesh_update(mesh, made)
                self.streams[name] = mesh, (lake, state)
            if sees(x, terrain.height(x, z) - 6, z, 22.):
                found.append({"mesh": mesh, "color": FALLING, "params": (*eye, time % 3600), "blend": True, "pick": False, "shadow": False})
        return found


def lake_skin(skin, lake):
    """The bare earth over the outlet while it is dug, and the mulch of the planted pieces, on a Skin of ground_view.py."""
    for n in lake.dug:
        x, z, heading = OUTLET[n]
        done = n in lake.firm

        def point(i, j, x=x, z=z, heading=heading):
            aside, along = 1.1 * (2 * i / 6 - 1), PIECE * (j / 4 - .5)
            return x + aside * math.cos(heading) + along * math.sin(heading), z - aside * math.sin(heading) + along * math.cos(heading)
        skin.grid(6, 4, point, lambda x, z, i, j, done=done: (.72 if done else 1.) - .75 * abs(2 * i / 6 - 1) ** 2, "mud" if done else "soil")
    for n in [n for n, age in lake.planted.items() if age < SPROUTED]:
        x, z = lake.spots[SOURCE + len(OUTLET) + n]
        skin.grid(8, 8, lambda i, j, x=x, z=z: (x + .7 * (i - 4), z + .7 * (j - 4)),
                  lambda a, b, i, j, x=x, z=z: .85 - .30 * math.dist((a, b), (x, z)), "soil")
    return skin.vertices
