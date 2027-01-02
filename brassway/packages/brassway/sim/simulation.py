"""Authoritative game state, advanced by fixed steps. No dependency on the Evisto `ui` object.

Movement is solved by a `body` given by the caller, with `step(velocity, dt) -> (position, grounded)`,
`place(position)` and `carry(pose, height)`, which moves the colliders of the wagon and of the platform
at `height`, with its gates.
"""
import math

from .build.assembly import Assembly
from .clock import FixedClock
from .level import EYE, HEIGHT, SPAWN
from .level import zone
from .lift_control import LiftControl
from .mission.campaign import Campaign
from .mission.gauge import Survey
from .player import Player
from .rail import Rail
from .ride import PARK, Ride
from .riding import Riding

SCHEMA = 1              # version of the saved state
LOWEST = -5.            # a walker below this height fell out of the world


class Simulation(Riding, LiftControl):
    def __init__(self):
        self.clock = FixedClock()
        self.player = Player()
        self.rail = Rail()
        self.assembly = Assembly()
        self.survey = Survey()
        self.campaign = Campaign()
        self.completed = ""     # mission just completed, until read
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
        self.completed = self.campaign.update(self) or self.completed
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
        self.survey.visit(zone(position))
        if self.player.position[1] < LOWEST:
            body.place(SPAWN)
            self.player.place(SPAWN)

    def state(self):
        player = self.player
        return {"schema": SCHEMA, "ticks": self.ticks, "paused": self.paused, "rail": self.rail.state(),
                "ride": self.ride and self.ride.state(), "build": self.assembly.state(),
                "survey": self.survey.state(), "campaign": self.campaign.state(),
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
        assembly = Assembly.restore(state.get("build", []))
        survey = Survey.restore(state.get("survey", {}))
        campaign = Campaign.restore(state.get("campaign"))
        self.ticks, self.paused, self.clock.left = ticks, paused, 0.
        self.rail, self.ride, self.assembly, self.survey = rail, ride, assembly, survey
        self.campaign = campaign
        self.player.place(position)
        self.player.yaw, self.player.pitch = yaw, pitch
