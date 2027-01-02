"""What lives on the map. It begins as a desert: the player has the first seeds planted, the ground comes alive around what
grows, and grown plants sow others there. Left alone, it becomes a forest, and the spring of the hollow runs again."""
from array import array
import math
from random import Random

from .basins import RADIUS as BASIN, REACH
from .land import here
from .plants import DAYS, KINDS, LOOKS, TURN, Canopy, Plant, boulders, groves, shadow
from .pond import in_hollow, level_for, moisture
from .terrain import CHUNK, noise, smooth
from .weather import dry

STEP = 180                  # minutes between two looks at what has grown
DAWN = 6 * 60               # minute of the day when seeds come up
TILE = 8.                   # metres along the side of the squares of the meadow
STEEP = .6                  # slope on which nothing holds
EDGE = 5.                   # metres left along the border of the map
BED = 2.9                   # metres from the middle of a piece of a stream where its water runs
CLOSE = .42                 # metres between two plants, against the sum of the radii of their crowns
LIVING = .30                # life of the ground a wild seed needs
DRY, WET = .8, 1.7          # days a plant ages in a day, far from water and beside it
MOST = 900                  # plants: beyond, nothing comes up any more
SPREAD, FURTHEST = .6, 12.  # metres a day, and metres at most, the living ground goes on from a grown plant
ROOTS, DEEP = .3, .5        # moisture of the ground which keeps a young plant alive, and growth from which it finds water by itself
LASTS = 2.                  # days a young plant lives without water in a dry spell, where the land is harsh
AROUND = 32.                # metres from the pond where the living ground feeds the spring


class Nature:
    def __init__(self, terrain, seed):
        self.terrain, self.seed = terrain, seed
        self.first = array("f", terrain.bare)               # the ground before anything grew
        self.life = array("f", bytes(4 * len(self.first)))  # of each corner, from 0 to 1
        self.rough = noise(seed + 5)
        self.plants = boulders(terrain, seed) + groves(terrain, seed)
        self.withered = 0       # plants which have died of thirst since habitat.py looked
        self.seeds = dict(here.SEEDS)
        self.tiles = {}         # living squares of the meadow, with the number of their last change
        self.changes = 0        # of the meadow
        self.carried = 0.       # part of the seeds the birds take further, see animals.py
        self.version = 0        # grows when the plants change
        self.green = None, 0., 0.       # version, then m² of meadow and of wood, see missions.py
        self.picked = {}        # plants whose seeds were collected, by place: days before they give some again
        self.reached = {}       # what each plant has already done to the ground, by place
        size = terrain.cell_m
        self.springs = [j * terrain.side + i for j in range(int((here.POND[1] - AROUND) / size), int((here.POND[1] + AROUND) / size))
                        for i in range(int((here.POND[0] - AROUND) / size), int((here.POND[0] + AROUND) / size))
                        if 0 <= i <= terrain.cells and 0 <= j <= terrain.cells and terrain.corner(i, j) > here.LEVEL]
        self.settle()

    @property
    def trees(self):
        return sum(plant.kind not in ("rock", "bush") for plant in self.plants)

    # --- planting

    def refusal(self, kind, x, z, others=()):
        """Why nothing can be planted there, or None. `others`: (kind, x, z) of what is going to be."""
        terrain, cell = self.terrain, self.terrain.cell(x, z)
        if not cell or min(x, z) < EDGE or max(x, z) > terrain.size_m - EDGE:
            return "outside"
        if terrain.slope(cell) > STEEP:
            return "steep"
        if in_hollow(terrain, x, z) or here.BROOK and any(math.dist((x, z), piece[:2]) < BED for piece in here.OUTLET):
            return "hollow"
        if any(math.dist((x, z), (basin.x, basin.z)) < BASIN for basin in terrain.basins):
            return "in_basin"
        radius = KINDS[kind][1]
        for i in range(int(x // TILE) - 1, int(x // TILE) + 2):
            for j in range(int(z // TILE) - 1, int(z // TILE) + 2):
                for other in self.places.get((i, j), ()):
                    if math.dist((x, z), (other.x, other.z)) < CLOSE * (radius + KINDS[other.kind][1]):
                        return "close"
        if any(math.dist((x, z), place) < CLOSE * (radius + KINDS[other][1]) for other, *place in others):
            return "close"
        return None

    def plant(self, kind, x, z, rng, age=0., wet=-1.):
        plant = Plant(kind, rng.randrange(LOOKS), x, z, rng.uniform(.7, 1.2), rng.uniform(-TURN, TURN), age, self.terrain.height(x, z), wet)
        self.plants.append(plant)
        self.places.setdefault((int(x // TILE), int(z // TILE)), []).append(plant)
        self.version += 1
        return plant

    # --- time

    def step(self, minutes, closed=()):
        """One tick, which ends at this minute of the game. True when the water has risen. Nothing comes up in `closed` cells."""
        if minutes % STEP:
            return False
        for plant in self.plants:
            if plant.kind in DAYS:
                water = 1. if plant.wet > 0 else moisture(self.terrain, plant.x, plant.z)
                plant.age += STEP / 1440 * (DRY + (WET - DRY) * water)
                if plant.wet > 0:
                    plant.wet = max(0., plant.wet - STEP / 1440)
                plant.follow_age()
                if here.HARSH and plant.wet >= 0:       # planted by the inhabitants
                    thirsty = plant.wet <= 0 and water < ROOTS and plant.grown < DEEP and dry(self.seed, (minutes - 1) // 1440)
                    plant.dry = plant.dry + STEP / 1440 if thirsty else 0.
        if here.HARSH:
            self.wither()
        if minutes % 1440 == DAWN:
            self.sow(minutes // 1440, closed)
        return self.settle()

    def wither(self):
        """The young plants which have been dry for too long die."""
        for plant in [plant for plant in self.plants if plant.dry >= LASTS]:
            reach, _ = self.fell(plant)
            self.renew(plant.x, plant.z, reach)
            self.withered += 1

    def sow(self, day, closed):
        """The seeds of the grown plants, where the ground lives. The same day of the same game always gives the same ones."""
        rng = Random(self.seed * 1009 + day)
        for parent in [plant for plant in self.plants if plant.ripe and (plant.x, plant.z) not in self.picked]:
            if rng.random() > here.SOWING:
                continue
            kind = parent.kind if rng.random() < .8 else rng.choice(("bush", "birch"))
            a, away = rng.uniform(0, math.tau), KINDS[parent.kind][1] * parent.size * rng.uniform(.8, 3.5)
            if self.carried and rng.random() < self.carried:
                away *= rng.uniform(3, 8)
            x, z = parent.x + away * math.cos(a), parent.z + away * math.sin(a)
            if len(self.plants) >= MOST:
                return
            if self.refusal(kind, x, z) or self.terrain.alive(x, z) < LIVING or self.terrain.cell(x, z) in closed:
                continue
            self.plant(kind, x, z, rng)

    def settle(self):
        """Bring the ground, the shade and the water to what the plants are now. True when the water has risen."""
        self.places = {}        # plants by square of the meadow
        changed = False
        for plant in self.plants:
            self.places.setdefault((int(plant.x // TILE), int(plant.z // TILE)), []).append(plant)
            changed |= self.enliven(plant)
        if changed or self.terrain.canopy is None:
            self.terrain.canopy = Canopy(self.plants)
            self.living = sum(self.life) / len(self.life)       # part of the map
        self.version += 1
        return self.rise()

    def enliven(self, plant):
        """Spread the life of a plant around it. Its reach goes by steps, for the ground to be drawn again only now and then."""
        if plant.kind == "rock":
            return False
        old = max(0., plant.age - DAYS[plant.kind])
        radius = round(2 * (1. + 1.7 * KINDS[plant.kind][1] * plant.size + min(FURTHEST, SPREAD * old))) / 2
        strength = round(10 * smooth(.02, .45, plant.grown)) / 10
        if not self.quicken((plant.x, plant.z), radius, strength):
            return False
        self.touch(*shadow(plant), wider=False)
        return True

    def quicken(self, key, radius, strength):
        """Bring life to the ground around a point, the less the further. False when it was already done."""
        done, (px, pz) = (radius, strength), key
        if self.reached.get(key) == done:
            return False
        self.reached[key] = done
        terrain, size = self.terrain, self.terrain.cell_m
        for j in range(max(0, math.ceil((pz - radius) / size)), min(terrain.cells, int((pz + radius) / size)) + 1):
            for i in range(max(0, math.ceil((px - radius) / size)), min(terrain.cells, int((px + radius) / size)) + 1):
                x, z = i * size, j * size
                life, n = self.given(key, radius, strength, x, z), j * terrain.side + i
                if life > self.life[n]:
                    self.life[n] = life
                    terrain.bare[n] = self.first[n] * (1 - life) - life
        self.touch(px, pz, radius + size)
        return True

    def given(self, key, radius, strength, x, z):
        """Life which a corner gets from what grows at `key`."""
        far = math.dist((x, z), key) / radius * (1 + .35 * self.rough(x / 5, z / 5))
        return strength * (1 - smooth(.45, 1, far))

    def fell(self, plant):
        """Take a plant away. Metres and strength of the life it gave to the ground, which is still there."""
        self.plants.remove(plant)
        self.terrain.canopy = None              # the light comes back
        self.touch(*shadow(plant), wider=False)
        return self.reached.pop((plant.x, plant.z), (2., 0.))

    def renew(self, px, pz, radius):
        """Work out again the life of the ground around a point, once something does not hold it any more."""
        terrain, size = self.terrain, self.terrain.cell_m
        holders = [(key, *held) for key, held in self.reached.items() if held[1] and math.dist(key, (px, pz)) < 1.6 * (held[0] + radius)]
        for j in range(max(0, math.ceil((pz - 1.6 * radius) / size)), min(terrain.cells, int((pz + 1.6 * radius) / size)) + 1):
            for i in range(max(0, math.ceil((px - 1.6 * radius) / size)), min(terrain.cells, int((px + 1.6 * radius) / size)) + 1):
                x, z, life = i * size, j * size, 0.
                for key, reach, strength in holders:
                    if strength > life and abs(x - key[0]) <= reach and abs(z - key[1]) <= reach:
                        life = max(life, self.given(key, reach, strength, x, z))
                n = j * terrain.side + i
                if array("f", (life,))[0] != self.life[n]:
                    self.life[n] = life
                    terrain.bare[n] = self.first[n] * (1 - life) - life
        self.touch(px, pz, 1.6 * radius + size)

    def refresh(self):
        """The ground has come alive without a new plant."""
        self.living = sum(self.life) / len(self.life)
        self.version += 1

    def touch(self, x, z, radius, wider=True):
        """What is drawn around a point is to be made again. The meadow may get `wider`."""
        self.changes += 1
        terrain, last = self.terrain, self.terrain.size_m - .01
        x0, x1, z0, z1 = (min(last, max(0., v)) for v in (x - radius, x + radius, z - radius, z + radius))
        side = CHUNK * terrain.cell_m
        terrain.dirty.update((i, j) for i in range(int(x0 / side), int(x1 / side) + 1) for j in range(int(z0 / side), int(z1 / side) + 1))
        for i in range(int(x0 / TILE), int(x1 / TILE) + 1):
            for j in range(int(z0 / TILE), int(z1 / TILE) + 1):
                if wider or (i, j) in self.tiles:
                    self.tiles[i, j] = self.changes

    def rise(self):
        """The spring runs with the life around the pond. The water never goes down."""
        level = level_for(sum(self.life[n] for n in self.springs) / len(self.springs))
        if level == -math.inf or level < self.terrain.water + .12 and not (level >= here.LEVEL > self.terrain.water):
            return False
        self.terrain.water = level
        self.touch(*here.POND, AROUND)
        return True

    def dig(self, basin):
        """The ground of a basin is bare again, but for what the plants around bring back."""
        terrain, size = self.terrain, self.terrain.cell_m
        for j in range(basin.j - 3, basin.j + 4):
            for i in range(basin.i - 3, basin.i + 4):
                n, away = j * terrain.side + i, size * math.hypot(i - basin.i, j - basin.j)
                self.first[n] = max(self.first[n], .85 * (1 - smooth(3, REACH, away)))
                terrain.bare[n] = self.first[n] * (1 - self.life[n]) - self.life[n]
        self.freshen(basin)

    def bare(self, x, z, radius):
        """The ground is covered with rubble around a point."""
        terrain, size = self.terrain, self.terrain.cell_m
        for j in range(math.ceil((z - radius) / size), int((z + radius) / size) + 1):
            for i in range(math.ceil((x - radius) / size), int((x + radius) / size) + 1):
                n, away = j * terrain.side + i, math.dist((i * size, j * size), (x, z))
                self.first[n] = max(self.first[n], .9 * (1 - smooth(.6 * radius, radius, away)))
                terrain.bare[n] = self.first[n] * (1 - self.life[n]) - self.life[n]
        self.touch(x, z, radius + size)

    def freshen(self, basin):
        """The meadow around a basin is to be made again."""
        for tile in [(i, j) for i, j in self.tiles if math.dist(((i + .5) * TILE, (j + .5) * TILE), (basin.x, basin.z)) < REACH + TILE]:
            self.changes += 1
            self.tiles[tile] = self.changes

    # --- saved games

    def restore(self, plants, seeds, water):
        """The plants of a saved game: [kind, look, x, z, full size, turn, age]."""
        if here.REFUGES:            # those which were there at first are among the saved ones, if they still stand
            self.plants = [plant for plant in self.plants if plant.kind == "rock"]
            self.reached.clear()
            self.life = array("f", bytes(4 * len(self.first)))
            self.terrain.bare[:] = self.first
        for kind, look, x, z, full, turn, age, *wet in plants:
            if kind not in DAYS or not 0 <= look < LOOKS or not self.terrain.cell(x, z):
                raise ValueError("Unknown plant")
            self.plants.append(Plant(kind, look, x, z, full, turn, age, self.terrain.height(x, z), *wet))
        self.seeds = {kind: int(seeds.get(kind, 0)) for kind in here.SEEDS}
        if water is not None:
            self.terrain.water = water
        self.settle()


def flourish(town, days=30., count=380, reach=95.):
    """An old forest around the pond, to look at what a game becomes: for the tests and the probes."""
    nature, rng = town.nature, Random(23)
    for _ in range(40 * count):
        if len(nature.plants) >= count:
            break
        x, z = here.POND[0] + rng.uniform(-reach, reach), here.POND[1] + rng.uniform(-reach, reach)
        away = math.hypot((x - here.POND[0]) / 1.5, z - here.POND[1])
        # towards the camp, in the south-west, a meadow with a few bushes
        open_ = smooth(.1, .8, (-.6 * (x - here.POND[0]) + .8 * (z - here.POND[1])) / (1.2 * away + 1))
        if away > 62 or rng.random() < .90 * open_ and away < 44:
            continue
        kind = rng.choices(tuple(DAYS), (3, 4 if away < 24 else 2, 2.5, 2 if away > 22 else .5, 6))[0]
        cell = town.terrain.cell(x, z)
        if cell and cell not in town.paths.closed and not nature.refusal(kind, x, z):
            nature.plant(kind, x, z, rng, days * rng.uniform(.5, 1.3))
    if nature.settle():
        town.open_ground()
