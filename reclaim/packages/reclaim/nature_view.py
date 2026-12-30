"""Drawing of what lives: trees, meadow and water. The nearer, the finer; the models come a few leaves at a time."""
from array import array
import math
from random import Random
import time

from . import models_nature as models
from .plants import KINDS
from .refuge import LEVEL, POND, REACH, WIDE, depth
from .turns import product, yaw

PLANT, WATER = "#A0A0A0", "#707070"     # tell the shader what the meshes are
TREES = {"oak": models.oak, "birch": models.birch, "pine": models.pine, "spruce": models.spruce, "bush": models.bush, "rock": models.rock}
COVERS = {"grass": models.grass, "purple": models.purple, "pink": models.pink, "white": models.white, "yellow": models.yellow,
          "reeds": models.reeds, "lilies": models.lilies}
NEARER = 22., 60., 140.     # metres from the eye where a tree gets simpler, times Level.plants
CLOSE, FAR = 15., 62.       # metres from the eye of the fine and of the simple clumps, times Level.plants
TILE = 8.                   # metres along the side of the squares of the meadow
DENSE = 100                 # clumps tried in each
LIGHTS = 4                  # shades of a clump
WORK = .004                 # seconds given to a frame
FINE_WATER = .8             # metres of a square of the water


class NatureView:
    def __init__(self):
        self.meshes = {}            # by name and fineness
        self.making = None          # name and generator of the one being made
        self.tiles = {}             # clumps of each square: {(cover, light): transforms}
        self.water = None
        self.time = 0.
        self.shown, self.meadow = None, []      # squares drawn, and their draws
        self.known = None           # the relief the clumps stand on

    def draws(self, ui, town, camera, level, dt):
        """[(element of scene3d, None)], the nearest first."""
        self.time += dt
        terrain, eye, sees = town.terrain, camera.eye, camera.sight()
        if self.known != terrain.version:
            self.known, self.shown = terrain.version, None
            self.tiles.clear()
            if self.water is not None:
                ui.mesh_release(self.water)
                self.water = None
        if self.water is None:
            self.water = ui.mesh_upload(*surface(terrain, town.canopy))
        self.wanted = []
        found = self.trees(town, eye, sees, level) + self.covers(terrain, eye, sees, level)
        self.work(ui, town)
        found.append({"mesh": self.water, "color": WATER, "params": (*eye, self.time % 3600), "pick": False})
        return [(draw, None) for draw in found]

    def mesh(self, name, fine):
        """The best mesh there is; a finer one is asked for."""
        if (name, fine) not in self.meshes:
            self.wanted.append((name, fine))
        for other in (*range(fine, 4), *range(fine - 1, -1, -1)):
            if (name, other) in self.meshes:
                return self.meshes[name, other]
        return None

    def trees(self, town, eye, sees, level):
        groups = {}
        for plant in town.plants:
            y = town.terrain.height(plant.x, plant.z)
            high, radius, _ = KINDS[plant.kind]
            if sees(plant.x, y + high * plant.size, plant.z, 1.7 * max(high, radius) * plant.size):
                away = math.dist((plant.x, y + high * plant.size, plant.z), eye) / (level.plants * plant.size)
                if plant.kind in ("bush", "rock"):
                    away *= 2.2
                fine = sum(away > start for start in NEARER)
                groups.setdefault((fine, plant.kind, plant.look), array("f")).extend((plant.x, y, plant.z, plant.size, *yaw(plant.turn)))
        found = []
        for (fine, kind, look), places in sorted(groups.items()):
            mesh = self.mesh((kind, look), fine)
            if mesh is not None:
                found.append({"mesh": mesh, "transforms": places, "color": PLANT, "params": (1, 0, 0, 0), "pick": False})
        return found

    def covers(self, terrain, eye, sees, level):
        """The meadow, put together again when other squares are seen."""
        shown = []
        first = [int((POND[k] - REACH) // TILE) for k in (0, 1)]
        count = int(2 * REACH / TILE) + 1
        for j in range(first[1], first[1] + count):
            for i in range(first[0], first[0] + count):
                x, z = (i + .5) * TILE, (j + .5) * TILE
                away = math.dist((x, LEVEL, z), eye)
                if away < FAR * level.plants and terrain.cell(x, z) and sees(x, LEVEL + 1, z, .8 * TILE):
                    shown.append((away, i, j))
        shown = [(i, j, int(away > CLOSE * level.plants + TILE / 2)) for away, i, j in sorted(shown)]
        self.missing = [(i, j) for i, j, _ in shown if (i, j) not in self.tiles]
        state = shown, len(self.tiles), len(self.meshes)
        if self.shown != state:
            self.shown = state
            groups = {}
            for i, j, fine in shown:
                for (cover, light), places in self.tiles.get((i, j), {}).items():
                    groups.setdefault((fine, cover, light), array("f")).extend(places)
            self.meadow = []
            for (fine, cover, light), places in groups.items():
                mesh = self.mesh(cover, fine)
                if mesh is not None:
                    self.meadow.append({"mesh": mesh, "transforms": places, "color": PLANT, "params": ((light + .5) / LIGHTS, 0, 0, 0), "pick": False})
        return self.meadow

    def work(self, ui, town):
        """Go on with the squares, then with the models, the simplest first."""
        end = time.perf_counter() + WORK
        while self.missing and time.perf_counter() < end:
            i, j = self.missing.pop(0)
            self.tiles[i, j] = clumps(town.terrain, town.canopy, i, j)
        while time.perf_counter() < end:
            if self.making is None:
                if not self.wanted:
                    # those of the covers are asked for again when the squares change
                    return
                name, fine = max(self.wanted, key=lambda one: (one[1], isinstance(one[0], str)))
                coarser = 3 if isinstance(name, tuple) else 1
                while coarser > fine and (name, coarser) in self.meshes:
                    coarser -= 1
                make = TREES[name[0]](name[1], coarser) if isinstance(name, tuple) else COVERS[name](coarser)
                self.making = (name, coarser), make
            key, make = self.making
            made = next(make)
            if made:
                self.meshes[key] = ui.mesh_upload(*made)
                self.making, self.shown = None, None
                return


def clumps(terrain, canopy, i, j):
    """What covers a square of the ground."""
    rng, found = Random(i * 7919 + j * 104729 + 5), {}
    for _ in range(DENSE):
        x, z = (i + rng.random()) * TILE, (j + rng.random()) * TILE
        pick, size, turn = rng.random(), rng.uniform(.75, 1.25), rng.uniform(0, math.tau)
        if not terrain.cell(x, z):
            continue
        alive, wet = terrain.alive(x, z), depth(terrain, x, z)
        y = LEVEL - wet if wet > -math.inf else terrain.height(x, z)
        if wet > 0:
            patch = patches(x + 40, z)
            if wet < .55 and patch > .1 and pick < .75:
                cover, y = "reeds", LEVEL
            elif .5 < wet < 1.5 and patches(x, z + 70) > .35 and pick < .30:
                cover, y = "lilies", LEVEL
            else:
                continue
        elif pick > alive * 1.25:
            continue
        else:
            cover, choice = "grass", rng.random()
            shaded = canopy.light(x, y, z)
            if shaded > .5:
                for name, shift, part in (("purple", 0, .62), ("white", 31, .42), ("yellow", 57, .34), ("pink", 83, .40)):
                    if choice < part * min(1., max(0., 3 * (patches(x + shift, z - shift) - .12))):
                        cover = name
                        break
            if -.10 < wet and patches(x + 40, z) > 0:
                cover = "reeds"
        light = min(LIGHTS - 1, int(canopy.light(x, y, z) * LIGHTS))
        lean = (0., 0., 0., 1.)
        if cover not in ("reeds", "lilies"):
            climb = [(terrain.height(x + a, z + b) - y) / .4 for a, b in ((.4, 0), (0, .4))]
            long = math.sqrt(1 + (climb[0] ** 2 + climb[1] ** 2) / 4)
            lean = -climb[1] / -2 / -long, 0., climb[0] / 2 / long, 1 / long
        found.setdefault((cover, light), array("f")).extend((x, y, z, size, *product(lean, yaw(turn))))
    return found


def patches(x, z):
    """Where a flower gathers, between -1 and 1."""
    return (math.sin(x * .31 + 1.7 * math.sin(z * .19)) + math.sin(z * .37 + 1.3 * math.sin(x * .23 + 2))) / 2


def surface(terrain, canopy):
    """The water: a flat grid over the pond, with the depth and the light of each corner."""
    wide, high = int(5 * WIDE / FINE_WATER), int(3.6 * WIDE / FINE_WATER)
    vertices, indices, wet = array("f"), array("I"), []
    for j in range(high + 1):
        for i in range(wide + 1):
            x, z = POND[0] + (i - wide / 2) * FINE_WATER, POND[1] + (j - high / 2) * FINE_WATER
            deep = LEVEL - terrain.height(x, z)
            wet.append(deep > -.02)
            vertices.extend((x, LEVEL, z, 0, 1, 0, deep, canopy.light(x, LEVEL, z)))
    for j in range(high):
        for i in range(wide):
            a = j * (wide + 1) + i
            if any(wet[n] for n in (a, a + 1, a + wide + 1, a + wide + 2)):
                indices.extend((a, a + wide + 1, a + 1, a + 1, a + wide + 1, a + wide + 2))
    return vertices, indices
