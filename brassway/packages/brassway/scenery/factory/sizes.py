"""Places shared by the parts of the factory, in metres."""
import math

FRONT = 6.0                         # x of the facade, which looks towards -x
MIDDLE, HALF = 17.0, 3.0            # of the doorway, along z
SPRING, RISE = 3.8, 1.9             # of the great arch
EAVES = 6.3
AXIS = (8.9, 3.3, 12.4)             # nose of the airship, which lies along +z
LENGTH, RADIUS = 10.4, 1.5


def arch_point(angle, grow=0.):
    """(z, y) on the curve of the arch, `grow` metres outside it; angle from 0 to pi."""
    return MIDDLE - (HALF + grow) * math.cos(angle), SPRING + (RISE + grow) * math.sin(angle)
