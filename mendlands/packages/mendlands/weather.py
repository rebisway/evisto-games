"""The showers. The same day of the same map always has the same weather."""
from random import Random

CHANCE = .38            # of a shower in a day
FIRST = 1               # day of the first one, whatever the chance: the player sees what it does
LONG = 120              # minutes of a shower
CAUGHT = 7.             # m³ a basin receives from a shower: what falls in it and runs to it
BARREL = .30            # m³ the barrels of the camp receive
LOST = .55              # m³ which leave a basin in a day, into the air and the ground


def shower(seed, day):
    """Minute of the day when it begins to rain, or None."""
    rng = Random(seed * 613 + day)
    if rng.random() > CHANCE and day != FIRST:
        return None
    return 60 * rng.randint(9, 16)


def raining(seed, minutes):
    start = shower(seed, minutes // 1440)
    return start is not None and start < minutes % 1440 <= start + LONG
