"""Circuit of rails around the mechanical world: its curve, and the places along it."""

from array import array
from functools import lru_cache
import math

STEP = 4.                    # blocks between two places of the circuit
# Control points, clockwise. The curve passes beside each site, on the side of the heart.
POINTS = ((153,160), (166,146), (200,142), (244,152), (325,191), (386,196), (449,178), (506,214), (536,285), (512,338), (499,388), (474,446),
          (415,491), (336,522), (256,518), (196,478), (171,410), (188,330), (215,274), (219,236), (196,198), (164,178))
GAUGE = 1.05                 # half width between the rails


def spline(a, b, c, d, t):
    """Point of a smooth curve between b and c."""
    return tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t*t*t) for p, q, r, s in zip(a, b, c, d))


def sampled():
    """Places at an even distance along the closed curve."""
    count, fine = len(POINTS), []
    for index in range(count):
        four = [POINTS[(index+shift) % count] for shift in (-1, 0, 1, 2)]
        fine.extend(spline(*four, step/40) for step in range(40))
    lengths = [0.]
    for a, b in zip(fine, fine[1:]+fine[:1]):
        lengths.append(lengths[-1]+math.dist(a, b))
    pieces = round(lengths[-1]/STEP)
    result, index = [], 0
    for piece in range(pieces):
        goal = lengths[-1]*piece/pieces
        while lengths[index+1] < goal:
            index += 1
        share = (goal-lengths[index])/(lengths[index+1]-lengths[index])
        a, b = fine[index], fine[(index+1) % len(fine)]
        result.append((a[0]+(b[0]-a[0])*share, a[1]+(b[1]-a[1])*share))
    return result, lengths[-1]


PLACES, LENGTH = sampled()


def pose(s):
    """Place and heading at a distance along the circuit."""
    share = (s % LENGTH)/LENGTH*len(PLACES)
    index = int(share) % len(PLACES)
    a, b = PLACES[index], PLACES[(index+1) % len(PLACES)]
    share -= int(share)
    return a[0]+(b[0]-a[0])*share, a[1]+(b[1]-a[1])*share, math.atan2(b[0]-a[0], b[1]-a[1])


def closest(x, z):
    """Distance along the circuit of its point closest to a place."""
    index = min(range(len(PLACES)), key=lambda index: math.dist(PLACES[index], (x, z)))
    return LENGTH*index/len(PLACES)


def apart(a, b):
    """Distance between two places of the circuit."""
    away = abs(a-b) % LENGTH
    return min(away, LENGTH-away)


@lru_cache(maxsize=None)
def cells():
    """Distance to the rails of the cells beside them."""
    found = {}
    for (ax, az), (bx, bz) in zip(PLACES, PLACES[1:]+PLACES[:1]):
        dx, dz = bx-ax, bz-az
        for x in range(math.floor(min(ax, bx))-7, math.ceil(max(ax, bx))+8):
            for z in range(math.floor(min(az, bz))-7, math.ceil(max(az, bz))+8):
                t = max(0., min(1., ((x+.5-ax)*dx+(z+.5-az)*dz)/(dx*dx+dz*dz)))
                away = math.hypot(x+.5-ax-t*dx, z+.5-az-t*dz)
                if away < found.get((x, z), 7.):
                    found[x, z] = away
    return found


def rail_distance(x, z):
    return cells().get((x, z), 7.)


GROUP = 12                   # pieces of rail drawn together


@lru_cache(maxsize=None)
def groups():
    """Copies of the pieces of rail, by groups: (origin, copies)."""
    result = []
    for start in range(0, len(PLACES), GROUP):
        x0, z0 = PLACES[start]
        copies = array("f")
        for index in range(start, min(len(PLACES), start+GROUP)):
            x, z, yaw = pose(LENGTH*(index+.5)/len(PLACES))
            copies.extend((x-x0, 0., z-z0, 1., 0., math.sin(yaw/2), 0., math.cos(yaw/2)))
        result.append(((x0, z0), copies))
    return result
