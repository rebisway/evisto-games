"""Pilasters, plinth and cornice of the front wall."""
from ...render.geometry import ASHLAR
from ..palette import PALE_STONE
from .sizes import EAVES, FRONT

PILASTERS = (8.1, 10.9, 23.4, 26.6, 29.75)


def pilaster(b, z, top):
    b.chamfered((FRONT - 0.24, 0, z - 0.32), (FRONT, 0.6, z + 0.32), ASHLAR, "#8E8270", 0.06)
    b.chamfered((FRONT - 0.17, 0.6, z - 0.23), (FRONT, top, z + 0.23), ASHLAR, PALE_STONE, 0.06)
    for y, out in ((top - 0.45, 0.22), (top, 0.28)):
        b.chamfered((FRONT - out, y, z - out - 0.06), (FRONT, y + 0.18, z + out + 0.06), ASHLAR, "#C4B498", 0.05)


def facade(b):
    for z in PILASTERS:
        pilaster(b, z, EAVES)
    for z in (13.55, 20.45):                        # jambs of the doorway
        pilaster(b, z, 3.7)
    for z0, z1 in ((7.6, 13.2), (20.8, 30.4)):
        b.chamfered((FRONT - 0.12, 0, z0), (FRONT, 0.5, z1), ASHLAR, "#877B6A", 0.04)
        b.chamfered((FRONT - 0.2, EAVES - 0.35, z0), (FRONT + 0.05, EAVES - 0.1, z1), ASHLAR, PALE_STONE, 0.06)
        for i in range(int((z1 - z0) / 0.36)):      # dentils under the cornice
            z = z0 + 0.12 + 0.36 * i
            b.chamfered((FRONT - 0.13, EAVES - 0.52, z), (FRONT, EAVES - 0.35, z + 0.17), ASHLAR, "#C4B498", 0.03)
