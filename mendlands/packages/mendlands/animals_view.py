"""Drawing of the wild animals: a few of each kind, which follow ways of their own around the places they live in."""
from array import array
import math
from random import Random

from . import models_animals as models
from .animals_mesh import AnimalMeshes
from .flora import animal
from .land import here
from .models_pen import RACK, TROUGH
from .nature import LIVING
from .pond import LONG, WIDE, depth
from .shader_animals import FLY, HOP, STILL, SWIM, WALK, color, parameters
from .shapes import THING
from .turns import pitch, product, yaw

SEEN = {"insects": 30., "frogs": 45., "rabbits": 130., "birds": 200., "deer": 300., "fish": 60., "foxes": 180.}     # metres from the eye
SHOWN = 14              # butterflies around the eye
SHY = {"rabbits": 28., "deer": 60., "foxes": 45.}     # metres they keep from the fire
ROAM = {"rabbits": 9., "deer": 26., "birds": 24., "foxes": 34.}       # metres around their home
STILL = {"rabbits": 7., "deer": 16., "birds": 9., "foxes": 11.}       # seconds from one place to the next, more or less
PACE = {"rabbits": 2.6, "deer": 1.25, "birds": 6.5, "foxes": 1.9}     # metres a second
JUMP, STRIDE, TROT = .55, 1.15, .62     # metres of a jump, and of two steps of a deer and of a fox
FINE = 9., 34.              # metres from the eye from which an animal of size 1 gets simpler
OWN = {"rabbits": "rabbit", "foxes": "fox", "birds": "thrush", "fish": "trout"}      # mesh of those which hold their own role
LARGE = {"stag": 1.30, "gazelle": .92, "goat": .90, "lynx": 1.25, "genet": .95, "hare": 1.15, "coypu": 1.25, "warthog": 1.20, "jay": 1.15, "hoopoe": 1.05, "kingfisher": .85, "weaver": .80, "horse": 1.42, "wolf": 1.50, "marmot": 1.15, "stork": 2.35}     # size of each, against the one whose role it has
LOW_JUMPS = {"warthog": .03, "coypu": .03, "marmot": .02}      # metres of the jump of those which walk instead
GRAZES = {"goat": 1.20, "stag": 1.50, "horse": 1.45}        # radians its neck goes down to graze, for those whose neck is not that of a roe deer
TROTS = "warthog", "coypu", "marmot"  # the same
SHADOWS = {"rabbits": "rabbit", "deer": "deer", "foxes": "fox"}
HEAVY = "deer", "stag", "gazelle", "goat", "warthog", "horse", "stork"       # the others are small: simpler from nearer
FLAP = 34.              # radians a second
WIDE_RANGING = "deer", "foxes"  # which go anywhere on the living ground
EDGE = .06, .42         # life of the ground where the grass is short enough for the small ones to be seen
COLORS = ((models.yellow_left, models.yellow_right), (models.orange_left, models.orange_right), (models.white_left, models.white_right))


def roll(angle):
    return 0., 0., math.sin(angle / 2), math.cos(angle / 2)


def turn_of(a, b):
    return math.atan2(b[0] - a[0], b[1] - a[1])


class AnimalsView:
    def __init__(self):
        self.meshes = AnimalMeshes()
        self.forget()

    def forget(self):
        self.homes = {}         # of each animal, by kind and number
        self.ways = {}          # points where each goes one after the other
        self.living, self.edges, self.version = [], [], None
        self.near = None, []    # corners around the eye for the butterflies

    def draws(self, things, ui, town, eye, sees):
        """[(element of scene3d, what its copies are)]"""
        self.town, self.terrain, self.time = town, town.terrain, things.time
        if self.version != town.nature.version:
            self.version, self.living, self.edges = town.nature.version, self.corners(LIVING, 1.), self.corners(*EDGE)
        self.groups, self.posed, found = {}, [], []
        self.ui, self.eye = ui, eye
        for number, name in enumerate(SEEN):
            self.what = name
            count = town.animals.number(name)
            if not count or not (self.living or name == "fish"):
                continue
            if name == "insects":
                if not town.rain:
                    self.butterflies(eye, sees, count)
                continue
            for n in range(count):
                place = getattr(self, name)(n)
                if place is None or math.dist(place, eye) > SEEN[name] or not sees(*place, 2.):
                    continue
                getattr(self, "draw_" + name)(n)
                if name in SHADOWS and math.dist(place, eye) < 70:
                    found.append((things.shadow(ui, self.terrain, place, SHADOWS[name]), None))
        for number, place in enumerate(town.yard.places):
            if place.kind == "pen" and place.built and place.number:
                found += self.herd(things, ui, place, number, eye, sees)
        for (make, name), places in self.groups.items():
            kind, which = ("animal", name) if isinstance(name, str) else ("place", name)
            group = {"model": make, "transforms": places, "color": THING, "params": (1, 0, 0, 0)}, (kind, [which] * (len(places) // 8))
            found += things.by_distance(ui, group, eye)
        self.meshes.work(ui)
        return found + self.posed

    def pose(self, name, at, heading, size, **pose):
        """An animal whole, in its pose, see shader_animals.py."""
        away = math.dist(at, self.eye) / size * (1 if name in HEAVY else 2.2)
        mesh = self.meshes.get(self.ui, name, sum(away > start for start in FINE))
        if mesh is not None:
            kind = ("animal", [self.what]) if isinstance(self.what, str) else ("place", [self.what])
            self.posed.append(({"mesh": mesh, "color": color(heading), "params": parameters(name, size, **pose), "transforms": array("f", (*at, 1., 0., 0., 0., 1.))}, kind))

    def put(self, make, at, turn, offset=(0, 0, 0), more=None, scale=1.):
        """A piece of an animal, `offset` being its place in the animal."""
        x, y, z = offset
        if x or y or z:
            ax, ay, az, aw = product(product(turn, (x, y, z, 0)), (-turn[0], -turn[1], -turn[2], turn[3]))
            at = at[0] + scale * ax, at[1] + scale * ay, at[2] + scale * az
        self.groups.setdefault((make, self.what), array("f")).extend((*at, scale, *(product(turn, more) if more else turn)))

    def whereabouts(self, name, n):
        """(x, y, z) of an animal, in the picture or not, or None."""
        if self.version is None or not (self.living or name == "fish"):
            return None
        return getattr(self, name)(n)

    # --- those of a pen

    def herd(self, things, ui, pen, number, eye, sees):
        """The animals of a pen, which are drawn as the wild ones. The shadows of those near the eye."""
        found, self.what = [], number
        for n in range(pen.number):
            self.state = self.stroll(pen, number, n)
            x, z = self.state[:2]
            self.at = x, self.terrain.height(x, z), z
            if math.dist(self.at, eye) > SEEN[pen.animal] or not sees(*self.at, 2.):
                continue
            getattr(self, "draw_" + pen.animal)(n)
            if pen.animal in SHADOWS and math.dist(self.at, eye) < 70:
                found.append((things.shadow(ui, self.terrain, self.at, SHADOWS[pen.animal]), None))
        return found

    def stroll(self, pen, number, n):
        """The same as walk(), from the rack to the trough and anywhere in the open part of a pen."""
        lasts = STILL[pen.animal] * (1. + .13 * (n * 7 % 6))
        k, since = divmod(self.time + n * 5.3, lasts)

        def stop(k):
            rng = Random(f"pen{number}{n} {k}")
            where = rng.random()
            x, z = (RACK[0] + rng.uniform(-.6, .6), RACK[1] + 1.) if where < .25 else (TROUGH[0] + rng.uniform(-.6, .6), TROUGH[1] - .9) if where < .4 else (rng.uniform(-3.2, 3.2), rng.uniform(-.5, 2.4))
            return pen.at(x, z)
        a, b = stop(int(k)), stop(int(k) + 1)
        long, pace = math.dist(a, b), .5 if pen.animal == "birds" else PACE[pen.animal]
        done = since * max(pace, long / (.75 * lasts))
        walks = done < long and pen.animal != "birds"       # these go on foot
        part = min(1., done / long) if long > .01 else 1.
        return a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part, turn_of(a, b), min(done, long), long, None if walks else since

    # --- where they live

    def corners(self, least, most):
        terrain, life = self.terrain, self.town.nature.life
        return [(n % terrain.side * terrain.cell_m, n // terrain.side * terrain.cell_m) for n, alive in enumerate(life) if least <= alive <= most]

    def suits(self, name, x, z):
        """Whether an animal can stand there."""
        cell = self.terrain.cell(x, z)
        least, most = (.5 * LIVING, 1.) if name in WIDE_RANGING else EDGE
        return (cell is not None and cell not in self.town.paths.closed and least <= self.terrain.alive(x, z) <= most and self.terrain.slope(cell) < .5
                and depth(self.terrain, x, z) < 0 and math.dist((x, z), here.FIRE) > SHY.get(name, 0))

    def home(self, name, n):
        """The middle of the ground of an animal, kept as long as it is good."""
        known = self.homes.get((name, n))
        if known and self.suits(name, *known):
            return known
        rng = Random(f"{name}{n if name != 'deer' else n // 3}")        # the deer live by three
        places = self.living if name in WIDE_RANGING else self.edges or self.living
        self.homes[name, n] = next((place for place in (rng.choice(places) for _ in range(40)) if self.suits(name, *place)), None)
        for key in [key for key in self.ways if key[:2] == (name, n)]:
            del self.ways[key]
        return self.homes[name, n]

    def stop(self, name, n, k, home):
        """The place where an animal is after its k-th way."""
        if (name, n, k) not in self.ways:
            rng = Random(f"{name}{n} {k}")
            for _ in range(8):
                a, away = rng.uniform(0, math.tau), ROAM[name] * math.sqrt(rng.random())
                place = home[0] + away * math.sin(a), home[1] + away * math.cos(a)
                if self.suits(name, *place):
                    break
            else:
                place = home
            self.ways[name, n, k] = place
            self.ways.pop((name, n, k - 3), None)
        return self.ways[name, n, k]

    def walk(self, name, n):
        """(x, z, heading, metres done, metres of the way, seconds at rest or None) of an animal which goes from place to place."""
        home = self.home(name, n)
        if home is None:
            return None
        lasts = STILL[name] * (1.6 + .13 * (n * 7 % 6))
        k, since = divmod(self.time + n * 5.3, lasts)
        a, b = self.stop(name, n, int(k), home), self.stop(name, n, int(k) + 1, home)
        long = math.dist(a, b)
        done = since * max(PACE[name], long / (.75 * lasts))
        part = min(1., done / long) if long > .01 else 1.
        return a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part, turn_of(a, b), min(done, long), long, None if part < 1 else since

    def grounded(self, name, n):
        self.state = self.walk(name, n)
        if self.state is None:
            return None
        x, z = self.state[:2]
        self.at = x, self.terrain.height(x, z), z
        return self.at

    # --- each kind: its place, then its pieces there

    def rabbits(self, n):
        return self.grounded("rabbits", n)

    def draw_rabbits(self, n):
        _, _, heading, done, long, rest = self.state
        name = OWN.get(animal("rabbits"), animal("rabbits"))
        size, (x, y, z), trots = (1.05 + .05 * (n % 4)) * LARGE.get(name, 1.), self.at, name in TROTS
        if rest is None:
            phase = done / (JUMP * (.8 if trots else 1.)) % 1
            high = LOW_JUMPS.get(name, .15)
            self.pose(name, (x, y + high * math.sin(math.pi * phase), z), heading, size, gait=WALK if trots else HOP, turn=math.tau * phase, swing=.55 if trots else .85, lean=0. if trots else -.42 * math.cos(math.pi * phase))
            return
        nibbles = rest % 5 < 2.2
        self.pose(name, self.at, heading, size, nod=.45 + .06 * math.sin(16 * rest) if nibbles else -.10, look=0. if nibbles else .5 * math.sin(.8 * self.time + n), tail=.15 * math.sin(3 * rest + n))

    def deer(self, n):
        return self.grounded("deer", n)

    def draw_deer(self, n):
        _, _, heading, done, long, rest = self.state
        name = animal("deer")
        size = (1., .92, .80)[n % 3] * LARGE.get(name, 1.)
        if rest is None:
            steps = math.tau * done / (STRIDE * size)
            self.pose(name, (self.at[0], self.at[1] + .012 * math.sin(2 * steps), self.at[2]), heading, size, gait=WALK, turn=steps, swing=.42, nod=.10 + .05 * math.sin(2 * steps), tail=.1 * math.sin(steps))
            return
        phase = (rest + 2 * n) % 13             # grazes, then looks around
        down = min(1., max(0., min(phase, 9 - phase)) / 1.2)
        down = down * down * (3 - 2 * down)
        self.pose(name, self.at, heading, size, nod=GRAZES.get(name, 1.62) * down + (.05 * math.sin(3 * rest) if down == 1 else 0), look=(1 - down) * .6 * math.sin(.7 * self.time + n), tail=.35 * math.sin(5 * rest + n) * (math.sin(.9 * rest + 2 * n) > .5))

    def foxes(self, n):
        return self.grounded("foxes", n)

    def draw_foxes(self, n):
        """It trots with its head low, then stops, listens, and noses the ground."""
        _, _, heading, done, long, rest = self.state
        name = OWN.get(animal("foxes"), animal("foxes"))
        size = (1.15 - .1 * (n % 2)) * LARGE.get(name, 1.)
        if rest is None:
            steps = math.tau * done / (TROT * size)
            self.pose(name, (self.at[0], self.at[1] + .008 * math.sin(2 * steps), self.at[2]), heading, size, gait=WALK, turn=steps, swing=.62, nod=.22, tail=.16 * math.sin(steps))
            return
        nosing = min(1., max(0., min(rest % 7 - 3, 7 - rest % 7)) / .5)
        self.pose(name, self.at, heading, size, nod=1.05 * nosing + .06 * nosing * math.sin(5 * rest), look=(1 - nosing) * .8 * math.sin(.9 * rest + n), tail=.30 * math.sin(1.7 * rest + n))

    def birds(self, n):
        """One in three circles over the wood, the others fly from a place to another."""
        if n % 3:
            at = self.grounded("birds", n)
            if at and self.state[5] is None:
                _, _, _, done, long, _ = self.state
                self.at = at[0], at[1] + min(9., .45 * long) * math.sin(math.pi * done / long), at[2]
            return self.at if at else None
        home = self.home("birds", n)
        if home is None:
            return None
        around, wide = .42 * self.time + n * 2.1 + .5 * math.sin(.13 * self.time + n), 15 + 2 * (n % 5)
        self.at = home[0] + wide * math.sin(around), self.terrain.height(*home) + 15 + n % 4 + 1.5 * math.sin(.5 * self.time + n), home[1] + wide * math.cos(around)
        self.state = 0, 0, around + math.pi / 2, 0, 1, None
        return self.at

    def draw_birds(self, n):
        _, _, heading, done, long, rest = self.state
        name = OWN.get(animal("birds"), animal("birds"))
        size = 1.25 * LARGE.get(name, 1.)
        if rest is not None:
            peck = max(0., math.sin(2.4 * rest + n)) ** 4
            self.pose(name, self.at, heading + .8 * math.sin(.4 * rest + n), size, lean=-.22 + .85 * peck, look=(1 - peck) * .7 * math.sin(1.9 * self.time + 2 * n))
            return
        circling = n % 3 == 0
        gliding = circling and math.sin(.8 * self.time + n) > .2
        beat = self.time * FLAP * .6 + n
        self.pose(name + "_fly", self.at, heading, size, gait=FLY, lean=0. if circling else -.5 * math.cos(math.pi * done / long), tail=-.30 if circling else 0., flap=.12 if gliding else .15 + .75 * math.sin(beat),
                  late=0. if gliding else .55 * math.sin(beat - .9))

    def frogs(self, n):
        """In the shallows of a hollow, or of the pond."""
        waters = [basin for basin in self.terrain.basins if basin.volume > 2]
        pond = depth(self.terrain, *here.POND) > .5
        if not waters and not pond:
            return None
        n_water = n % (len(waters) + 2 * pond)
        x, z = here.POND if n_water >= len(waters) else (waters[n_water].x, waters[n_water].z)
        k, since = divmod(self.time + 3.7 * n, 11 + n % 5)

        def seat(k):
            key = "frogs", n, int(k), x, z, round(self.terrain.water, 1)
            if key not in self.ways:
                a = n * 2.4 + .35 * math.sin(1.7 * k)
                s, c, long = math.sin(a), math.cos(a), LONG if (x, z) == here.POND else 1.
                away = .5
                while away < 1.6 * WIDE and depth(self.terrain, x + long * away * s, z + away * c) > .14:
                    away += .1
                self.ways[key] = x + long * away * s, z + away * c
                self.ways.pop((*key[:2], int(k) - 3, *key[3:]), None)
            return self.ways[key]
        a, b = seat(k), seat(k + 1)
        part = min(1., since / .5)
        x1, z1 = a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part
        ground = self.terrain.height(x1, z1)
        self.at = x1, ground + max(0., depth(self.terrain, x1, z1) - .03) + .25 * math.sin(math.pi * part), z1
        self.state = turn_of(b, (x, z)) + .5 * math.sin(n)
        return self.at

    def draw_frogs(self, n):
        self.pose("frog", self.at, self.state, 1.2)

    def fish(self, n):
        """Each goes round the lake at its own distance; now and then one leaps."""
        water, t = self.terrain.water, .07 * self.time * (1 + .13 * (n % 4)) * (1 if n % 2 else -1)
        a, part = n * 2.4 + t, .25 + .50 * (n * .618 % 1) + .08 * math.sin(3.1 * t + n)

        def at(a):
            return here.POND[0] + LONG * WIDE * part * math.sin(a), here.POND[1] + WIDE * part * math.cos(a)
        x, z = at(a)
        if depth(self.terrain, x, z) < .5:
            return None
        way = turn_of((x, z), at(a + (.02 if n % 2 else -.02)))
        since = (self.time + 5.7 * n) % (31 + n % 7)
        self.state = way + .10 * math.sin(6 * self.time + n), since / .9 if since < .9 else None
        self.at = x, water, z
        return self.at

    def draw_fish(self, n):
        way, leap = self.state
        x, y, z = self.at
        size, name = 1.1 + .5 * (n * .382 % 1), OWN.get(animal("fish"), animal("fish"))
        swims = .32 * math.sin(7 * self.time + n)
        if leap is None:            # just under the surface
            self.pose(name, (x, y - .115 * size, z), way, size, gait=SWIM, tail=swims)
        else:
            along = .8 * (leap - .5)
            self.pose(name, (x + along * math.sin(way), y + 1.5 * leap * (1 - leap) - .09 * size, z + along * math.cos(way)), way, size, gait=SWIM, lean=-1.2 * (1 - 2 * leap), tail=2 * swims)

    def butterflies(self, eye, sees, count):
        """Those around the eye: the more there are, the more corners of the meadow have one."""
        spot = round(eye[0] / 5), round(eye[2] / 5), self.version
        if self.near[0] != spot:
            reach = SEEN["insects"]
            around = [place for place in self.living if abs(place[0] - eye[0]) < reach and abs(place[1] - eye[2]) < reach]
            around.sort(key=lambda place: math.sin(place[0] * 12.9898 + place[1] * 78.233) * 43758.5453 % 1)
            self.near = spot, around[:min(SHOWN, math.ceil(count / 60 * len(around) / 8))]
        for x, z in self.near[1]:
            seed = x * 1.7 + z * 2.3
            t = self.time + seed
            at = x + 1.6 * math.sin(.61 * t) + .35 * math.sin(2.9 * t), z + 1.6 * math.cos(.47 * t) + .35 * math.cos(3.3 * t)
            place = at[0], self.terrain.height(*at) + .75 + .3 * math.sin(1.1 * t) + .10 * math.sin(6.3 * t), at[1]
            if not sees(*place, .5):
                continue
            heading = math.atan2(.976 * math.cos(.61 * t) + 1.0 * math.cos(2.9 * t), -.752 * math.sin(.47 * t) - 1.15 * math.sin(3.3 * t))
            turn, beat = product(yaw(heading), pitch(-.35)), .35 + .95 * math.sin(FLAP * t * .75)
            left, right = COLORS[int(seed) % 3]
            self.put(models.butterfly, place, turn, scale=1.5)
            self.put(left, place, turn, more=roll(-beat), scale=1.5)
            self.put(right, place, turn, more=roll(beat), scale=1.5)
