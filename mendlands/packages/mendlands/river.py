"""The flow of an open stream: its spring weakens in a dry spell and swells with the rain, the fields take their share, the mills and the
wheels live on it. On the land of the seeds, its old sluices are studied first, and a limit can keep enough water for what lives downstream."""
from .groundwork import Ground
from .land import here

USUAL = 60.             # l/s of the spring
RAINY = 1.5             # times as much after a shower
DRIED, HELD = .45, .30  # part of it left in a dry spell, and what banks full of roots keep besides
FOLLOWS = .7            # days it takes to change
TAKES = 5.              # l/s of a field which is watered
TARGET = 30.            # l/s for what lives downstream
SPARED = .5             # part of the wild plants which must be left for a dry spell to count


class River(Ground):
    name = "river"

    def __init__(self, lake):
        super().__init__()
        self.lake = lake
        self.known = set()          # sluices which were studied
        self.flow = USUAL           # l/s of the spring
        self.taken = 0.             # l/s the fields take now
        self.limited = False        # the fields stop before the stream gets too low
        self.steady = 0.            # days in a row with enough water downstream
        self.tested = 0.            # days of dry weather lived with both limits

    # --- work on the old sluices

    def spot(self, number):
        return here.GAUGES[number]

    def tasks(self):
        for number in range(len(here.GAUGES)):
            if number not in self.known:
                yield "survey", number

    def did(self, town, task, number):
        self.known.add(number)

    # --- water

    @property
    def runs(self):
        return self.lake.linked and self.lake.full and bool(here.BROOK)

    @property
    def share(self):
        """The flow against the usual one: 0 for a bed which is dry."""
        return self.flow / USUAL if self.runs else 0.

    @property
    def left(self):
        """l/s which go on downstream."""
        return self.flow - self.taken if self.runs else 0.

    def gives(self):
        """Whether one more field can be watered now. What it takes is then counted."""
        if not self.runs or self.left - TAKES < (TARGET if self.limited else 0.):
            return False
        self.taken += TAKES
        return True

    def step(self, town, days):
        """One tick, before the fields take their water."""
        if not here.BROOK:
            return
        if self.runs:
            self.steady = self.steady + days if self.left >= TARGET else 0.
            if town.weather.dry and self.limited and town.stands.limited and self.left >= TARGET and town.stands.least >= SPARED:
                self.tested += days
        else:
            self.steady = 0.
        aim = USUAL * (RAINY if town.rain else min(1., DRIED + HELD * self.lake.sided) if town.weather.dry else 1.)
        self.flow += (aim - self.flow) * min(1., days / FOLLOWS * (4 if town.rain else 1))
        self.taken = 0.

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.known), self.flow, self.taken, self.limited, self.steady, self.tested]

    def restore(self, saved):
        self.ordered, known, self.flow, self.taken, self.limited, self.steady, self.tested = saved
        self.known = set(known)
        if not self.known <= set(range(len(here.GAUGES))) or not 0 <= self.flow <= 2 * USUAL:
            raise ValueError("Unknown river")
