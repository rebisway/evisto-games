"""The path of memory: gravel laid around the place which is kept as it was, for people to walk there and to go no further."""
from .groundwork import Ground
from .land import PIECE, here, pieces


class Trail(Ground):
    name, kind, load = "trail", "gravel", 6

    def __init__(self):
        super().__init__()
        self.spots = pieces(here.TRAIL_WAY) if here.TRAIL_WAY else []
        self.laid = set()

    def spot(self, number):
        return self.spots[number][:2]

    def tasks(self):
        for number in range(len(self.spots)):
            if number not in self.laid:
                yield "spread", number

    def did(self, town, task, number):
        self.laid.add(number)

    @property
    def metres(self):
        return PIECE * len(self.laid)

    def pack(self):
        return [self.ordered, sorted(self.laid)]

    def restore(self, saved):
        self.ordered, laid = saved
        self.laid = set(laid)
        if not self.laid <= set(range(len(self.spots))):
            raise ValueError("Unknown trail")
