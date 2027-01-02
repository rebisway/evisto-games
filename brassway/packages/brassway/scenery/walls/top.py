"""Cornice, rounded coping and the iron spikes above it."""
from ...render.geometry import ASHLAR, BRICK, IRON
from ..fine import fine
from ..palette import DARK, PALE_STONE


@fine
def teeth(b, facing, length, height):
    """A course of bricks standing out under the coping, and the spikes."""
    for i in range(int(length / 0.28)):
        u = 0.1 + 0.28 * i
        facing.block(b, u, u + 0.14, height - 0.28, height - 0.12, 0., 0.08, BRICK, "#A85C42", 0)
    for i in range(int(length / 0.3)):
        u = 0.1 + 0.3 * i
        b.rod(facing.at(u, height + 0.05, -0.12), facing.at(u, height + 0.38, -0.12), 0.014, IRON, DARK, 4)
        b.lathe(facing.at(u, height + 0.38, -0.12), (0, 1, 0), ((0, 0.028), (0.11, 0.)), IRON, DARK, 4)


def top(b, facing, length, height):
    facing.block(b, 0., length, height - 0.12, height, -0.1, 0.12, ASHLAR, PALE_STONE, 0.035)
    b.rod(facing.at(0., height + 0.03, -0.02), facing.at(length, height + 0.03, -0.02), 0.09, ASHLAR, "#C4B498", 12)
    b.rod(facing.at(0., height + 0.3, -0.12), facing.at(length, height + 0.3, -0.12), 0.014, IRON, DARK, 6)
    teeth(b, facing, length, height)
