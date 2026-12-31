"""Loads hanging from ropes, moved by the physics of Evisto: counterweights over pulleys, and the hook of the crane.

They touch nothing: this world only holds the ends of the ropes. A load asked for in a frame is made if needed,
and one which is no longer asked for is taken away.
"""

from array import array
import math

from .finale import cuboid
from .surroundings import upload
from .voxels import BRONZE, DARK, FRAME

WORLD = "wildlands2 hoists"
JUMP = 1.                    # a leading end which moves further in one frame starts again, or the load would be thrown
PIECE = .3                   # length of a piece of rope


def along(start, end):
    """Quaternion which turns the vertical towards a rope, from its lower end to the upper one."""
    away = math.dist(start, end) or 1.
    x, y, z = ((b-a)/away for a, b in zip(start, end))
    w = 1+y
    size = math.sqrt(x*x+z*z+w*w)
    return (z/size, 0., -x/size, w/size) if size > 1e-3 else (1., 0., 0., 0.)


def turned(tilt, yaw):
    """The same quaternion for a load first turned around the vertical, `yaw` in turns."""
    (x, _, z, w), s, c = tilt, math.sin(math.pi*yaw), math.cos(math.pi*yaw)
    return x*c-z*s, w*s, z*c+x*s, w*c


class Hoists:
    def __init__(self):
        self.made = {}           # name -> last place of the leading end
        self.asked = set()       # names asked for in this frame
        self.ready = False
        self.moved = self.running = False    # whether a winch turns, for its sound

    def release(self, ui):
        if self.ready:
            ui.physics_remove(WORLD)
        self.made.clear()
        self.asked.clear()
        self.ready = False

    def close(self, ui):
        """End of a frame."""
        for name in set(self.made)-self.asked:
            self.drop(ui, name)
        self.asked.clear()
        self.running, self.moved = self.moved, False
        if not self.made:
            self.release(ui)

    def closest(self, position):
        """Place of the closest load, or None."""
        return min(self.made.values(), key=lambda place: math.dist(place, position), default=None)

    def drop(self, ui, name):
        for group in (name, f"{name} end"):
            ui.physics_remove(WORLD, group)
        del self.made[name]

    def hang(self, ui, name, lead, rest, mass, over=None):
        """Load tied to `lead`, over two pulleys if given. `rest` is its place at first. Return the present one."""
        if not self.ready:
            ui.physics_remove(WORLD)         # left by the previous session
        if ui.physics_world(WORLD, bodies=32) or not self.ready:
            self.made.clear()
        self.ready = True
        self.asked.add(name)
        if name in self.made and math.dist(self.made[name], lead) > JUMP:
            self.drop(ui, name)
        if name not in self.made:
            ui.physics_spawn(WORLD, f"{name} end", ("sphere", .05), [lead], motion="kinematic")
            ui.physics_spawn(WORLD, name, ("sphere", .3), [rest], mass=mass)
            ui.physics_joint(WORLD, name, "pulley" if over else "distance", f"{name} end", name, at=lead, to=rest, over=over)
        elif self.made[name] != lead:
            ui.physics_set(WORLD, f"{name} end", at=lead)
        self.made[name] = lead
        body = ui.physics_body(WORLD, name)
        return tuple(body["at"]) if body else rest

    def wind(self, ui, name, length, calm):
        """Turn the winch of a hanging load; `calm` is the share of its swing lost in a second."""
        ui.physics_reel(WORLD, name, length)
        body = ui.physics_body(WORLD, name)
        if body:
            x, y, z = body["velocity"]
            slow = math.exp(-calm*min(.1, max(0., ui.dt())))
            ui.physics_set(WORLD, name, velocity=(x*slow, y, z*slow))


def rope(ui, meshes, ways, center):
    """Draw of the ropes, each one a list of points."""
    pieces = array("f")
    for points in ways:
        for start, end in zip(points, points[1:]):
            count, tilt = max(1, math.ceil(math.dist(start, end)/PIECE)), along(start, end)
            for step in range(count):
                share = (step+.5)/count
                pieces.extend((*(a+(b-a)*share-c for a, b, c in zip(start, end, center)), 1., *tilt))
    mesh = upload(ui, meshes, "hoist rope", lambda vertices: cuboid(vertices, (0, 0, 0), (.07, PIECE+.02, .07), DARK))
    return {"mesh": mesh, "at": tuple(center), "transforms": pieces}


def counterweight(vertices):
    """Iron plates on a tray, under their ring."""
    cuboid(vertices, (0, -.32, 0), (1.1, .1, 1.1), BRONZE)
    for level in range(3):
        cuboid(vertices, (0, -.18+.2*level, 0), (.84, .17, .84), FRAME)
    cuboid(vertices, (0, .42, 0), (.14, .3, .14), BRONZE)


def balanced(ui, hoists, meshes, name, lead, over, rest, center):
    """Draws of a counterweight which goes down as `lead` goes up, with its rope."""
    at = hoists.hang(ui, name, lead, rest, 60, over)
    tilt = along(at, over[1])
    weight = upload(ui, meshes, "hoist weight", counterweight)
    copy = array("f", (*(a-b for a, b in zip(at, center)), 1., *tilt))
    return [rope(ui, meshes, ((lead, *over, at),), center), {"mesh": weight, "at": tuple(center), "transforms": copy}]


def pulleys(vertices, gap):
    """Two wheels on their beam, `gap` blocks apart along -x, or along x when it is negative."""
    cuboid(vertices, (-gap/2, .3, 0), (abs(gap)+.8, .16, .3), FRAME)
    for x in (0, -gap):
        cuboid(vertices, (x, 0, 0), (.5, .5, .16), BRONZE)
        cuboid(vertices, (x, 0, 0), (.16, .16, .5), DARK)
