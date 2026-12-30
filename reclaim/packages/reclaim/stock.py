"""Places where the resources are kept."""


class Stock:
    """A place which holds kilograms of several resources. The room of what is on its way is kept."""

    def __init__(self, capacity, held=()):
        self.capacity, self.held, self.coming = capacity, dict(held), 0

    @property
    def total(self):
        return sum(self.held.values())

    @property
    def room(self):
        return self.capacity - self.total - self.coming

    def expect(self, kg):
        if kg > self.room:
            raise ValueError("No room left")
        self.coming += kg

    def forget(self, kg):
        self.coming -= kg

    def receive(self, load):
        """Take in a load which was expected."""
        for kind, kg in load.items():
            self.forget(kg)
            self.held[kind] = self.held.get(kind, 0) + kg
