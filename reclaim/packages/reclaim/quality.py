"""Quality of the picture, for computers of every power. The rules of the game never depend on it."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Level:
    name: str
    fine: int           # drawn squares along the side of a cell
    tries: int          # places of stones and tufts drawn at random in a chunk
    octaves: int        # layers of the noise of the materials
    close: bool         # pebbles and bumps of the ground
    reach: float        # metres around the point looked at where the relief is fine and has objects
    samples: int        # per pixel, for the edges


LEVELS = (Level("low", 1, 60, 2, False, 110, 1), Level("medium", 2, 240, 4, False, 160, 2),
          Level("high", 3, 600, 5, True, 260, 4), Level("ultra", 4, 1500, 6, True, 450, 8))
CHOICES = ("auto", *(level.name for level in LEVELS))
SAVE_KEY = "reclaim_quality_choice"    # in ui.data, kept with the presentation; a channel of this name would overwrite it
START = 2                       # level of the automatic choice, before it goes down
SLOW = 1 / 40                   # seconds of a frame
WINDOW = 60                     # frames watched


class Quality:
    """The choice of the player. "auto" goes down one level when nearly all the frames of a while are slow."""

    def __init__(self):
        self.choice = "auto"
        self.automatic = START
        self.slow = self.seen = 0

    @property
    def level(self):
        return LEVELS[self.automatic if self.choice == "auto" else CHOICES.index(self.choice) - 1]

    def choose(self, choice):
        """Take a saved or clicked choice; an unknown one means "auto"."""
        choice = choice if choice in CHOICES else "auto"
        if choice != self.choice:
            self.choice, self.automatic = choice, START
            self.slow = self.seen = 0

    def following(self):
        return CHOICES[(CHOICES.index(self.choice) + 1) % len(CHOICES)]

    def watch(self, dt):
        if self.choice != "auto" or not self.automatic:
            return
        self.seen += 1
        self.slow += dt > SLOW
        if self.seen == WINDOW:
            self.automatic -= self.slow > .85 * WINDOW
            self.slow = self.seen = 0
