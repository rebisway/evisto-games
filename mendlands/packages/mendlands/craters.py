"""The craters of a land which was hurt: the loader fills those the player chooses. What is filled is measured on the relief itself."""
import math

from .land import here


class Craters:
    def __init__(self, terrain):
        self.terrain = terrain
        self.corners = [self.inside(terrain, *crater[:3]) for crater in here.CRATERS]
        self.first = [sum(terrain.corner(*corner) for corner in corners) for corners in self.corners]
        self.known = None, 0.

    @staticmethod
    def inside(terrain, x, z, radius):
        size = terrain.cell_m
        return [(i, j) for j in range(math.ceil((z - radius) / size), int((z + radius) / size) + 1) for i in range(math.ceil((x - radius) / size), int((x + radius) / size) + 1)
                if math.dist((i * size, j * size), (x, z)) < radius]

    def near(self, x, z):
        """The number of the crater at a point, or None."""
        return next((n for n, (a, b, radius, _) in enumerate(here.CRATERS) if math.dist((x, z), (a, b)) < radius), None)

    @property
    def filled(self):
        """m³ which were brought into all of them."""
        if self.known[0] != self.terrain.version:
            area = self.terrain.cell_m ** 2
            self.known = self.terrain.version, sum(max(0., area * (sum(self.terrain.corner(*corner) for corner in corners) - first)) for corners, first in zip(self.corners, self.first))
        return self.known[1]
