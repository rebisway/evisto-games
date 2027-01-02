"""The rock which is left bare on purpose: a circle the player chooses on the walls of the quarry. Nothing is planted, built nor dug there,
and no seed comes up. Its rock counts as long as no living ground covers it."""
import math

from .nature import LIVING

RADIUS = 20.            # metres
ROCKY = .6              # slope from which the ground is bare rock, see nature.STEEP
ENOUGH = 300            # m² of rock worth protecting


class Reserve:
    def __init__(self, town):
        self.town = town
        self.at = None              # (x, z) of its middle, None before one is chosen
        self.known = None, 0.       # what the area was measured for, and m²

    def holds(self, x, z, margin=0.):
        return self.at is not None and math.dist(self.at, (x, z)) < RADIUS + margin

    def rock(self, at):
        """m² of bare rock around a point."""
        terrain, life = self.town.terrain, self.town.nature.life
        size, (x, z), found = terrain.cell_m, at, 0
        for j in range(max(0, int((z - RADIUS) / size)), min(terrain.cells, int((z + RADIUS) / size) + 1)):
            for i in range(max(0, int((x - RADIUS) / size)), min(terrain.cells, int((x + RADIUS) / size) + 1)):
                if math.dist(((i + .5) * size, (j + .5) * size), at) < RADIUS and terrain.slope((i, j)) > ROCKY and life[j * terrain.side + i] < LIVING:
                    found += 1
        return found * size * size

    @property
    def area(self):
        """m² of bare rock which are protected now."""
        state = self.at, self.town.nature.version, self.town.terrain.version
        if self.known[0] != state:
            self.known = state, self.rock(self.at) if self.at else 0.
        return self.known[1]

    def refusal(self, x, z):
        """Why it cannot be there, or None."""
        if not self.town.terrain.cell(x, z):
            return "outside"
        return None if self.rock((x, z)) >= ENOUGH else "little_rock"

    def choose(self, at):
        """Protect the rock around a point instead of what was, or nothing any more with None. Why it cannot be, or None."""
        if at and (refused := self.refusal(*at)):
            return refused
        self.at = at and tuple(at)
        return None

    def cells(self):
        """Those where no seed comes up."""
        if not self.at:
            return frozenset()
        size, (x, z) = self.town.terrain.cell_m, self.at
        reach = int(RADIUS / size) + 1
        i, j = int(x / size), int(z / size)
        return frozenset((a, b) for a in range(i - reach, i + reach + 1) for b in range(j - reach, j + reach + 1) if self.holds((a + .5) * size, (b + .5) * size))

    # --- saved games

    def pack(self):
        return self.at

    def restore(self, saved):
        self.at = tuple(map(float, saved)) if saved else None
        if self.at and not self.town.terrain.cell(*self.at):
            raise ValueError("Unknown reserve")
