"""The black water of the landfill: it comes out at the foot of the mountain in two places and runs to the brook, until a ditch
leads it to the basin, where the filter beds clean it. The less is left of the mountain, the less it gives."""
import math

from .groundwork import Ground
from .land import here, pieces

GRAVEL = 6              # kg which line a piece of a ditch
FLOW = 1.1              # m³ each source gives in a day under the whole mountain
WET = 3.                # times as much while it rains
TAINTS = .55            # part of the taint of the basin a day of this water gives, both sources together
CLICK = 9.              # metres around a source where a click finds it


class Ditches(Ground):
    """Their pieces: those of the first one, then those of the second one."""
    name, kind, load = "ditches", "gravel", GRAVEL

    def __init__(self, mountain, lake):
        super().__init__()
        self.mountain, self.lake = mountain, lake
        self.ways = [pieces(way) for way in here.DITCHES]
        self.spots = [(piece, number) for number, way in enumerate(self.ways) for piece in way]
        self.found = set()          # sources the player has seen
        self.dug, self.firm = set(), set()
        self.calm = 0.              # days in a row without any leak
        self.spilled = 0.           # m³ which went to the brook
        self.news = None

    def spot(self, number):
        return self.spots[number][0][:2]

    def tasks(self):
        for number in range(len(self.spots)):
            if number not in self.dug:
                yield "dig_out", number
            elif number not in self.firm:
                yield "spread", number

    def did(self, town, task, number):
        if task == "spread":
            self.firm.add(number)
            if self.holds(way := self.spots[number][1]):
                self.news = "source_held", sum(map(self.holds, range(len(self.ways))))
                self.found.add(way)
        else:
            self.dug.add(number)

    def holds(self, way):
        """Whether a source is led to the basin."""
        return all(number in self.firm for number, (_, other) in enumerate(self.spots) if other == way)

    def find(self, x, z):
        """The player has clicked there."""
        for number, way in enumerate(here.DITCHES):
            if math.dist(way[0], (x, z)) < CLICK and number not in self.found:
                self.found.add(number)
                self.news = "source_found", len(self.found)

    @property
    def held(self):
        """How many sources are."""
        return sum(map(self.holds, range(len(self.ways))))

    @property
    def strength(self):
        """What the mountain still gives, from 0 to 1."""
        return self.mountain.left / here.MOUNTAIN_KG if here.MOUNTAIN_KG else 0.

    def step(self, days, rain):
        """One tick."""
        if not self.ways:
            return
        flow = self.strength * (WET if rain else 1.) * days
        loose = len(self.ways) - self.held
        self.spilled += FLOW * flow * loose
        self.calm = self.calm + days if not loose and self.lake.full else 0.
        if self.lake.full:
            self.lake.taint += TAINTS * flow * self.held / len(self.ways) * (1 - self.lake.taint)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.found), sorted(self.dug), sorted(self.firm), self.calm, self.spilled]

    def restore(self, saved):
        self.ordered, found, dug, firm, self.calm, self.spilled = saved
        self.found, self.dug, self.firm = set(found), set(dug), set(firm)
        if not self.dug | self.firm <= set(range(len(self.spots))) or not self.found <= set(range(len(self.ways))):
            raise ValueError("Unknown ditch")
