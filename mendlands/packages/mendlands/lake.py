"""The lake of the hollow, whose outlet is buried in the quarry and a stream in the open elsewhere. Its spring is cleared, its banks are planted and its outlet is laid; the water comes back muddy,
settles, is cleaned by filter beds, and tells how good it is by a number from 0 to 1."""
import math

from .groundwork import Ground
from .land import here
from .pond import DEEP, REACH, WIDE, shore
from .terrain import noise, smooth

HOLDS = .9                  # metres under its full level which the spring fills the hollow to while the banks are bare: held, they keep all of it
ENOUGH = 400.               # m² of banks held for this
RISE = .12                  # metres it rises at once
EVERY = 6 * 60              # minutes from one rise to the next
SOURCE = 4                  # pieces of rubble over the spring
BANKS = 24                  # pieces of the shore
BAND = 5.                   # metres of the bank which are to be held
STAND = .35                 # metres above the full water where one plants
HELD = .28                  # life of the ground from which roots hold it
CAN, GROWS = 4.2, 4.        # metres a planted piece spreads to, and days it takes
MULCH = 2                   # kg brought to a piece of the shore
# parts of the quality: clear water, clean water, air
CLEAR, CLEAN, AIR = .45, .30, .25
MUD, TAINT = .95, .70       # of the first water
FLOWING, STILL = 1., .30    # air in a water which is renewed, and in one which is not
GOOD, BEST = .65, .75       # quality for the lake to be one, and for the end of the campaign
WASH = .055                 # mud the bare banks give in a day
STORM = 36                  # times as much while it rains
SETTLE = .08, .13           # part of the mud which sinks in a day, and what held banks add
DILUTE = .03, .06           # part of the taint which goes in a day, and what a renewed water adds
BED_TAINT, BED_MUD = .16, .06       # the same for each filter bed
BEDS = 3                    # filter beds which count
NEAR = 14.                  # metres from the shore to a filter bed
RUNS, FAR = 2., 600.         # metres the water of an open stream goes on in a tick when it is let out, and where it is surely off the map
FISH = .65                  # quality the fish need


class Lake(Ground):
    """Its pieces: those of the spring, then of the outlet, then of the shore."""
    name = "lake"

    def __init__(self, terrain, nature, yard):
        super().__init__()
        self.terrain, self.nature, self.yard = terrain, nature, yard
        self.opened, self.dug, self.firm = set(), set(), set()     # pieces of the spring which are cleared, of the outlet
        self.planted = {}               # days since each piece of the shore was planted, then each one of the stream
        self.mud, self.taint, self.air = MUD, TAINT, STILL
        self.good = self.best = 0.      # days in a row with a good and with a very good water
        self.ran = 0.                   # metres the water has gone down the open stream
        self.news = None
        rough = noise(nature.seed + 1)
        self.spots = [(here.SPRING[0] + 1.7 * math.sin(a), here.SPRING[1] + 1.7 * math.cos(a)) for a in (.8, 2.4, 3.9, 5.5)]
        self.spots += [(x, z) for x, z, _ in here.OUTLET] + [self.footing(n * math.tau / BANKS) for n in range(BANKS)]
        size, band = terrain.cell_m, []
        for j in range(int((here.POND[1] - 40) / size), int((here.POND[1] + 40) / size)):
            for i in range(int((here.POND[0] - 45) / size), int((here.POND[0] + 45) / size)):
                if 0 <= shore(i * size, j * size, rough) < BAND:
                    band.append(j * terrain.side + i)
        self.band = band                # corners of the banks

    def footing(self, turn):
        """The same where somebody can stand: the mouth of an open stream is too steep."""
        places = [self.bank(turn + aside) for aside in ((0., .12, -.12, .24, -.24) if here.BROOK else (0.,))]
        return next((place for place in places if self.terrain.slope(self.terrain.cell(*place)) < .5), places[0])

    def bank(self, turn):
        """The point of the shore in a direction from the middle, a little above the full water."""
        for step in range(400):
            away = 40 - .1 * step
            x, z = here.POND[0] + away * math.sin(turn), here.POND[1] + away * math.cos(turn)
            if self.terrain.height(x, z) < here.LEVEL + STAND:
                break
        return x, z

    # --- work

    def spot(self, number):
        return self.spots[number]

    @property
    def undone(self):
        """Where somebody still has to come and work: nothing may stand there."""
        return [self.spots[number] for _, number in self.tasks()]

    def brings(self, number):
        return ("organic_waste", MULCH) if number >= SOURCE + len(here.OUTLET) else here.STREAM_HELD

    def tasks(self):
        for number in range(SOURCE):
            if number not in self.opened:
                yield "clear", number
        for n in range(len(here.OUTLET)):
            if n not in self.dug:
                yield "dig_out", SOURCE + n
        for n in range(len(here.OUTLET)):
            if n in self.dug and n not in self.firm:
                yield "spread", SOURCE + n
        for n in range(BANKS):
            if n not in self.planted:
                yield "spread", SOURCE + len(here.OUTLET) + n

    def did(self, town, task, number):
        n = number - SOURCE
        if number < SOURCE:
            self.opened.add(number)
            if self.runs:
                self.news = "spring_runs"
        elif n >= len(here.OUTLET):
            self.planted[n - len(here.OUTLET)] = 0.
        elif task == "spread":
            self.firm.add(n)
            if here.BROOK:
                self.planted[BANKS + n] = 0.
            if self.linked:
                self.news = "lake_linked"
        else:
            self.dug.add(n)

    # --- water

    @property
    def runs(self):
        """Whether the spring is free."""
        return len(self.opened) == SOURCE

    @property
    def linked(self):
        """Whether the water goes from the spring to the lake, then out of it."""
        return self.runs and len(self.firm) == len(here.OUTLET)

    @property
    def sided(self):
        """Part of the stream whose banks are held, as far as what grows there goes."""
        return sum(min(1., age / GROWS) for n, age in self.planted.items() if n >= BANKS) / len(here.OUTLET)

    @property
    def full(self):
        return self.terrain.water > -math.inf

    @property
    def held(self):
        """m² of the banks which are held by roots."""
        return self.terrain.cell_m ** 2 * sum(self.nature.life[n] >= HELD for n in self.band)

    @property
    def quality(self):
        """From 0 to 1, 0 without water."""
        return CLEAR * (1 - self.mud) + CLEAN * (1 - self.taint) + AIR * self.air if self.full else 0.

    @property
    def beds(self):
        """Filter beds which clean the water."""
        return min(BEDS, sum(place.built and place.kind == "filter_bed" for place in self.yard.places))

    def near(self, x, z):
        """Whether a filter bed can take its water from there."""
        return min(math.dist((x, z), spot) for spot in self.spots[SOURCE + len(here.OUTLET):]) < NEAR

    @property
    def fish(self):
        """How many fish can live here."""
        deep = self.terrain.water - (here.LEVEL - DEEP) if self.full else 0.
        return int(24 * smooth(FISH - .1, .95, self.quality) * min(1., deep / DEEP)) if self.linked and self.quality >= FISH else 0

    def step(self, minutes, days, rain):
        """One tick, which ends at this minute, `rain` being how heavy it is. True when the water has risen."""
        grew = False
        self.terrain.flowing = bool(here.BROOK) and self.linked and self.full
        if self.terrain.flowing:
            self.ran = min(FAR, self.ran + RUNS)
        for n, age in self.planted.items():
            if age < GROWS:
                self.planted[n] = age + days
                if int(8 * age / GROWS) != int(8 * (age + days) / GROWS):
                    self.quicken(n)
                    grew = True
                    self.changes += 1
        if grew:
            self.nature.refresh()
        rose = self.rise() if self.runs and minutes % EVERY == 0 else False
        if not self.full:
            return rose
        kept = min(1., self.held / (self.terrain.cell_m ** 2 * len(self.band)))
        if here.BROOK:              # half of the mud comes with the stream and from the slopes
            kept = .5 * kept + .5 * self.sided
        beds, linked = self.beds, self.linked
        self.mud += days * ((1 - kept) * WASH * (STORM * rain if rain else 1) - self.mud * (SETTLE[0] + SETTLE[1] * kept + BED_MUD * beds))
        self.taint -= days * self.taint * (DILUTE[0] + DILUTE[1] * linked + BED_TAINT * beds)
        self.air += days * .5 * ((FLOWING if linked else STILL) - self.air)
        self.mud = min(1., max(0., self.mud))
        before = self.good
        self.good = self.good + days if self.quality >= GOOD else 0.
        self.best = self.best + days if self.quality >= BEST else 0.
        if self.good and not before:
            self.news = "lake_clear"
        return rose

    def rise(self):
        """The spring fills the bottom of the hollow, whatever grows around."""
        terrain = self.terrain
        level = max(here.LEVEL - DEEP + .3, terrain.water + RISE)
        if level > here.LEVEL - HOLDS + HOLDS * min(1., self.held / ENOUGH):
            return False
        terrain.water = level
        self.nature.touch(*here.POND, REACH / 3)
        return True

    def planted_at(self, n):
        """Middle of a planted piece, of the shore or of the stream."""
        return self.spots[SOURCE + len(here.OUTLET) + n if n < BANKS else SOURCE + n - BANKS]

    def quicken(self, n):
        """The roots of a planted piece bring its ground back to life."""
        self.nature.quicken(self.planted_at(n), CAN, round(8 * min(1., self.planted[n] / GROWS)) / 8)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.opened), sorted(self.dug), sorted(self.firm), sorted(self.planted.items()),
                self.mud, self.taint, self.air, self.good, self.best, self.ran]

    def restore(self, saved):
        self.ordered, opened, dug, firm, planted, self.mud, self.taint, self.air, self.good, self.best, *ran = saved
        self.opened, self.dug, self.firm, self.planted = set(opened), set(dug), set(firm), dict(planted)
        if not self.opened <= set(range(SOURCE)) or not self.dug | self.firm <= set(range(len(here.OUTLET))) or not self.planted.keys() <= set(range(BANKS + len(here.OUTLET) * bool(here.BROOK))):
            raise ValueError("Unknown lake")
        for n in self.planted:
            self.quicken(n)
        self.nature.refresh()
        self.terrain.flowing = bool(here.BROOK) and self.linked and self.full
        self.ran = ran[0] if ran else FAR * self.terrain.flowing         # older games did not keep it

    def grow_old(self):
        """A game saved before the lake had works: its water was clear."""
        if self.full:
            self.mud, self.taint, self.air, self.opened = .15, .2, .8, set(range(SOURCE))
