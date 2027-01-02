"""State of the yard: the switch, the lift and the wagon, moved by fixed steps. No dependency on `ui`."""
import math

from .freight import Freight
from .level import HEIGHT, RADIUS
from .lift import Lift
from .locks import STOP, Locks
from .track import CANAL, Location

LENGTH, WIDTH, WHEELBASE = 1.8, 1.1, 1.2
TALL = 0.7                  # top of the wagon above the rails
MARGIN = 0.45               # between the end axle and the end of the rails at a buffer
PUSH = 1.1                  # m/s, a slow walk
EFFORT = 1.5                # m/s² while pushed
ROLLING, BRAKING = 0.35, 3.0        # m/s² of slowing down
NOTICE = 150                # steps a message stays
START = Location("south", 3.3)      # centre of the wagon


class Rail:
    def __init__(self, track=CANAL, start=START):
        self.track = track
        self.switches = track.initial()
        self.lift = Lift()
        self.freight = Freight()
        self.locks = Locks()
        self.front = track.advance(start, WHEELBASE / 2, self.switches)[0]
        self.rear = track.advance(start, -WHEELBASE / 2, self.switches)[0]
        self.speed = 0.             # m/s, positive towards the front
        self.braked = True
        self.notice, self.shown = "", 0
        self.last = None             # pose before the last step, for rendering

    @property
    def aboard(self):
        """Whether the wagon is a child of the platform: its axles are then places in its frame."""
        return self.front.edge == self.rear.edge == "deck"

    @property
    def straddles(self):
        """Whether the wagon is half on the platform."""
        return (self.front.edge == "deck") != (self.rear.edge == "deck")

    @property
    def cargo(self):
        """"low", "lift" or "high": what carries the wagon."""
        if "deck" in (self.front.edge, self.rear.edge):
            return "lift"
        return "high" if self.front.edge == "high" else "low"

    def _at(self, location, alpha):
        x, y, z = self.track.pose(location)[0]
        return (x, y + self.lift.at(alpha), z) if location.edge == "deck" else (x, y, z)

    def pose(self, alpha=1.):
        """Centre of the wagon at rail level and its heading, `alpha` of the way through the last step."""
        centre, yaw = self._axles()
        if alpha >= 1. or self.last is None:
            return centre, yaw
        before, old = self.last
        turn = math.remainder(yaw - old, math.tau)
        return tuple(a + (b - a) * alpha for a, b in zip(before, centre)), old + turn * alpha

    def _axles(self, alpha=1.):
        """Pose from the two axles, with the platform `alpha` of the way through its last step."""
        front, rear = self._at(self.front, alpha), self._at(self.rear, alpha)
        centre = tuple((a + b) / 2 for a, b in zip(front, rear))
        return centre, math.atan2(front[0] - rear[0], front[2] - rear[2])

    def local(self, position, pose=None):
        """(side, ahead) of a world position in the frame of the wagon."""
        centre, yaw = pose or self.pose()
        x, z = position[0] - centre[0], position[2] - centre[2]
        sin, cos = math.sin(yaw), math.cos(yaw)
        return x * cos - z * sin, x * sin + z * cos

    def to_wagon(self, point, alpha=1.):
        """(side, up, ahead) of a world point in the frame of the wagon."""
        pose = self.pose(alpha)
        side, ahead = self.local(point, pose)
        return side, point[1] - pose[0][1], ahead

    def to_world(self, local, alpha=1.):
        """World point of (side, up, ahead) in the frame of the wagon."""
        (x, y, z), yaw = self.pose(alpha)
        side, up, ahead = local
        sin, cos = math.sin(yaw), math.cos(yaw)
        return x + side * cos + ahead * sin, y + up, z - side * sin + ahead * cos

    def say(self, notice, steps=NOTICE):
        self.notice, self.shown = notice, steps

    def throw(self, node="points"):
        """Moves the lever of a switch. Refused while its lock or the wagon holds it."""
        if not self.locks.open("lever"):
            self.say("latched")
            return False
        if self.track.occupies(node, (self.front, self.rear)):
            self.say("occupied")
            return False
        settings = list(self.track.switches[node][1])
        self.switches[node] = settings[(settings.index(self.switches[node]) + 1) % len(settings)]
        self.notice = ""
        return True

    def toggle_brake(self):
        self.braked = not self.braked
        self.notice = ""

    def push_side(self, position):
        """1 or -1, the direction a walker at `position` pushes the wagon, 0 when beside it."""
        ahead = self.local(position)[1]
        return 0 if abs(ahead) < LENGTH / 2 else (-1 if ahead > 0 else 1)

    def step(self, dt, push=0, walker=None):
        """`push` is -1, 0 or 1; `walker` is the position of the centre of the walker."""
        self.lift.laden, self.lift.hold = self.aboard, self.freight.why_lift(self.aboard)
        self.freight.step(dt)
        self.last = self._axles(0.)      # the platform has already moved, the axles not yet
        if self.shown:
            self.shown -= 1
            if not self.shown:
                self.notice = ""
        if push and self.freight.chocked:
            self.say("chocked")
            push, self.speed = 0, 0.
        if push and self.braked:
            self.say("brake_on")
        if push and not self.braked:
            change = EFFORT * dt
            self.speed += max(-change, min(change, push * PUSH - self.speed))
        else:
            slowed = max(0., abs(self.speed) - (BRAKING if self.braked else ROLLING) * dt)
            self.speed = math.copysign(slowed, self.speed) if slowed else 0.
        if self.speed:
            self._move(self.speed * dt, walker)

    def _move(self, distance, walker):
        settings = {**self.switches, **self._joints()}
        moves = [self.track.advance(a, distance, settings, MARGIN) for a in (self.front, self.rear)]
        why = None
        for location, moved, blocked in moves:
            if blocked and abs(moved) <= abs(distance):
                distance, why = moved, self._joint_notice(location) if blocked == "joint" else blocked
        before = self.front, self.rear
        old = self.pose()
        self.front, self.rear = (self.track.advance(a, distance, settings, MARGIN)[0] for a in before)
        if not self.locks.open("stop") and self._past_stop(before):
            self.front, self.rear = before
            why = "latched"
        if walker is not None and self._hits(walker, old):
            self.front, self.rear = before
            why = "obstacle"
        if why:
            self.speed = 0.
            self.say(why)

    def _joints(self):
        """Rail joint -> whether rails run through it. The sill also waits for its lock."""
        joints = self.lift.joints()
        joints["sill"] = joints["sill"] and self.locks.open("joint")
        return joints

    def _past_stop(self, before):
        """Whether an axle has just run into the block of the freight line."""
        def far(axles):
            return max((self.track.pose(a)[0][2] for a in axles if a.edge == "north"), default=0.)
        return far((self.front, self.rear)) > STOP >= far(before)

    def _joint_notice(self, location):
        """Why the rails stop at the joint next to a blocked axle."""
        edge = self.track.edges[location.edge]
        nodes = [(location.s, edge.start), (edge.length - location.s, edge.end)]
        node = min(n for n in nodes if n[1] in self.track.joints)[1]
        why = self.lift.why_closed(node)
        # Aboard a platform standing at a landing, the rails simply stop here: they go on at the other one
        if why == "unaligned" and edge.id == "deck" and self.lift.floor != "between":
            return "bay_end"
        return why

    def _hits(self, walker, old):
        """Whether the last movement brought the wagon into the walker."""
        floor = self.pose()[0][1]
        if walker[1] - HEIGHT / 2 > floor + TALL or walker[1] + HEIGHT / 2 < floor:
            return False

        def gap(pose):
            side, ahead = self.local(walker, pose)
            return math.hypot(max(0., abs(side) - WIDTH / 2), max(0., abs(ahead) - LENGTH / 2))

        now = gap(self.pose())
        return now < RADIUS and now < gap(old) - 1e-9

    def state(self):
        return {"switches": dict(self.switches), "lift": self.lift.state(), "speed": self.speed, "braked": self.braked,
                "freight": self.freight.state(), "locks": self.locks.state(),
                "axles": [[a.edge, a.s, a.sense] for a in (self.front, self.rear)]}

    def restore(self, state):
        switches = {node: str(state["switches"][node]) for node in self.track.switches}
        if any(s not in self.track.switches[n][1] for n, s in switches.items()):
            raise ValueError("unknown switch setting")
        front, rear = (Location(str(e), float(s), int(sense)) for e, s, sense in state["axles"])
        if any(a.edge not in self.track.edges for a in (front, rear)):
            raise ValueError("unknown rail edge")
        if any(not 0. <= a.s <= self.track.edges[a.edge].length + 1e-6 or a.sense not in (-1, 1) for a in (front, rear)):
            raise ValueError("axle off the rails")
        lift = Lift()
        lift.restore(state["lift"])
        freight = Freight.restore(state.get("freight"))
        self.locks = Locks.restore(state.get("locks"))
        self.switches, self.lift, self.front, self.rear = switches, lift, front, rear
        self.freight = freight
        self.speed, self.braked = float(state["speed"]), bool(state["braked"])
        self.notice, self.shown, self.last = "", 0, None
