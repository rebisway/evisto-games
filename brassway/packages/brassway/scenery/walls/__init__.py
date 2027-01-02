"""The boundary walls seen from close by: stone plinth, pilasters, blind arches and coping."""
from ...sim.level import LANDING
from ..facing import Facing
from .bay import bay
from .pier import pier
from .top import top

# (foot of one end, along, out towards the district, length, height)
RUNS = (((-12., 0., -5.), (0., 1.), (1., 0.), 11., 6.),
        ((-12., 0., 24.), (0., 1.), (1., 0.), 16., 6.),
        ((12., 0., -5.), (0., 1.), (-1., 0.), 12.6, 6.),
        ((12., 0., 30.4), (0., 1.), (-1., 0.), 9.6, 6.),
        ((-12., 0., -5.), (1., 0.), (0., 1.), 24., 3.),
        ((-7., LANDING, 40.), (1., 0.), (0., -1.), 19., 7. - LANDING))
BAY = 3.2


def walls(b):
    for origin, along, out, length, height in RUNS:
        facing = Facing(origin, along, out)
        count = max(1, round(length / BAY))
        wide = length / count
        for i in range(count):
            bay(b, facing, i * wide, wide, height)
        for i in range(count + 1):
            pier(b, facing, min(length - 0.25, max(0.25, i * wide)), height)
        top(b, facing, length, height)
