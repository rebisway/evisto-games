"""Places where the resources are kept."""


class Stock:
    """A place which holds kilograms of several resources. The room of what is on its way is kept,
    and so is what somebody comes to take."""

    def __init__(self, capacity, held=()):
        self.capacity, self.held = capacity, dict(held)
        self.awaited, self.promised = {}, {}        # kg of each kind on their way here, and about to leave

    @property
    def total(self):
        return sum(self.held.values())

    @property
    def coming(self):
        return sum(self.awaited.values())

    @property
    def room(self):
        return self.capacity - self.total - self.coming

    def room_for(self, kind):
        return self.room

    def free(self, kind):
        """kg which nobody comes for yet."""
        return self.held.get(kind, 0) - self.promised.get(kind, 0)

    def expect(self, kind, kg):
        if kg > self.room_for(kind):
            raise ValueError("No room left")
        self.awaited[kind] = self.awaited.get(kind, 0) + kg

    def forget(self, kind, kg):
        self.awaited[kind] -= kg

    def receive(self, load):
        """Take in a load which was expected."""
        for kind, kg in load.items():
            self.forget(kind, kg)
            self.held[kind] = self.held.get(kind, 0) + kg

    def promise(self, kind, kg):
        if kg > self.free(kind):
            raise ValueError("Not enough left")
        self.promised[kind] = self.promised.get(kind, 0) + kg

    def keep(self, kind, kg):
        """What was promised is not taken after all."""
        self.promised[kind] -= kg

    def take(self, kind, kg):
        """Give what was promised."""
        self.keep(kind, kg)
        self.held[kind] -= kg
        if not self.held[kind]:
            del self.held[kind]
