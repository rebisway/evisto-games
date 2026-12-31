"""Drawing of the loader once it runs: its body follows the ground, its wheels turn, its scoop works."""
from array import array
import math

from . import models_machine_yard as models, models_market
from .machines import DUMPING, LOADING
from .shadows import lean
from .shapes import THING
from .turns import moved, pitch, product, yaw

SEEN = 420.                 # metres from the eye
LOW, CARRIED, TIPPED = .22, -.42, -1.02     # turns of the arms: scoop on the ground, on the way, over the heap
CLOSED, OPEN = -.62, .95    # turns of the scoop: it keeps its load, it lets it go


def ease(a, b, t):
    t = min(1., max(0., t))
    return a + (b - a) * t * t * (3 - 2 * t)


class MachineView:
    def draws(self, things, ui, town, eye, sees, part):
        """[(element of scene3d, what its copies are)]"""
        machines = town.machines
        if not machines.works:
            return []
        return self.loader(things, ui, town, machines, eye, sees, part) + self.mounds(things, ui, town, eye, sees)

    @staticmethod
    def mounds(things, ui, town, eye, sees):
        """Loose stones on what was dumped."""
        terrain, places = town.terrain, array("f")
        for n, (x, z) in enumerate(town.machines.mounds):
            for k in range(9):
                a, away = 2.4 * k + n, 3.9 * math.sqrt((k + .3) / 9)
                at = x + away * math.sin(a), z + away * math.cos(a)
                places.extend((at[0], terrain.height(*at) - .05, at[1], .9, *product(lean(terrain, *at), yaw(a))))
        if not places:
            return []
        from .things import in_picture
        group = in_picture(({"model": models_market.rubble1, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None), sees)
        return things.by_distance(ui, group, eye) if group else []

    def loader(self, things, ui, town, machines, eye, sees, part):
        self.at, self.turn = self.stand(town.terrain, *machines.place(part))
        if math.dist(self.at, eye) > SEEN or not sees(*self.at, 6.):
            return []
        what, found = ("machine", [0]), []
        light = things.light(town.terrain, self.at[0], self.at[2])

        def put(name, make, offset, more=(0., 0., 0., 1.)):
            at = tuple(a + b for a, b in zip(self.at, moved(self.turn, offset)))
            found.append(({"mesh": things.mesh(ui, name, make), "transforms": array("f", (*at, 1., *product(self.turn, more))), "color": THING, "params": (light, 0, 0, 0)}, what))
        done = machines.before + (machines.along - machines.before) * part if machines.route else machines.along
        put("loader_body", models.loader_body, (0, 0, 0))
        for x in (-models.SIDE, models.SIDE):
            for z in models.AXLES:
                put("loader_wheel", models.loader_wheel, (x, models.WHEEL, z), pitch(done / models.WHEEL))
        arms, scoop = self.pose(machines, part)
        hinge = 0, *models.ARM
        put("loader_arms", models.loader_arms, hinge, pitch(arms))
        end = tuple(a + b for a, b in zip(hinge, moved(pitch(arms), (0, *models.SCOOP))))
        put("loader_scoop", models.loader_scoop, end, pitch(arms + scoop))
        if machines.load or machines.phase == "load" and machines.wait < .4 * LOADING:
            put("rubble_load", models.rubble_load, end, pitch(arms + scoop + .55))
        return found + [(things.shadow(ui, town.terrain, self.at, "loader"), None)]

    def lorry(self, things, ui, terrain, x, z, heading, done):
        """The lorry of the arrival, and the dust behind it."""
        at, turn = self.stand(terrain, x, z, heading)
        found = []

        def put(name, make, offset, more=(0., 0., 0., 1.), scale=1.):
            place = tuple(a + b for a, b in zip(at, moved(turn, offset)))
            found.append(({"mesh": things.mesh(ui, name, make), "transforms": array("f", (*place, scale, *product(turn, more))), "color": THING, "params": (1, 0, 0, 0), "pick": False}, None))
        shake = .012 * math.sin(9 * done)
        put("lorry", models.lorry, (0, shake, 0), pitch(.5 * shake))
        for along, side in models.LORRY_AXLES:
            for k in (-1, 1):
                put("lorry_wheel", models.lorry_wheel, (k * side, .52, along), pitch(done / .52))
        return found

    @staticmethod
    def stand(terrain, x, z, heading):
        """Place and turn on the ground, from the heights under the axles."""
        s, c = math.sin(heading), math.cos(heading)
        front, back, left, right = (terrain.ground(x + a, z + b) for a, b in ((1.3 * s, 1.3 * c), (-1.4 * s, -1.4 * c), (-c, s), (c, -s)))
        slope, side = math.atan2(back - front, 2.7), math.atan2(right - left, 2.)
        return (x, (front + back + left + right) / 4 - .03, z), product(yaw(heading), product(pitch(slope), (0., 0., math.sin(side / 2), math.cos(side / 2))))

    @staticmethod
    def pose(machines, part):
        """Turns of the arms and of the scoop, for what the loader does."""
        phase = machines.phase
        if phase == "load":
            t = 1 - (machines.wait - 2 * part) / LOADING
            return ease(LOW, CARRIED, (t - .55) / .4), ease(0., CLOSED, (t - .3) / .3)
        if phase == "dump":
            t = 1 - (machines.wait - 2 * part) / DUMPING
            return ease(CARRIED, TIPPED, t / .4), ease(CLOSED, OPEN, (t - .4) / .4)
        if phase == "parked":
            return LOW, 0.
        return CARRIED, CLOSED

    def seat(self, terrain, machines, part):
        """(place of who drives, heading), the feet being under the seat."""
        x, z, heading = machines.place(part)
        at, turn = self.stand(terrain, x, z, heading)
        y, along = models.SEAT
        return tuple(a + b for a, b in zip(at, moved(turn, (0, y, along)))), heading
