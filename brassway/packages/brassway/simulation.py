"""Authoritative game state, advanced by fixed steps. No dependency on the Evisto `ui` object.

Movement is solved by a `body` given by the caller, with `step(velocity, dt) -> (position, grounded)`,
`place(position)` and `carry(pose, height)`, which moves the colliders of the wagon and of the platform
at `height`, with its gates.
"""
import math

from .clock import FixedClock
from .level import EYE, HEIGHT, SPAWN
from .player import Player
from .rail import Rail
from .ride import BOARD_SPEED, PARK, SEAT, Ride, exit_spot, refusal

SCHEMA = 1              # version of the saved state
LOWEST = -5.            # a walker below this height fell out of the world


class Simulation:
    def __init__(self):
        self.clock = FixedClock()
        self.player = Player()
        self.rail = Rail()
        self.ticks = 0          # steps simulated since the beginning
        self.paused = False
        self.ride = None        # Ride while the walker gets on, sits in or gets off the wagon

    @property
    def time(self):
        """Simulated seconds."""
        return self.ticks * self.clock.step

    @property
    def alpha(self):
        """Share of a step elapsed since the last one, for rendering between steps."""
        return self.clock.left / self.clock.step

    def eye(self, alpha=1.):
        """Eye of the player between the last two steps, walking or riding."""
        if self.ride:
            return self.rail.to_world(self.ride.eye(alpha), alpha)
        return self.player.eye(alpha)

    def target(self, alpha=1.):
        """A point one metre ahead of the eye."""
        return self.player.target(alpha, self.eye(alpha))

    def board(self, alpha=1.):
        """Gets on the wagon from the eye shown `alpha` of the way through the last step."""
        rail = self.rail
        if self.ride:
            return False
        if abs(rail.speed) > BOARD_SPEED:
            rail.say("ride_fast")
            return False
        self.ride = Ride("in", rail.to_wagon(self.player.eye(alpha), alpha), SEAT)
        rail.notice = ""
        return True

    def exit_offer(self):
        """(reason of the refusal or "", centre of the walker once off or None)."""
        why = refusal(self.rail)
        if why:
            return why, None
        # Off on the side the rider looks at
        side = 1 if math.sin(self.player.yaw - self.rail.pose()[1]) >= 0 else -1
        spot = exit_spot(self.rail, side)
        return ("", spot) if spot else ("ride_no_room", None)

    def leave(self):
        if not (self.ride and self.ride.seated):
            return False
        why, spot = self.exit_offer()
        if why:
            self.rail.say(why)
            return False
        eye = spot[0], spot[1] + EYE, spot[2]
        self.ride = Ride("out", SEAT, self.rail.to_wagon(eye), spot)
        self.rail.notice = ""
        return True

    def lift_action(self):
        """What a request from the wagon does: "stop", "back", "lock", "up" or "down"; "" off the platform."""
        lift = self.rail.lift
        if not self.rail.aboard:
            return ""
        if lift.motion:
            return "stop"
        if lift.floor == "between":
            return "back"
        if not lift.locked:
            return "lock"
        return "up" if lift.floor == "low" else "down"

    def request_lift(self):
        """The single command of the seated rider for the lift. False when refused."""
        action, lift = self.lift_action(), self.rail.lift
        if not action:
            self.rail.say("ride_off_lift")
            return False
        if action == "back":
            return self.operate("up" if lift.last == "high" else "down")
        if action in ("up", "down"):
            return self.operate("call_high" if action == "up" else "call_low")
        return self.operate("lock" if action == "lock" else "up")      # "up" stops a moving platform

    def operate(self, control):
        """A lift control: "lock", "up", "down", "call_low" or "call_high". False when refused."""
        # A rider is inside the wagon: never in the way of a gate
        rail, walker = self.rail, None if self.ride else self.player.position
        lift, loose = rail.lift, rail.aboard and not rail.braked
        if control == "lock":
            why = lift.toggle_lock(walker, rail.straddles)
        elif control in ("up", "down"):
            why = lift.drive(1 if control == "up" else -1, loose)
        else:
            why = lift.call(control[len("call_"):], walker, rail.straddles, loose)
        if why:
            rail.say(why)
        else:
            rail.notice = ""
        return not why

    def advance(self, elapsed, body=None, velocity=(0., 0., 0.), push=0):
        """Runs the steps due after `elapsed` seconds and returns their number."""
        if self.paused:
            return 0
        due = self.clock.advance(elapsed)
        for _ in range(due):
            self.step(body, velocity, push)
        return due

    def step(self, body=None, velocity=(0., 0., 0.), push=0):
        self.ticks += 1
        lift, ride = self.rail.lift, self.ride
        riding = not ride and lift.on_platform(self.player.position)
        heading = self.rail.pose()[1]
        moved = lift.step(self.clock.step)
        if ride:
            self.rail.step(self.clock.step, push if ride.seated else 0)
        else:
            self.rail.step(self.clock.step, push, self.player.position)
        if body is not None:
            body.carry(self.rail.pose(), lift.height)
        if ride:
            self._carry_rider(body, heading)
            return
        if body is None:
            return
        position, grounded = body.step(velocity, self.clock.step)
        if riding and moved:
            # The walker is pinned to the frame of the platform: no lag, no hop when it stops
            position, grounded = (position[0], lift.height + HEIGHT / 2, position[2]), True
            body.place(position)
        self.player.moved(position, grounded)
        if self.player.position[1] < LOWEST:
            body.place(SPAWN)
            self.player.place(SPAWN)

    def _carry_rider(self, body, heading):
        """One step of a rider: the view turns with the wagon, the walking body waits out of the way."""
        player = self.player
        off = self.ride.step(self.clock.step)
        player.yaw = (player.yaw + math.remainder(self.rail.pose()[1] - heading, math.tau)) % math.tau
        if off:
            spot, self.ride = self.ride.spot, None
            player.place(spot)
            if body is not None:
                body.place(spot)
            return
        x, y, z = self.eye()
        player.moved((x, y - EYE, z), True)
        if body is not None:
            body.place(PARK)
            body.step((0., 0., 0.), self.clock.step)        # also moves the kinematic colliders

    def state(self):
        player = self.player
        return {"schema": SCHEMA, "ticks": self.ticks, "paused": self.paused, "rail": self.rail.state(),
                "ride": self.ride and self.ride.state(),
                "player": {"position": list(player.position), "yaw": player.yaw, "pitch": player.pitch}}

    def restore(self, state):
        """The caller then moves the physical body to `player.position`."""
        if state.get("schema") != SCHEMA:
            raise ValueError(f"unknown schema: {state.get('schema')!r}")
        ticks, paused, saved = int(state["ticks"]), bool(state["paused"]), state["player"]
        x, y, z = (float(v) for v in saved["position"])
        position = x, y, z
        yaw, pitch = float(saved["yaw"]), float(saved["pitch"])
        rail = Rail(self.rail.track)
        rail.restore(state["rail"])
        ride = Ride.restore(state["ride"]) if state.get("ride") else None
        self.ticks, self.paused, self.clock.left = ticks, paused, 0.
        self.rail, self.ride = rail, ride
        self.player.place(position)
        self.player.yaw, self.player.pitch = yaw, pitch
