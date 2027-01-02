"""Yellow lattice girder of the travelling crane, its trolley and hook."""
from ...render.geometry import BRASS, IRON
from ..palette import DARK, GOLD

X, LOW, HIGH = 6.95, 4.55, 5.05
YELLOW = "#C99A22"


def crane(b):
    for x in (X - 0.17, X + 0.17):
        for y in (LOW, HIGH):
            b.rod((x, y, 9), (x, y, 29), 0.055, IRON, YELLOW, 8)
        for i in range(40):
            z = 9 + 0.5 * i
            b.rod((x, LOW if i % 2 else HIGH, z), (x, HIGH if i % 2 else LOW, z + 0.5), 0.028, IRON, YELLOW, 6)
    b.chamfered((X - 0.3, LOW - 0.32, 16.5), (X + 0.3, LOW - 0.02, 17.3), IRON, YELLOW, 0.08)
    b.wheel((X, LOW - 0.5, 16.9), (1, 0, 0), 0.2, BRASS, GOLD, 5)
    for z in (16.72, 17.08):
        b.rod((X, LOW - 0.5, z), (X, 3.35, 16.9), 0.018, IRON, DARK, 6)
    b.ball((X, 3.3, 16.9), 0.12, BRASS, GOLD, 10)
    b.ring((X, 3.08, 16.9), (1, 0, 0), 0.13, 0.05, IRON, DARK, 14)
