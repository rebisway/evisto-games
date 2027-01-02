"""Drawing of the works of the lake: its spring, its outlet, the water which runs down, the planted pieces of its banks."""
from array import array
import math

from . import models_forest, models_lake, models_market, models_works
from .lake import SOURCE
from .land import PIECE, here
from .shapes import THING
from .turns import yaw

FALLING = "#70000080"       # tells the shader that a water runs, see shader_nature.py
WATER = "#70{:02X}{:02X}"        # the same: 255 with its mirror, then how muddy it is, up to MUDDY
MUDDY = 114
STEP = .5                   # metres between two points of a stream
LONGEST = 46.               # metres of a stream
DROP = .9                   # metres under the ground of the end of the outlet
SPROUTED = 1.5              # days after which the plants hide the mulch
BED, FULL, DEEP = 2.2, .20, .45     # metres from the middle of an open stream to its banks, of its water over the bed, and of the depth it shows
LIFT = .09                  # metres of a stream above the ground


def ahead():
    """Direction of the end of the outlet."""
    (ax, az), (bx, bz) = here.OUTLET_WAY[-2:]
    return math.atan2(bx - ax, bz - az)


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


def brook(terrain):
    """Points along the stream, from the pond to the edge of the map, close enough to follow the ground."""
    way, found = [(here.POND[0], here.POND[1] + 13), *here.OUTLET_WAY, *here.BROOK], []
    for (ax, az), (bx, bz) in zip(way, way[1:]):
        count = max(1, round(math.dist((ax, az), (bx, bz)) / STEP))
        found += [(ax + (bx - ax) * n / count, az + (bz - az) * n / count) for n in range(count)]
    # round the corners, and let it wander a little in its bed
    smooth = []
    for n in range(len(found)):
        near = found[max(0, n - 6):n + 7]
        x, z = sum(p[0] for p in near) / len(near), sum(p[1] for p in near) / len(near)
        smooth.append((x + .30 * math.sin(.55 * STEP * n), z))
    return [(x, z) for x, z in smooth if terrain.cell(x, z)]


def bed_water(terrain, points):
    """The water of an open stream: a flat band as wide as its bed, which never goes up, as deep as its uv tells."""
    vertices, rows, y = array("f"), [], math.inf
    last = len(points) - 1
    for n, (x, z) in enumerate(points):
        (ax, az), (bx, bz) = points[max(0, n - 1)], points[min(last, n + 1)]
        size = math.hypot(bx - ax, bz - az) or 1.
        y = min(y, max(terrain.height(x, z) + FULL, terrain.water if n < 12 else -math.inf))
        rows.append([(x + side * BED * (bz - az) / size, y, z - side * BED * (bx - ax) / size, 0, 1, 0, DEEP * (1 - side * side), 1.) for side in (-1, -.5, 0, .5, 1)])
    for one, two in zip(rows, rows[1:]):
        for k in range(4):
            for corner in (one[k], two[k], two[k + 1], one[k], two[k + 1], one[k + 1]):
                vertices.extend(corner)
    return vertices


def ribbon(terrain, points, start=None, wide=(.28, .75), lift=LIFT):
    """A stream along these points. `start` is the altitude it falls from. The length of the normal is how much water there is."""
    vertices, corners, along, y = array("f"), [], 0., start
    last = len(points) - 1
    for n, (x, z) in enumerate(points):
        a, b = points[max(0, n - 1)], points[min(last, n + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        size = math.hypot(dx, dz) or 1.
        ground = terrain.height(x, z) + lift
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
        self.body = None            # mesh of the water of an open stream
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
            put(models_lake.spring, *here.SPRING, math.atan2(here.POND[0] - here.SPRING[0], here.POND[1] - here.SPRING[1]))
            for number in range(SOURCE):
                if number not in lake.opened:
                    put((models_market.rubble0, models_market.rubble1, models_market.rubble2)[number % 3], *lake.spots[number], number * 1.7, .62)
            if here.BROOK:              # the bed is open: bundles hold its banks, one side then the other
                for n, (x, z, heading) in enumerate(here.OUTLET):
                    if n in lake.firm:
                        side = 2.5 if n % 2 else -2.5
                        put(models_works.coping if here.STONE_BANKS else models_forest.fascine, x + side * math.cos(heading), z - side * math.sin(heading), heading + math.pi / 2, .86)
                    elif n not in lake.dug and n % 2:
                        put(models_works.silt if here.STONE_BANKS else models_forest.branches, x, z, n * 1.3)
            elif lake.dug or lake.firm:
                put(models_lake.intake, *here.OUTLET_WAY[0], math.atan2(here.OUTLET_WAY[1][0] - here.OUTLET_WAY[0][0], here.OUTLET_WAY[1][1] - here.OUTLET_WAY[0][1]))
            if here.BROOK:
                pass
            elif len(lake.firm) == len(here.OUTLET):
                put(models_lake.outfall, *here.OUTFLOW, ahead(), y=terrain.height(*here.OUTFLOW) - DROP)
            elif lake.ordered:
                for n, (x, z, heading) in enumerate(here.OUTLET):
                    if n not in lake.dug:
                        put(models_market.marker, x, z, heading)
            self.kept = [({"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None) for make, places in groups.items()]
        return self.kept

    def waters(self, ui, town, eye, sees, time):
        """The elements of the streams, once the water runs."""
        terrain, lake, found = town.terrain, town.lake, []
        wanted = []
        if lake.runs:
            wanted.append(("spring", here.SPRING, (terrain.version, terrain.water)))
        if lake.linked and lake.full:
            wanted.append(("stream" if here.BROOK else "fall", here.OUTLET[len(here.OUTLET) // 2][:2] if here.BROOK else here.OUTFLOW, terrain.version))
        for name, (x, z), state in wanted:
            mesh, known = self.streams.get(name, (None, None))
            if known != (lake, state):
                if name == "spring":
                    made = ribbon(terrain, downhill(terrain.height, x + .3, z + .5, 14., terrain.water - .1), wide=(.22, .4))
                elif name == "stream":
                    points = brook(terrain)
                    made = ribbon(terrain, points, wide=(1.1, 1.3), lift=FULL + .03)
                    body = bed_water(terrain, points)
                    if self.body is None:
                        self.body = ui.mesh_upload(body)
                    else:
                        ui.mesh_update(self.body, body)
                else:
                    points = downhill(terrain.height, x + 1.2 * math.sin(ahead()), z + 1.2 * math.cos(ahead()), LONGEST)
                    made = ribbon(terrain, [(x + .5 * math.sin(ahead()), z + .5 * math.cos(ahead())), *points], terrain.height(x, z) - DROP - .1)
                if mesh is None:
                    mesh = ui.mesh_upload(made)
                else:
                    ui.mesh_update(mesh, made)
                self.streams[name] = mesh, (lake, state)
            if sees(x, terrain.height(x, z) - 6, z, 190. if name == "stream" else 22.):
                if name == "stream":
                    found.append({"mesh": self.body, "color": WATER.format(0, round(MUDDY * lake.mud)), "params": (*eye, time % 3600), "pick": False, "shadow": False})
                found.append({"mesh": mesh, "color": FALLING, "params": (*eye, time % 3600), "blend": True, "pick": False, "shadow": False})
        return found


def lake_skin(skin, lake):
    """The bare earth over the outlet while it is dug, and the mulch of the planted pieces, on a Skin of ground_view.py."""
    for n in lake.dug:
        x, z, heading = here.OUTLET[n]
        done = n in lake.firm

        def point(i, j, x=x, z=z, heading=heading):
            aside, along = 1.1 * (2 * i / 6 - 1), PIECE * (j / 4 - .5)
            return x + aside * math.cos(heading) + along * math.sin(heading), z - aside * math.sin(heading) + along * math.cos(heading)
        skin.grid(6, 4, point, lambda x, z, i, j, done=done: (.72 if done else 1.) - .75 * abs(2 * i / 6 - 1) ** 2, "mud" if done else "soil")
    for n in [n for n, age in lake.planted.items() if age < SPROUTED]:
        x, z = lake.planted_at(n)
        skin.grid(8, 8, lambda i, j, x=x, z=z: (x + .7 * (i - 4), z + .7 * (j - 4)),
                  lambda a, b, i, j, x=x, z=z: .85 - .30 * math.dist((a, b), (x, z)), "soil")
    return skin.vertices
