"""Gallery above the shaft, its brass railing, and the footbridge to the factory.

Both stay south of the platform (z < 28) and the footbridge clears the head of somebody on the stairs.
"""
from ...render.geometry import BRASS, IRON, PLANKS
from ..palette import BLUE, DARK, DARK_WOOD, GOLD
from .sizes import DECK, SIDE

NEAR, FAR = 27.55, 27.95        # depth of the gallery and of the footbridge
END = 5.95                      # wall of the factory


def railing(b, x0, x1, z, low):
    for y, thick in ((low + 1.05, 0.08), (low + 0.6, 0.04), (low + 0.12, 0.04)):
        b.rod((x0, y, z), (x1, y, z), thick / 2, BRASS, GOLD, 8)
    count = max(1, round((x1 - x0) / 0.22))
    for i in range(count + 1):
        x = x0 + (x1 - x0) * i / count
        post = i % 5 == 0
        b.rod((x, low, z), (x, low + 1.08, z), 0.035 if post else 0.016, BRASS, GOLD, 8 if post else 6)
        if post:
            b.ball((x, low + 1.14, z), 0.055, BRASS, GOLD, 8)


def bracket(b, x, out):
    """Curved iron support under the deck, leaning out from a column or the wall."""
    b.path([(x, DECK - 1.15, FAR), (x + out * 0.08, DECK - 0.7, FAR), (x + out * 0.3, DECK - 0.4, FAR),
            (x + out * 0.75, DECK - 0.28, FAR)], 0.08, IRON, BLUE)
    b.ring((x + out * 0.25, DECK - 0.58, FAR), (0, 0, 1), 0.13, 0.035, IRON, BLUE, 12)


def gallery(b):
    for x0, x1 in ((-SIDE - 0.35, SIDE + 0.35), (SIDE + 0.35, END)):
        b.box((x0, DECK - 0.12, NEAR), (x1, DECK, FAR), PLANKS, DARK_WOOD)
        b.chamfered((x0, DECK - 0.38, NEAR - 0.04), (x1, DECK - 0.12, NEAR + 0.08), IRON, DARK, 0.04)
        b.box((x0, DECK - 0.2, NEAR - 0.07), (x1, DECK - 0.16, NEAR - 0.03), BRASS, GOLD)
        railing(b, x0, x1, NEAR, DECK)
    for x, out in ((-SIDE + 0.23, 1), (SIDE - 0.23, -1), (SIDE + 0.23, 1), (END, -1)):
        bracket(b, x, out)
