"""Drawing of the loader and of the excavator once they run: they follow the ground, their arms work."""
from array import array
import math

from . import models_excavator as digger, models_machine_yard as models, models_market
from .excavator import CYCLE
from .machines import DUMPING, LOADING
from .shadows import lean
from .shapes import THING
from .turns import moved, pitch, product, yaw

SEEN = 420.                 # metres from the eye
LOW, CARRIED, TIPPED = .22, -.42, -1.02     # turns of the arms: scoop on the ground, on the way, over the heap
CLOSED, OPEN = -.62, .95    # turns of the scoop: it keeps its load, it lets it go
# a cycle of the excavator: part of it, then turns of the upper part, of the boom, of the stick and of the bucket
DIGGING = ((0., 0., .60, -.25, .7), (.30, 0., .60, .55, .8), (.45, 0., .02, .35, -.9), (.60, .85, 0., .1, -.9), (.70, .85, .05, -.25, 1.1), (.82, .85, .05, -.25, 1.1), (.92, 0., .15, -.25, .7), (1., 0., .60, -.25, .7))
FOLDED = 0., -.05, .75, -.8 # the same on the way
RESTING = 0., .58, .35, .4  # and for the night, the bucket on the ground
LOADED = .22, .72           # parts of the cycle during which there is earth in the bucket


def ease(a, b, t):
    t = min(1., max(0., t))
    return a + (b - a) * t * t * (3 - 2 * t)


class MachineView:
    def draws(self, things, ui, town, eye, sees, part):
        """[(element of scene3d, what its copies are)]"""
        machines, found = town.machines, []
        if machines.works:
            found += self.loader(things, ui, town, machines, eye, sees, part) + self.mounds(things, ui, town, eye, sees)
        if machines.excavator.works:
            found += self.excavator(things, ui, town, machines.excavator, eye, sees, part)
        if (lorry := machines.hauler).works:
            at = lorry.place(part)
            y = town.terrain.height(*at[:2])
            if math.dist((at[0], y, at[1]), eye) < SEEN and sees(at[0], y, at[1], 6.):
                rolled = lorry.before + (lorry.along - lorry.before) * part if lorry.route else lorry.along
                number = machines.engines.index(lorry)
                found += [({**draw, "pick": True}, ("machine", [number])) for draw, _ in self.lorry(things, ui, town.terrain, *at, rolled)]
        return found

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

    def excavator(self, things, ui, town, engine, eye, sees, part):
        at, turn = self.stand(town.terrain, *engine.place(part))
        if math.dist(at, eye) > SEEN or not sees(*at, 9.):
            return []
        light, found = things.light(town.terrain, at[0], at[2]), []
        shake = .006 * math.sin(40 * things.time) if engine.running else 0.

        def put(name, place, turn):
            found.append(({"mesh": things.mesh(ui, name, getattr(digger, name)), "transforms": array("f", (*place, 1., *turn)), "color": THING, "params": (light, 0, 0, 0)}, ("machine", [1])))

        def on(place, turn, offset):
            return tuple(a + b for a, b in zip(place, moved(turn, offset)))
        swing, boom, stick, scoop = self.arm(engine, part)
        put("digger_tracks", at, turn)
        place, turn = on(at, turn, (0, digger.SWING + shake, 0)), product(turn, yaw(swing))
        put("digger_house", place, turn)
        place, turn = on(place, turn, digger.FOOT), product(turn, pitch(boom))
        put("digger_boom", place, turn)
        place, turn = on(place, turn, (0, *digger.ELBOW)), product(turn, pitch(stick - boom))
        put("digger_stick", place, turn)
        place, turn = on(place, turn, (0, digger.WRIST, 0)), product(turn, product(yaw(math.pi), pitch(scoop)))
        put("digger_bucket", place, turn)
        if engine.phase == "dig" and LOADED[0] < self.cycle(engine, part) < LOADED[1]:
            put("digger_load", place, turn)
        return found + [(things.shadow(ui, town.terrain, at, "digger"), None)]

    @staticmethod
    def cycle(engine, part):
        return min(1., max(0., 1 - (engine.wait - 2 * part) / CYCLE))

    def arm(self, engine, part):
        """Turns of the upper part, of the boom, of the stick against the ground, and of the bucket."""
        if engine.phase != "dig":
            return FOLDED if engine.running else RESTING
        t = self.cycle(engine, part)
        (a, *old), (b, *new) = next(pair for pair in zip(DIGGING, DIGGING[1:]) if t <= pair[1][0])
        return tuple(ease(v, w, (t - a) / (b - a)) for v, w in zip(old, new))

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

    def seat(self, terrain, engine, part):
        """(place of who drives, heading), the feet being under the seat."""
        x, z, heading = engine.place(part)
        at, turn = self.stand(terrain, x, z, heading)
        if engine.name == "hauler":
            return tuple(a + b for a, b in zip(at, moved(turn, (.45, .55, 1.0)))), heading
        if engine.name == "excavator":
            swing, (side, y, along) = self.arm(engine, part)[0], digger.SEAT
            return tuple(a + b for a, b in zip(at, moved(product(turn, yaw(swing)), (side, digger.SWING + y, along)))), heading + swing
        y, along = models.SEAT
        return tuple(a + b for a, b in zip(at, moved(turn, (0, y, along)))), heading
