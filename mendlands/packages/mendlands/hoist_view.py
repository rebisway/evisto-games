"""The old tank as Jolt moves it, on its cable: the player reels it in or holds it back, and sees it swing. Without anybody at work,
it only lies there."""
from array import array
import math

from . import models_machine_yard as models
from .hoist import FOOT, HIGH, MASS, RIM, TANK, TIP
from .shapes import THING
from .turns import product, yaw

WORLD = "mendlands_hoist"
STEP = 1 / 60
RADIUS, LONG = .95, 2.6     # metres of the tank
EYE = .30                   # metres from its side to the eye the cable holds
OVER = 180.4, 135.5         # point of the beam the tub hangs from
SPEED = {"winch": .80, "arms": 1.7}     # metres a second; the arms: divided by the strands
TOP = RIM + HIGH            # altitude of the sheave
WON = RIM + RADIUS + .45    # altitude of the middle of the tank when it can be swung in
LEANING = .38               # tangent of the cable from which it saws at the edge
SHOCK = .45                 # metres a second lost at once from which the cable suffers
FASTEST = 1.7               # metres a second at which the tank may come to the beam
LAID = 0., 0., math.sin(math.pi / 4), math.cos(math.pi / 4)     # turn of the tank: its axis along x


class HoistView:
    def __init__(self):
        self.way = None             # which is tried now
        self.meshes = {}

    @property
    def busy(self):
        return self.way is not None

    def begin(self, ui, hoist, way):
        """Hang the tank to the cable."""
        ui.physics_remove(WORLD)        # that of a try which was left
        self.way, self.strain, self.rest, self.time, self.creaked = way, 0., 0., 0., -9.
        ui.physics_world(WORLD, manual=True, bodies=64)
        # the plateau, the bench, and the beam which stops what comes too fast
        ui.physics_spawn(WORLD, "ground", ("box", 40, 1, 40), [(TIP[0], FOOT - .5, TIP[1] + 10)], motion="static", friction=.8)
        ui.physics_spawn(WORLD, "cliff", ("box", 40, 12, 10), [(TIP[0], RIM - 6, 127.6)], motion="static", friction=.6)
        ui.physics_spawn(WORLD, "beam", ("box", 6.4, .4, .4), [(TIP[0] + 2.2, TOP + .3, TIP[1])], motion="static")
        ui.physics_spawn(WORLD, "tank", ("cylinder", RADIUS, LONG), [(TANK[0], FOOT + RADIUS + .02, TANK[1], 1., *LAID)], mass=MASS, friction=.6, bounce=.05)
        eye, tip = (TANK[0], FOOT + 2 * RADIUS + EYE, TANK[1]), (TIP[0], TOP, TIP[1])
        self.length = math.dist(eye, tip) + .05
        if way == "weight":
            self.hung = RIM + 2.2
            ui.physics_spawn(WORLD, "tub", ("box", 1.2, .9, 1.5), [(OVER[0], self.hung - .6, OVER[1])], mass=hoist.counterweight, friction=.5)
            ui.physics_joint(WORLD, "cable", "pulley", "tank", "tub", at=eye, to=(OVER[0], self.hung, OVER[1]), over=(tip, (OVER[0], TOP, OVER[1])))
            self.length = math.dist(eye, tip) + TOP - self.hung
        else:
            ui.physics_joint(WORLD, "cable", "distance", "tank", at=eye, to=tip, limits=(0, self.length))
        self.seen = ui.physics_body(WORLD, "tank")

    def stop(self, ui):
        if self.way:
            ui.physics_remove(WORLD)
        self.way = None

    def advance(self, ui, hoist, dt, pull, brake):
        """Let time pass. `pull`: the player reels in; `brake`: holds back. "up" or "broken" at the end, else None."""
        self.time += dt
        self.rest = min(.1, self.rest + dt)
        while self.rest >= STEP:
            self.rest -= STEP
            if done := self.tick(ui, hoist, pull, brake):
                return done
        return None

    def tick(self, ui, hoist, pull, brake):
        lifting = pull and (self.way != "arms" or hoist.force > MASS * 9.81)
        if self.way != "weight":
            if lifting:
                self.length = max(1., self.length - STEP * SPEED[self.way] / (hoist.ratio if self.way == "arms" else 1))
            ui.physics_reel(WORLD, "cable", self.length)
        elif brake:
            for name in ("tank", "tub"):
                body = ui.physics_body(WORLD, name)
                ui.physics_set(WORLD, name, velocity=tuple(.90 * v for v in body["velocity"]))
        ui.physics_step(WORLD, STEP)
        body = ui.physics_body(WORLD, "tank")
        if body is None:
            return None
        former, self.seen = self.seen, body
        x, y, z = body["at"]
        lost = math.dist(former["velocity"], body["velocity"])
        if lost > SHOCK and self.time > .5:
            self.strain += .55 * (lost - SHOCK) + .15
        lean = math.dist((x, z), TIP) / max(.5, TOP - y)
        if lean > LEANING and body["velocity"][1] > .1:
            self.strain += .22 * STEP
        if y > WON:
            return "broken" if self.speed > FASTEST else "up"
        return "broken" if self.strain >= 1 else None

    def due_creak(self):
        """Whether the cable is to be heard again."""
        if self.time - self.creaked < 1.3:
            return False
        self.creaked = self.time
        return True

    @property
    def speed(self):
        return math.sqrt(sum(v * v for v in self.seen["velocity"]))

    @property
    def raised(self):
        """Part of the way up, from 0 to 1."""
        return min(1., max(0., (self.seen["at"][1] - FOOT - RADIUS) / (WON - FOOT - RADIUS)))

    # --- picture

    def draws(self, things, ui, town, sees):
        """[(element of scene3d, what its copies are)]"""
        hoist = town.hoist
        if hoist.up or not sees(TIP[0], RIM, TIP[1], 16.):
            return []
        what, found = ("tank", [0]), []

        def put(name, make, at, turn=(0., 0., 0., 1.), what=None, scale=1.):
            found.append(({"mesh": things.mesh(ui, name, make), "transforms": array("f", (*at, scale, *turn)), "color": THING, "params": (1, 0, 0, 0), "pick": what is not None}, what))
        if not self.way:
            put("old_tank", models.old_tank, (TANK[0], town.terrain.height(*TANK) + RADIUS, TANK[1]), LAID, what)
            return found
        body = self.seen
        put("old_tank", models.old_tank, body["at"], body["turn"], what)
        tip = TIP[0], TOP, TIP[1]
        x, y, z = body["at"]
        self.cable(put, (x, y + RADIUS + .1, z), tip)
        if self.way == "weight" and (tub := ui.physics_body(WORLD, "tub")):
            put(f"tub{hoist.heaps}", lambda: models.tub(hoist.heaps), tub["at"], tub["turn"])
            x, y, z = tub["at"]
            self.cable(put, (x, y + .6, z), (OVER[0], TOP, OVER[1]))
        return found

    @staticmethod
    def cable(put, a, b):
        """Links of a metre from a point to another."""
        long = max(.01, math.dist(a, b))
        way = [(q - p) / long for p, q in zip(a, b)]
        flat = math.hypot(way[0], way[2])
        turn = product(yaw(math.atan2(way[0], way[2])), (math.sin(math.atan2(flat, way[1]) / 2), 0., 0., math.cos(math.atan2(flat, way[1]) / 2)))
        count = math.ceil(long)
        for n in range(count):
            put("cable", models.cable, tuple(p + v * long * n / count for p, v in zip(a, way)), turn)
