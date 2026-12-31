"""The kitchen gardens: raised beds which are sown, watered and harvested by hand, then sown again with their own seeds."""
from .places import Place
from .pond import moisture
from .watering import DAMP, SHOWER

CROP = "vegetables"
AREA = 50               # m² of a garden
BEDS = -2.5, 2.5        # x of the middle of its beds
YIELD = 8               # kg a bed gives: a garden feeds three people
DAYS = 3.5              # from the seed to the harvest, when the ground is wet
STAGES = 10             # looks of a crop while it grows
SIDE = 3.6              # metres from the middle of the garden to somebody who works there
UNEVEN = .6             # metres between the highest and the lowest corner, at most


class Bed:
    """Is watered like a young plant: the same names tell the same things."""

    def __init__(self, garden, x, age=-1., wet=-1.):
        self.garden = garden
        self.x, self.z = garden.at(x, 0)
        self.stands = garden.at(x, SIDE), garden.at(x, -SIDE), garden.front     # where one works
        self.age = age          # days it has grown, below 0 when nothing is sown
        self.wet = wet          # days before it is dry, below 0 when nobody waters it
        self.busy = False

    @property
    def sown(self):
        return self.age >= 0

    @property
    def ripe(self):
        return self.age >= DAYS

    @property
    def stage(self):
        return int(STAGES * min(1., self.age / DAYS)) if self.sown else -1

    def grow(self, terrain, days):
        """A crop which is dry waits for water."""
        if self.sown and not self.ripe:
            if self.wet > 0 or moisture(terrain, self.x, self.z) >= DAMP:
                self.age = min(DAYS, self.age + days)
            self.wet = max(0., self.wet - days)

    def sow(self):
        self.age, self.wet = 0., SHOWER

    def harvest(self):
        self.age = self.wet = -1.
        self.garden.held[CROP] = self.garden.held.get(CROP, 0) + YIELD


class Garden(Place):
    """Its harvest lies there until it is cooked or stored."""

    def __init__(self, kind, x, z, turn=0., held=(), done=0, beds=()):
        super().__init__(kind, x, z, turn, held, done)
        self.beds = [Bed(self, at, *kept) for at, kept in zip(BEDS, beds or ((),) * len(BEDS), strict=True)]

    def room_for(self, kind):
        return 0 if self.built else super().room_for(kind)

    def uneven(self, terrain):
        heights = [terrain.height(*point) for point in self.corners]
        return max(heights) - min(heights) > UNEVEN
