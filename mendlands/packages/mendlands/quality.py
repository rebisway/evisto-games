"""Quality of the picture, for computers of every power. The rules of the game never depend on it."""
from dataclasses import dataclass

from .resolution import Resolution


@dataclass(frozen=True)
class Level:
    name: str
    fine: int           # drawn squares along the side of a cell
    parts: int          # of the stones and tufts of the nearest chunks
    octaves: int        # layers of the noise of the materials
    close: bool         # pebbles and bumps of the ground
    reach: float        # metres from the eye where the relief is finer and has objects
    samples: int        # per pixel, for the edges
    plants: float       # how far the plants are fine
    shadow: int = 0     # pixels along the picture of the shadows cast; 0: they are worked out in the relief
    least: float = .7   # the smallest picture worked out when the frames are slow, see resolution.py


LEVELS = (Level("low", 1, 1, 2, False, 150, 1, .3), Level("medium", 2, 4, 4, False, 220, 2, .5),
          Level("high", 3, 10, 5, True, 260, 4, .7), Level("ultra", 4, 25, 6, True, 420, 8, 1.5, 2048, .85),
          Level("extreme", 6, 50, 6, True, 700, 8, 3.5, 4096, .85))
CHOICES = ("auto", *(level.name for level in LEVELS))
SAVE_KEY = "mendlands_quality_choice"    # in ui.data, kept with the presentation; a channel of this name would overwrite it
START = 2                       # first level of the automatic choice
SLOW = 1 / 40                   # seconds of a frame
WINDOW = 60                     # frames watched
EASY = 10                       # windows in a row without a slow frame before a better level is tried


class Quality:
    """The choice of the player. "auto" goes down one level when nearly all the frames of a while are slow,
    and tries a better one when none is for long; a level which was too slow is not tried again."""

    def __init__(self):
        self.choice = "auto"
        self.resolution = Resolution()
        self.restart()

    def restart(self):
        self.automatic, self.best = START, len(LEVELS) - 1
        self.slow = self.seen = self.easy = 0
        self.resolution.restart()

    @property
    def level(self):
        return LEVELS[self.automatic if self.choice == "auto" else CHOICES.index(self.choice) - 1]

    def choose(self, choice):
        """Take a saved or clicked choice; an unknown one means "auto"."""
        choice = choice if choice in CHOICES else "auto"
        if choice != self.choice:
            self.choice = choice
            self.restart()

    def following(self):
        return CHOICES[(CHOICES.index(self.choice) + 1) % len(CHOICES)]

    def watch(self, dt, card=0.):
        """Count a frame of `dt` seconds, which took `card` milliseconds to the graphics card when it is known."""
        self.resolution.watch(dt, self.level.least, card)
        if self.choice != "auto":
            return
        self.seen += 1
        self.slow += dt > SLOW
        if self.seen == WINDOW:
            # a level which was only tried has to be smooth
            if self.automatic and self.slow > (.15 if self.automatic > START else .85) * WINDOW:
                self.automatic -= 1
                self.best, self.easy = self.automatic, 0
            else:
                self.easy = 0 if self.slow else self.easy + 1
                if self.easy == EASY and self.automatic < self.best:
                    self.automatic, self.easy = self.automatic + 1, 0
            self.slow = self.seen = 0
