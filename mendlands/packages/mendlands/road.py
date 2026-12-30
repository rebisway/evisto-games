"""The road which links the camp to the country: stones and waste block it, and a stretch of it must be firmed up with gravel."""
import math

from .groundwork import Ground

WAY = (4., 128.), (34., 127.), (66., 124.), (92., 121.), (105.5, 116.5)      # from the edge of the map to the old quarry road
PIECE = 4.              # metres
WIDE = 3.4              # metres
CLEAN = 3.              # metres around the middle of a piece without any waste
RUBBLE = 6              # kg of gravel the stones of a piece give
SOFT = range(9, 19)     # pieces which are too soft for a cart


def points():
    """[(x, z, heading)] of the middle of each piece."""
    found, left = [], PIECE / 2
    for (ax, az), (bx, bz) in zip(WAY, WAY[1:]):
        long = math.dist((ax, az), (bx, bz))
        while left < long:
            found.append((ax + (bx - ax) * left / long, az + (bz - az) * left / long, math.atan2(bx - ax, bz - az)))
            left += PIECE
        left -= long
    return found


PIECES = points()


def near(x, z, margin=0.):
    """Whether a point is on the road, or closer to it than a margin."""
    return any(math.dist((x, z), piece[:2]) < WIDE / 2 + margin + .5 for piece in PIECES)


class Road(Ground):
    name, kind, load = "road", "gravel", 8
    way = WAY

    def __init__(self, items):
        super().__init__()
        self.items = items              # function which gives the waste of the map
        self.cleared, self.firm = set(), set()

    def spot(self, number):
        return PIECES[number][:2]

    def blocked(self, number):
        """Whether some waste still lies there."""
        return any(item.loose and math.dist((item.x, item.z), PIECES[number][:2]) < CLEAN for item in self.items())

    def order(self, town, wanted=True):
        """Ask for the road, and for the waste which lies on it."""
        self.ordered = wanted
        if wanted:
            for a, b in zip(WAY, WAY[1:]):
                town.brush(a, b, CLEAN + 1)

    def tasks(self):
        for number in range(len(PIECES)):
            if number not in self.cleared and number not in self.busy and not self.blocked(number):
                yield "clear", number
        for number in SOFT:
            if number in self.cleared and number not in self.firm:
                yield "spread", number

    def did(self, town, task, number):
        if task == "spread":
            self.firm.add(number)
            return
        self.cleared.add(number)
        x, z, heading = PIECES[number]
        side = (WIDE / 2 + 1.4) * (1 if number % 2 else -1)
        town.drop("gravel", RUBBLE, x + side * math.cos(heading), z - side * math.sin(heading))

    def cells(self, terrain):
        """Cells of the road."""
        return {terrain.cell(x + side * math.cos(heading), z - side * math.sin(heading)) for x, z, heading in PIECES for side in (-1.2, 0, 1.2)}

    @property
    def open(self):
        """Whether a cart can come."""
        return len(self.cleared) == len(PIECES) and self.firm.issuperset(SOFT)

    @property
    def metres(self):
        return PIECE * len(self.cleared)

    @property
    def firm_metres(self):
        return PIECE * len(self.firm)

    # --- saved games

    def pack(self):
        return [self.ordered, sorted(self.cleared), sorted(self.firm)]

    def restore(self, saved):
        self.ordered, cleared, firm = saved
        self.cleared, self.firm = set(cleared), set(firm)
        if not self.cleared <= set(range(len(PIECES))) or not self.firm <= set(SOFT):
            raise ValueError("Unknown road")
