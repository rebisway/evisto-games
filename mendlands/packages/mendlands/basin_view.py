"""Drawing of the water of the basins and of the rain."""
from array import array
import math
from random import Random

from .basins import RADIUS
from .shapes import NUMBERS, THING

STILL = "#7000FF"           # tells the shader: water without mirror nor reeds around
FINE = .45                  # metres of a square of the water
AWAY = 220.                 # metres from the eye where a basin is still worth drawing
DROPS, ROUND, TALL = 1600, 14., 12.      # streaks of rain, metres around the eye and of their fall
FALL = 9.                   # metres a second
GRAINS, WAY, BLOW = 900, 26., 13.        # grains of a sandstorm, metres of their way and metres a second


def squares(basin):
    """The flat grid over a basin: (corners along x, [(x, z, altitude of the ground)]), nothing beyond the bank."""
    half = math.ceil((RADIUS + .6) / FINE)
    places = [(basin.x + i * FINE, basin.z + j * FINE) for j in range(-half, half + 1) for i in range(-half, half + 1)]
    height = basin.terrain.height
    return 2 * half + 1, [(x, z, height(x, z) if math.dist((x, z), (basin.x, basin.z)) < RADIUS + .6 else math.inf) for x, z in places]


def surface(bed, level, light):
    """A water at this altitude on a grid, with the depth and the light of each corner."""
    row, places = bed
    vertices, indices = array("f"), array("I")
    wet = [level - ground > -.02 for *_, ground in places]
    for x, z, ground in places:
        vertices.extend((x, level, z, 0, 1, 0, max(-1., level - ground), light(x, level, z)))
    for a in range(len(places) - row):
        if (a + 1) % row and any(wet[n] for n in (a, a + 1, a + row, a + row + 1)):
            indices.extend((a, a + row, a + 1, a + 1, a + row, a + row + 1))
    return vertices, indices


def grains():
    """Sand which flies along x around the origin, twice its way long for it to go on without a jump."""
    rng, made = Random(9), array("f")
    for _ in range(GRAINS):
        y, z, long = 6 * rng.random() ** 1.6, rng.uniform(-ROUND, ROUND), rng.uniform(.10, .55)
        x, thin = rng.uniform(0, WAY), .0025 + .004 * rng.random()
        for ahead in (x, x + WAY):
            for dy, dz in ((thin, 0), (0, thin)):
                corners = (ahead, y - dy, z - dz), (ahead + long, y - dy, z - dz), (ahead + long, y + dy, z + dz), (ahead, y + dy, z + dz)
                for order in ((0, 1, 2, 0, 2, 3), (0, 2, 1, 0, 3, 2)):
                    for n in order:
                        made.extend((*corners[n], 0, 1, 0, NUMBERS["straw"] + .5, .5))
    return made


def streaks():
    """Falling drops around the origin, twice their fall high for it to go on without a jump. Each is seen from all sides."""
    rng, made = Random(4), array("f")
    for _ in range(DROPS):
        a, away = rng.uniform(0, math.tau), ROUND * math.sqrt(rng.uniform(.01, 1))
        x, y, z, long = away * math.sin(a), rng.uniform(0, TALL), away * math.cos(a), rng.uniform(.18, .34)
        thin = .0018 + .0003 * away
        for up in (y, y + TALL):
            for dx, dz in ((thin, 0), (0, thin)):
                corners = (x - dx, up, z - dz), (x + dx, up, z + dz), (x + dx, up + long, z + dz), (x - dx, up + long, z - dz)
                for order in ((0, 1, 2, 0, 2, 3), (0, 2, 1, 0, 3, 2)):
                    for n in order:
                        made.extend((*corners[n], 0, 1, 0, NUMBERS["white"] + .5, .5))
    return made


class BasinView:
    def __init__(self):
        self.pool = []              # meshes nobody uses
        self.rain = self.sand = None
        self.forget()

    def forget(self):
        """Another game begins."""
        self.pool += [mesh for mesh, _ in getattr(self, "made", {}).values()]
        self.made = {}              # by basin: its mesh, and what it was made for
        self.beds = {}              # by basin: the version of the relief, and the grid

    def draws(self, ui, terrain, eye, sees, time):
        found = []
        for basin in terrain.basins:
            if basin.level == -math.inf or math.dist((basin.x, basin.level, basin.z), eye) > AWAY or not sees(basin.x, basin.level, basin.z, RADIUS + 1):
                continue
            mesh, known = self.made.get(basin, (None, None))
            state = basin.level, terrain.version, None if terrain.cast else terrain.canopy
            if known != state:
                if self.beds.get(basin, (None,))[0] != terrain.version:
                    self.beds[basin] = terrain.version, squares(basin)
                made = surface(self.beds[basin][1], basin.level, (lambda *_: 1.) if terrain.cast else terrain.canopy.light)
                mesh = mesh or (self.pool.pop() if self.pool else None)
                if mesh is None:
                    mesh = ui.mesh_upload(*made)
                else:
                    ui.mesh_update(mesh, *made)
                self.made[basin] = mesh, state
            found.append({"mesh": mesh, "color": STILL, "params": (*eye, time % 3600), "pick": False, "shadow": False})
        return found

    def sandstorm(self, ui, eye, ground, time):
        """The sand around the eye."""
        if self.sand is None:
            self.sand = ui.mesh_upload(grains())
        return {"mesh": self.sand, "at": (eye[0] - 1.5 * WAY + WAY * (time * BLOW / WAY % 1), max(ground, eye[1] - 4.), eye[2]), "scale": 1., "color": THING,
                "params": (1, 2, 0, 0), "pick": False, "shadow": False}

    def shower(self, ui, eye, time):
        """The rain around the eye."""
        if self.rain is None:
            self.rain = ui.mesh_upload(streaks())
        return {"mesh": self.rain, "at": (eye[0], eye[1] - 1.5 * TALL + TALL * (1 - time * FALL / TALL % 1), eye[2]), "scale": 1., "color": THING,
                "params": (1, 2, 0, 0), "pick": False, "shadow": False}
