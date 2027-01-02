"""Two places for what the sorting leaves: the composter, where organic waste becomes compost, and the vault, which keeps what is dangerous."""
from .places import Place

TAKES = 150             # kg of organic waste in a composter
A_DAY = 45.             # kg of it which rot in a day
LOT, GIVES = 10, 6      # kg of organic waste, and of the compost it becomes: the rest goes up as steam
VAULTED = "soiled_earth", "inert_residue"       # what the vault keeps
KEPT = 30               # kg of organic waste which are left to the other works


class Composter(Place):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, ripe=0.):
        super().__init__(kind, x, z, turn, held, done)
        self.ripe = ripe        # kg which have rotted and do not make a lot yet

    def room_for(self, kind):
        if not self.built:
            return super().room_for(kind)
        return min(self.room, TAKES - self.held.get(kind, 0) - self.awaited.get(kind, 0)) if kind == "organic_waste" else 0

    def available(self, kind):
        return super().available(kind) if kind == "compost" or not self.built else 0

    def step(self, town, days):
        """One tick."""
        if not self.built or self.free("organic_waste") < LOT:
            return
        self.ripe += A_DAY * days
        if self.ripe >= LOT:
            self.ripe -= LOT
            self.promise("organic_waste", LOT)
            self.take("organic_waste", LOT)
            self.held["compost"] = self.held.get("compost", 0) + GIVES
            town.records["compost"] += GIVES


class Vault(Place):
    def room_for(self, kind):
        return super().room_for(kind) if not self.built or kind in VAULTED else 0

    def available(self, kind):
        """Nothing leaves it."""
        return 0


def secured(town):
    """Percent of the dangerous leftovers which are in a vault or went to be treated."""
    safe = town.records["treated"] + sum(sum(place.held.get(kind, 0) for kind in VAULTED) for place in town.yard.places if place.kind == "vault")
    loose = sum(item.kg for item in town.items if item.loose and item.kind in VAULTED) + sum(sum(place.held.get(kind, 0) for kind in VAULTED) for place in town.yard.places if place.kind != "vault")
    return 100 * safe / max(LEAST, safe + loose)


LEAST = 200             # kg of leftovers under which the part of them which is safe does not mean much
