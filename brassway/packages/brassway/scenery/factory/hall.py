"""Floor, columns, curved roof trusses and back windows of the hall."""
import math

from ...render.geometry import ASHLAR, IRON, PAVING
from ..palette import DARK
from ..windows import arched_window

BAYS = (9., 13., 17., 21., 25., 29.)


def truss(b, z):
    chord = [(6.4 + 5.5 * i / 10, 5.25 + 0.75 * math.sin(math.pi * i / 10), z) for i in range(11)]
    for p, q in zip(chord, chord[1:]):
        b.rod(p, q, 0.075, IRON, DARK, 8)
    b.rod((6.4, 5.2, z), (11.9, 5.2, z), 0.05, IRON, DARK, 8)
    for i in range(1, 10):
        b.rod((chord[i][0], 5.2, z), chord[i], 0.028, IRON, DARK, 6)
        b.rod((chord[i][0], 5.2, z), chord[i + 1 if i < 5 else i - 1], 0.025, IRON, DARK, 6)


def hall(b):
    b.box((6.4, 0.002, 8), (12, 0.012, 30), PAVING, "#857865")
    for z in BAYS:
        b.chamfered((11.75, 0, z - 0.2), (12, 0.5, z + 0.2), ASHLAR, "#8E8270", 0.05)
        b.rod((11.88, 0.5, z), (11.88, 5.3, z), 0.11, IRON, DARK, 12)
        truss(b, z)
        arched_window(b, (11.97, 1.5, z + 2.), (0., 0., 1.), (-1., 0., 0.), 1.5, 3.2, "#8A7B66")
    for i in range(1, 5):                           # purlins
        x = 6.4 + 1.1 * i
        b.rod((x, 5.25 + 0.75 * math.sin(math.pi * i / 5), 8), (x, 5.25 + 0.75 * math.sin(math.pi * i / 5), 30),
              0.04, IRON, DARK, 6)
