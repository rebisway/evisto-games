"""What the inhabitants do first: the player puts five families of work in order. Water and meals for the day itself always come before."""
FAMILIES = "water", "food", "sites", "road", "waste"       # in the order of a new game


class Priorities:
    kind = "priorities"         # name of their window, see Game.windows

    def __init__(self):
        self.order = list(FAMILIES)

    def order_for(self, number):
        """The order somebody follows: one person in three begins with the end of the list, after its first two families, for nothing to be forgotten."""
        if number % 3 < 2:
            return self.order
        return self.order[:2] + self.order[:1:-1]

    def move(self, name, by):
        """Put a family `by` places further down. Whether it moved."""
        here = self.order.index(name)
        there = min(len(self.order) - 1, max(0, here + by))
        self.order.insert(there, self.order.pop(here))
        return there != here

    def restore(self, saved):
        if sorted(saved) != sorted(FAMILIES):
            raise ValueError("Unknown work")
        self.order = list(saved)
