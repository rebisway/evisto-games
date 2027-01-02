"""The earth washer: with energy, it turns soiled earth into gravel which can be used again, and keeps what it took out of it."""
from .places import Place

TAKES = 400             # kg of soiled earth in it
AN_HOUR = 50.           # kg it washes
POWER = 4.              # kW
LOT, GRAVEL, LEFT = 10, 8, 2        # kg of soiled earth, and what it becomes


class Washer(Place):
    def __init__(self, kind, x, z, turn=0., held=(), done=0, part=0.):
        super().__init__(kind, x, z, turn, held, done)
        self.part = part        # kg which are washed and do not make a lot yet
        self.running = False

    def room_for(self, kind):
        if not self.built:
            return super().room_for(kind)
        return max(0, min(self.room, TAKES - self.held.get(kind, 0) - self.awaited.get(kind, 0))) if kind == "soiled_earth" else 0

    def available(self, kind):
        return super().available(kind) if kind != "soiled_earth" or not self.built else 0

    def step(self, town, hours):
        """One tick."""
        self.running = self.built and self.free("soiled_earth") >= LOT and town.energy.stock >= POWER * hours
        if not self.running:
            return
        town.energy.use(POWER * hours)
        self.part += AN_HOUR * hours
        if self.part >= LOT:
            self.part -= LOT
            self.promise("soiled_earth", LOT)
            self.take("soiled_earth", LOT)
            self.held["gravel"] = self.held.get("gravel", 0) + GRAVEL
            self.held["inert_residue"] = self.held.get("inert_residue", 0) + LEFT
            town.records["washed"] += LOT
            town.records["treated"] += LOT
