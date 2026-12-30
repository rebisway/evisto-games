"""Leave out what the camera cannot see, and draw the rest from the nearest to the furthest.

The graphics card then works out the hidden pixels once instead of several times.
"""

from array import array
import math

ASPECT = 1600.               # width of the screen, in the unit of the height of a view
HUGE = 90.                   # larger meshes (sky, distant relief) come last
BOUNDS = {}                  # handle -> centre and radius of the mesh
GROUPS = {}                  # id of still copies -> (copies, centre, radius, largest scale)


def sphere(xs, ys, zs):
    """Centre and radius of a sphere around points, given by coordinates."""
    low, high = (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))
    return tuple((a+b)/2 for a, b in zip(low, high)), math.dist(low, high)/2


def learn(handle, vertices):
    """Keep the bounds of a mesh, from its vertices of 8 numbers."""
    if isinstance(vertices, array) and len(vertices) >= 8:
        BOUNDS[handle] = sphere(vertices[0::8], vertices[1::8], vertices[2::8])
    else:
        BOUNDS.pop(handle, None)


def group(copies):
    """Bounds of copies which never move."""
    known = GROUPS.get(id(copies))
    if known is None:
        if len(GROUPS) > 3000:
            GROUPS.clear()
        # The copies are kept with their bounds, so that their id is not given to others.
        known = GROUPS[id(copies)] = (copies, *sphere(copies[0::8], copies[1::8], copies[2::8]), max(copies[3::8]))
    return known


def bounds(draw):
    """Centre and radius of a draw in the world, or None when they are not known."""
    if not isinstance(draw, dict):
        return BOUNDS.get(draw)
    if draw.keys() & {"soft", "bodies", "buffer"} or draw.get("mesh") not in BOUNDS:
        return None
    centre, radius = BOUNDS[draw["mesh"]]
    copies = draw.get("transforms")
    if copies is not None:
        if not draw.get("still") or not len(copies):
            return None
        # Each copy may be turned in any way: its mesh stays within this distance of its origin.
        _, middle, spread, largest = group(copies)
        centre, radius = middle, spread+largest*(math.hypot(*centre)+radius)
    scale = abs(draw.get("scale", 1.))
    at = draw.get("at", (0., 0., 0.))
    if draw.get("turn"):
        # Turned around its origin.
        radius += math.hypot(*centre)
        centre = (0., 0., 0.)
    return tuple(a+scale*c for a, c in zip(at, centre)), radius*scale


def seen(draws, eye, target, fov, height):
    """The draws in front of the camera, the nearest first."""
    way = [b-a for a, b in zip(eye, target)]
    length = math.hypot(*way) or 1.
    fx, fy, fz = (value/length for value in way)
    flat = math.hypot(fx, fz)
    if flat < 1e-4:                          # straight up or down: no side to rely on
        rx, rz = 1., 0.
    else:
        rx, rz = fz/flat, -fx/flat
    ux, uy, uz = fy*rz, fz*rx-fx*rz, -fy*rx
    # A little wider than the picture, whose exact shape is decided by the window.
    tall = math.tan(math.radians(fov)/2)*1.08
    wide = tall*max(1., ASPECT/height)
    lean_tall, lean_wide = math.hypot(1., tall), math.hypot(1., wide)
    ex, ey, ez = eye
    kept = []
    for rank, draw in enumerate(draws):
        found = bounds(draw)
        if found is None:
            kept.append((0., rank, draw))
            continue
        (x, y, z), radius = found
        if radius > HUGE:
            kept.append((1000.+radius, rank, draw))
            continue
        x, y, z = x-ex, y-ey, z-ez
        deep = x*fx+y*fy+z*fz
        if (deep < -radius or abs(x*rx+z*rz) > deep*wide+radius*lean_wide
                or abs(x*ux+y*uy+z*uz) > deep*tall+radius*lean_tall):
            continue
        kept.append((math.sqrt(x*x+y*y+z*z), rank, draw))
    kept.sort(key=lambda entry: entry[:2])
    return [{key: value for key, value in draw.items() if key != "still"} if isinstance(draw, dict) and "still" in draw else draw
            for _, _, draw in kept]
