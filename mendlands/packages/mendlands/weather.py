"""The weather. The same day of the same map always has the same showers, thunderstorms and dry spells; the sand flies less and less as the land lives again."""
import math
from random import Random

CHANCE = .38            # of a shower in a day
FIRST = 1               # day of the first one, whatever the chance: the player sees what it does
LONG = 120              # minutes of a shower
CAUGHT = 7.             # m³ a basin receives from a shower: what falls in it and runs to it
BARREL = .30            # m³ the barrels of the camp receive
LOST = .55              # m³ which leave a basin in a day, into the air and the ground
THUNDER = .3            # part of the showers which are thunderstorms
HEAVY = 1.8             # times as much water in a thunderstorm
CYCLE, SPELL = 18, 4    # days from a dry spell to the next, and days it lasts
CALM = 9                # days before the first one
THIRST = 2.2            # times as much water lost, and as fast, during a dry spell
SAND = .22              # chance in a day of a sandstorm over a bare desert
SHELTERED = .06         # part of living ground from which the sand does not fly any more
BLOWS = 150             # minutes of a sandstorm
RISES = 20              # minutes it takes to come and to go
QUIET = 3               # days without any at the beginning
SLOW = .6               # part of the work done outside meanwhile
WARNED = 60             # minutes before a sandstorm when the camp sees it come


def dry(seed, day):
    """Whether a day belongs to a dry spell."""
    return day >= CALM and (day + seed) % CYCLE >= CYCLE - SPELL


def shower(seed, day):
    """Minute of the day when it begins to rain, or None."""
    rng = Random(seed * 613 + day)
    if rng.random() > CHANCE and day != FIRST or dry(seed, day):
        return None
    return 60 * rng.randint(9, 16)


def thunder(seed, day):
    """Whether the shower of a day is a thunderstorm."""
    return day != FIRST and shower(seed, day) is not None and Random(seed * 419 + day).random() < THUNDER


def raining(seed, minutes):
    start = shower(seed, minutes // 1440)
    return start is not None and start < minutes % 1440 <= start + LONG


class Weather:
    """What the weather of the day is for the camp. The sandstorm is decided at midnight, from what the land has become."""

    def __init__(self, town):
        self.town = town
        self.sand = None            # minute of the day when a sandstorm begins, or None
        self.news = None

    @property
    def seed(self):
        return self.town.nature.seed

    @property
    def day(self):
        return self.town.minutes // 1440

    @property
    def dry(self):
        return dry(self.seed, self.day)

    @property
    def thunder(self):
        return self.town.rain and thunder(self.seed, self.day)

    @property
    def water(self):
        """How much a minute of rain gives, against a usual shower."""
        return HEAVY if self.thunder else 1.

    @property
    def lost(self):
        """How much faster the water goes."""
        return THIRST if self.dry else 1.

    @property
    def storm(self):
        """Strength of the sandstorm, from 0 to 1."""
        if self.sand is None:
            return 0.
        since = self.town.minutes % 1440 - self.sand
        return max(0., min(1., since / RISES, (BLOWS - since) / RISES))

    @property
    def pace(self):
        """Part of the work which is done outside."""
        return 1 - (1 - SLOW) * self.storm

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        if minutes % 1440 == 0:
            day, rng = minutes // 1440, Random(self.seed * 887 + minutes // 1440)
            chance = SAND * max(0., 1 - self.town.nature.living / SHELTERED) * (1.6 if dry(self.seed, day) else 1.)
            self.sand = 60 * rng.randint(9, 15) if day >= QUIET and rng.random() < chance and shower(self.seed, day) is None else None
            if dry(self.seed, day) and not dry(self.seed, day - 1):
                self.news = "dry_begins", SPELL
        if self.sand is not None and minutes % 1440 == self.sand - WARNED:
            self.news = "sand_comes", 0
        start = shower(self.seed, minutes // 1440)
        if start is not None and minutes % 1440 == start and thunder(self.seed, minutes // 1440):
            self.news = "thunder_comes", 0

    # --- saved games

    def pack(self):
        return self.sand

    def restore(self, saved):
        self.sand = saved
        if saved is not None and not 0 <= saved < 1440 or not math.isfinite(saved or 0):
            raise ValueError("Unknown weather")
