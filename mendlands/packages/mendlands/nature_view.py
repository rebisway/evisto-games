"""Drawing of what lives: trees, meadow and water. The nearer, the finer; the models come a few leaves at a time."""
from array import array
import math
from random import Random
import time

from . import models_flora, models_nature as models
from .basin_view import BasinView, surface
from .copies import Copies
from .flora import CLIMATES, MEADOWS, cover as growing, species
from .forest_view import ForestView
from .habitat import FLOWERS, patches
from .lake_view import MUDDY, WATER
from .land import here
from .nature import TILE
from .plants import KINDS, shadow
from .pond import WIDE, depth
from .turns import product, yaw

PLANT = "#A0A0A0"           # tells the shader what the meshes are
TREES = {"oak": models.oak, "birch": models.birch, "pine": models.pine, "spruce": models.spruce, "bush": models.bush, "rock": models.rock,
         **{name: getattr(models_flora, name) for climate in CLIMATES.values() for name in climate.values()}}
COVERS = {"grass": models.grass, "purple": models.purple, "pink": models.pink, "white": models.white, "yellow": models.yellow,
          "reeds": models.reeds, "lilies": models.lilies, **{name: getattr(models_flora, name) for meadow in MEADOWS.values() for name in meadow.values()}}
NEARER = 18., 38., 72., 140.     # metres from the eye where a tree gets simpler, times Level.plants
COARSEST = len(NEARER)      # number of the simplest model of a tree
CLOSE, FAR = 15., 62.       # metres from the eye of the fine and of the simple clumps, times Level.plants
DENSE = 150                 # clumps tried in each square of the meadow
LIGHTS = 4                  # shades of a clump
WORK = .004                 # seconds given to a frame
FINE_WATER = .8             # metres of a square of the water
WOOD = 32.                  # metres along the side of the squares of plants looked at together
TREE, LOW = 1, 2            # how the wind moves them, see shader_wind.py
TALLEST = 14.               # metres from the ground to the top of a tree
SHORE = 60.                 # metres from the pond where what stands is reflected
MOWN = .72                  # part of its height the grass loses when it is cut
WET = 1.9                   # metres from the middle of the stream without any grass
CAST = 2                    # degrees by which the tree which casts a shadow is simpler than the one which is seen


class NatureView:
    def __init__(self):
        self.meshes = {}            # by name and fineness
        self.making = None          # name and generator of the one being made
        self.time = 0.
        self.water = None
        self.basins = BasinView()
        self.felled = ForestView()
        self.copies = Copies()
        self.forget()

    def forget(self):
        """Another game begins: only the models are still good."""
        self.nature = self.known = self.cast = None
        self.basins.forget()
        self.tiles = {}             # clumps of each square: (number of its last change, {(cover, light): transforms})
        self.grounds = {}           # altitude of the middle of each square
        self.woods, self.grown = {}, None       # plants by square, and the version of the nature they are of
        self.shown, self.meadow = None, []      # squares drawn, and their draws
        self.groves = {}            # draws of the trees and of their reflections, and what they were made for
        self.bed, self.flood = None, None       # corners of the water, and the level and the shade it was made for
        self.mirror = None          # what the water reflects, None when it is not seen

    def draws(self, ui, town, camera, level, dt):
        """[(element of scene3d, None)], the nearest first."""
        self.time += dt
        self.cut = town.grass.cut
        nature, terrain, eye, sees = town.nature, town.terrain, camera.eye, camera.sight()
        if self.nature is not nature:
            self.forget()
            self.copies.clear(ui)
            self.nature = nature
        if (self.known, self.cast) != (terrain.version, terrain.cast):
            self.known, self.cast, self.shown, self.bed = terrain.version, terrain.cast, None, None
            self.tiles.clear()
            self.grounds.clear()
        if self.grown != nature.version:
            self.grown, self.woods = nature.version, {}
            for plant in nature.plants:
                self.woods.setdefault((int(plant.x // WOOD), int(plant.z // WOOD)), []).append(plant)
        self.wanted = []
        found = self.trees(ui, camera, sees, level) + self.tumble(ui, town.forest, eye, sees, level) + self.covers(ui, terrain, eye, sees, level)
        found += self.pond(ui, terrain, camera, sees, level, town.lake.mud)
        found += self.basins.draws(ui, terrain, eye, sees, self.time)
        if town.rain:
            found.append(self.basins.shower(ui, eye, self.time))
        if town.storm > .15:
            found.append(self.basins.sandstorm(ui, eye, terrain.ground(eye[0], eye[2]), self.time))
        self.work(ui, terrain)
        return [(draw, None) for draw in found]

    def mesh(self, name, fine):
        """The best mesh there is; a finer one is asked for."""
        if (name, fine) not in self.meshes:
            self.wanted.append((name, fine))
        for other in (*range(fine, COARSEST + 1), *range(fine - 1, -1, -1)):
            if (name, other) in self.meshes:
                return self.meshes[name, other]
        return None

    def trees(self, ui, camera, sees, level, simpler=0, near=None):
        """Draws of the plants in the picture, or of those `near` a point, `simpler` by some degrees. They only change with
        the view, the plants and the models. With true shadows, simpler trees which are not drawn cast them."""
        eye, moss = camera.eye, float(self.nature.terrain.water > here.LEVEL - 1)    # the boulders are bare until the pond is back
        state = eye, camera.target, level, self.grown, moss, len(self.meshes)
        known, found = self.groves.get(near, (None, None))
        if known == state:
            return found
        missing, groups = len(self.wanted), {}
        for (i, j), plants in self.woods.items():
            x, z = (i + .5) * WOOD, (j + .5) * WOOD
            if near and math.dist((x, z), near) > SHORE or not sees(x, plants[0].y + TALLEST / 2, z, .71 * WOOD + TALLEST):
                continue
            for plant in plants:
                high, radius, _ = KINDS[plant.kind]
                y, size = plant.y + high * plant.size, plant.size
                seen = sees(plant.x, y, plant.z, 1.7 * max(high, radius) * size)
                casts = level.shadow and not near and (seen or falls(plant, sees))
                if seen or casts:
                    away = math.dist((plant.x, y, plant.z), eye) / (level.plants * size)
                    if plant.kind in ("bush", "rock"):
                        away *= 1.7
                    fine = min(COARSEST, simpler + sum(away > start for start in NEARER))
                    place = plant.x, plant.y, plant.z, size, *yaw(plant.turn)
                    if seen:
                        groups.setdefault((fine, plant.kind, plant.look, False), array("f")).extend(place)
                    if casts:
                        groups.setdefault((min(COARSEST, fine + CAST), plant.kind, plant.look, True), array("f")).extend(place)
        found = []
        for (fine, kind, look, cast), places in sorted(groups.items()):
            mesh = self.mesh((species(kind), look), fine)
            if mesh is not None:
                found.append({"mesh": mesh, "transforms": self.copies.put(ui, (near, fine, kind, look, cast), places), "color": PLANT,
                              "params": (1, moss, 0 if kind == "rock" else TREE, 0), "pick": False, "shadow": cast, "shown": not cast})
        self.groves[near] = None if len(self.wanted) > missing else state, found
        return found

    def tumble(self, ui, forest, eye, sees, level):
        """The trees which have just been felled, on their way to the ground."""
        found = []
        for plant, turn in self.felled.falling(forest, self.time):
            at = plant.x, plant.y, plant.z
            if sees(*at, 1.5 * TALLEST) and KINDS[plant.kind][2]:
                mesh = self.mesh((species(plant.kind), plant.look), min(COARSEST, sum(math.dist(at, eye) / (level.plants * max(.05, plant.size)) > start for start in NEARER)))
                if mesh is not None:
                    found.append({"mesh": mesh, "transforms": array("f", (*at, plant.size, *turn)), "color": PLANT, "params": (1, 0, TREE, 0), "pick": False, "shadow": level.shadow})
        return found

    def covers(self, ui, terrain, eye, sees, level):
        """The meadow, put together again when other squares are seen or when it has changed."""
        shown, far = [], FAR * level.plants
        for i, j in self.nature.tiles:
            x, z = (i + .5) * TILE, (j + .5) * TILE
            if abs(x - eye[0]) > far or abs(z - eye[2]) > far:
                continue
            if (i, j) not in self.grounds:
                self.grounds[i, j] = terrain.height(x, z)
            y = self.grounds[i, j]
            away = math.dist((x, y, z), eye)
            if away < far and sees(x, y, z, .8 * TILE):
                shown.append((away, i, j))
        shown = [(i, j, int(away > CLOSE * level.plants + TILE / 2)) for away, i, j in sorted(shown)]
        self.missing = [(i, j) for i, j, _ in shown if self.tiles.get((i, j), (None,))[0] != self.nature.tiles[i, j]]
        if self.shown != shown:
            self.shown = shown
            groups = {}
            for i, j, fine in shown:
                for (cover, light), places in self.tiles.get((i, j), (0, {}))[1].items():
                    groups.setdefault((fine, cover, light), array("f")).extend(places)
            self.meadow = []
            for (fine, cover, light), places in groups.items():
                mesh = self.mesh(growing(cover), fine)
                if mesh is not None:
                    self.meadow.append({"mesh": mesh, "transforms": self.copies.put(ui, (fine, cover, light), places), "color": PLANT,
                                        "params": ((light + .5) / LIGHTS, 0, 0 if cover == "lilies" else LOW, 0), "pick": False, "shadow": False})
        return self.meadow

    def pond(self, ui, terrain, camera, sees, level, mud):
        """The water, once there is some, and what it reflects."""
        eye = camera.eye
        self.mirror = None
        if terrain.water == -math.inf or not sees(here.POND[0], terrain.water, here.POND[1], 2 * WIDE):
            return []
        if self.bed is None:
            self.bed, self.flood = corners(terrain), None
        if self.flood != (terrain.water, terrain.canopy):
            self.flood = terrain.water, terrain.canopy
            made = surface(self.bed, terrain.water, (lambda *_: 1.) if terrain.cast else terrain.canopy.light)
            if self.water is None:
                self.water = ui.mesh_upload(*made)
            else:
                ui.mesh_update(self.water, *made)
        if level.close and eye[1] > terrain.water + .1:
            self.mirror = self.trees(ui, camera, lambda x, y, z, radius: sees(x, 2 * terrain.water - y, z, radius), level, 1, here.POND)
        return [{"mesh": self.water, "color": WATER.format(255 * (self.mirror is not None), round(MUDDY * mud)), "params": (*eye, self.time % 3600), "pick": False, "shadow": False}]

    def work(self, ui, terrain):
        """Go on with the squares, then with the models, the simplest first."""
        end = time.perf_counter() + WORK
        while self.missing and time.perf_counter() < end:
            i, j = self.missing.pop(0)
            self.tiles[i, j] = self.nature.tiles[i, j], clumps(terrain, terrain.canopy, i, j, self.cut)
            self.shown = None
        while time.perf_counter() < end:
            if self.making is None:
                if not self.wanted:
                    # those of the covers are asked for again when the squares change
                    return
                name, fine = max(self.wanted, key=lambda one: (one[1], isinstance(one[0], str)))
                coarser = COARSEST if isinstance(name, tuple) else 1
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


def falls(plant, sees):
    """Whether the shadow of a plant may be in the picture."""
    x, z, radius = shadow(plant)
    return sees(x, plant.y, z, radius)


def in_stream(x, z):
    """Whether the water of the open stream runs there."""
    way = here.OUTLET_WAY + here.BROOK
    return any(min(a[1], b[1]) - 2 < z < max(a[1], b[1]) + 2 and abs(a[0] + (b[0] - a[0]) * min(1., max(0., (z - a[1]) / (b[1] - a[1]))) - x) < WET for a, b in zip(way, way[1:]))


def clumps(terrain, canopy, i, j, cut=lambda x, z: 0.):
    """What covers a square of the ground. The places never move: more and more are taken as the ground comes alive.
    `cut` tells how short the grass is at a point."""
    rng, found = Random(i * 7919 + j * 104729 + 5), {}
    for _ in range(DENSE):
        x, z = (i + rng.random()) * TILE, (j + rng.random()) * TILE
        pick, size, turn, choice = rng.random(), rng.uniform(.75, 1.25), rng.uniform(0, math.tau), rng.random()
        if not terrain.cell(x, z):
            continue
        alive, wet = terrain.alive(x, z), depth(terrain, x, z)
        if terrain.flowing and alive and in_stream(x, z):
            continue
        if wet <= 0 and pick > alive * 1.25:
            continue
        y, light = terrain.height(x, z), None
        short = cut(x, z) if wet <= -.10 else 0.
        size *= (.45 + .55 * min(1., 1.4 * alive)) * (1 - MOWN * short) if wet <= 0 else 1.
        if wet > 0:
            if wet < .55 and patches(x + 40, z) > .1 and pick < .75:
                cover, y = "reeds", y + wet
            elif .5 < wet < 1.5 and patches(x, z + 70) > .35 and pick < .30:
                cover, y = "lilies", y + wet
            else:
                continue
        else:
            cover, light = "grass", canopy.light(x, y, z)
            if light > .5 and alive > .55 and short < .3 + .4 * pick:
                for name, shift, part in FLOWERS:
                    if choice < part * min(1., max(0., 3 * (patches(x + shift, z - shift) - .12))):
                        cover = name
                        break
            if -.10 < wet and patches(x + 40, z) > 0:
                cover = "reeds"
        light = LIGHTS - 1 if terrain.cast else min(LIGHTS - 1, int((canopy.light(x, y, z) if light is None else light) * LIGHTS))
        lean = (0., 0., 0., 1.)
        if cover not in ("reeds", "lilies"):
            climb = [(terrain.height(x + a, z + b) - y) / .4 for a, b in ((.4, 0), (0, .4))]
            long = math.sqrt(1 + (climb[0] ** 2 + climb[1] ** 2) / 4)
            lean = -climb[1] / -2 / -long, 0., climb[0] / 2 / long, 1 / long
        found.setdefault((cover, light), array("f")).extend((x, y, z, size, *product(lean, yaw(turn))))
    return found


def corners(terrain):
    """(corners along x, [(x, z, altitude of the ground)]) of a flat grid over the pond."""
    wide, high = int(5 * WIDE / FINE_WATER), int(3.6 * WIDE / FINE_WATER)
    places = [(here.POND[0] + (i - wide / 2) * FINE_WATER, here.POND[1] + (j - high / 2) * FINE_WATER) for j in range(high + 1) for i in range(wide + 1)]
    return wide + 1, [(x, z, terrain.height(x, z)) for x, z in places]
