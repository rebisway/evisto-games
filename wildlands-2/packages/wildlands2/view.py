"""Leave out what the camera cannot see, and draw the rest from the nearest to the furthest.

The graphics card then works out the hidden pixels once instead of several times.
"""

from array import array
import math

ASPECT = 1600.               # width of the screen, in the unit of the height of a view
HUGE = 90.                   # larger meshes (sky, distant relief) come last
BOUNDS = {}                  # handle -> centre and radius of the mesh
GROUPS = {}                  # id of still copies -> Group
REST = 600                   # scenes without a group before its memory is given back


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


class Group:
    """Copies which never move: their bounds, and their place in the memory of the graphics card."""

    def __init__(self, copies):
        self.copies = copies                 # kept, so that their id is not given to others
        self.middle, self.spread = sphere(copies[0::8], copies[1::8], copies[2::8])
        self.largest = max(copies[3::8])
        self.handle = None
        self.used = 0                        # last scene which drew them


def group(copies):
    known = GROUPS.get(id(copies))
    if known is None:
        known = GROUPS[id(copies)] = Group(copies)
    return known


class Keeper:
    """Sends still copies once to the graphics card, and forgets those out of use."""

    def __init__(self):
        self.scene = 0
        self.able = True                     # Evisto knows how to keep copies

    def ready(self, ui, draws):
        """The draws as `scene3d` expects them."""
        self.scene += 1
        result = []
        for draw in draws:
            if isinstance(draw, dict) and "still" in draw:
                draw = {key: value for key, value in draw.items() if key != "still"}
                if len(draw["transforms"]):
                    known = group(draw["transforms"])
                    known.used = self.scene
                    if known.handle is None and self.able:
                        try:
                            known.handle = ui.copies_upload(known.copies)
                        except AttributeError:
                            self.able = False
                    if known.handle is not None:
                        draw["transforms"] = known.handle
            result.append(draw)
        if self.scene % REST == 0:
            self.clear(ui, self.scene-REST)
        return result

    def clear(self, ui, before):
        """Forget the copies last drawn before a scene."""
        for key, known in list(GROUPS.items()):
            if known.used < before:
                if known.handle is not None:
                    try:
                        ui.copies_release(known.handle)
                    except ValueError:       # Evisto already did, when the script changed
                        pass
                del GROUPS[key]

    def draw(self, ui, draws, **kwargs):
        try:
            return ui.scene3d(self.ready(ui, draws), **kwargs)
        except (ValueError, RuntimeError) as error:
            if "unknown copies" not in str(error):
                raise
            # Evisto released them with an earlier script: they are sent again.
            GROUPS.clear()
            return ui.scene3d(self.ready(ui, draws), **kwargs)


KEEPER = Keeper()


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
        known = group(copies)
        centre, radius = known.middle, known.spread+known.largest*(math.hypot(*centre)+radius)
    scale = abs(draw.get("scale", 1.))
    at = draw.get("at", (0., 0., 0.))
    if draw.get("turn"):
        # Turned around its origin.
        radius += math.hypot(*centre)
        centre = (0., 0., 0.)
    return tuple(a+scale*c for a, c in zip(at, centre)), radius*scale


CARD = []                    # whether the graphics card can cast shadows, once known


def sunny(ui, eye, target, reach):
    """Ball where the sun casts shadows: its centre ahead of the eye, its radius, and the pixels of the picture."""
    if not reach:
        return None
    if not CARD:
        # Evisto has shadows where it has computing buffers: with Vulkan.
        try:
            CARD.append(ui.gpu_buffer("wildlands2.shadows", 4) is not None)
        except (AttributeError, RuntimeError, ValueError):
            CARD.append(False)
    if not CARD[0]:
        return None
    radius, size = reach
    share = .6*radius/(math.dist(eye, target) or 1.)
    return (*(a+share*(b-a) for a, b in zip(eye, target)), radius, size)


def casts(middle, radius, sun, ball):
    """Whether something may cast its shadow in a ball."""
    x, y, z = (a-b for a, b in zip(middle, ball))
    high = x*sun[0]+y*sun[1]+z*sun[2]
    return high > -ball[3]-radius and math.sqrt(max(0., x*x+y*y+z*z-high*high)) < ball[3]+radius


def seen(draws, eye, target, fov, height, sun=None, ball=None):
    """The draws in front of the camera, and those which cast a shadow there, the nearest first."""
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
        shading = ball and casts(found[0], radius, sun, ball) and not (isinstance(draw, dict) and draw.get("shadow") is False)
        x, y, z = x-ex, y-ey, z-ez
        deep = x*fx+y*fy+z*fz
        if not shading and (deep < -radius or abs(x*rx+z*rz) > deep*wide+radius*lean_wide
                            or abs(x*ux+y*uy+z*uz) > deep*tall+radius*lean_tall):
            continue
        kept.append((math.sqrt(x*x+y*y+z*z), rank, draw))
    kept.sort(key=lambda entry: entry[:2])
    return [draw for _, _, draw in kept]
