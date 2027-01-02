"""The winch of the goods lift: motor, reducer, drum and pulleys, brake. No dependency on `ui`.

The motor has a fixed speed and a largest torque. The reducer and the reeving trade speed for force:
the platform goes up only if the torque asked of the motor stays below that limit.
"""
import math

from .boiler import Boiler

# Fitted in this order, removed in the reverse one
PARTS = ("coupling", "reducer", "cable", "brake")
RATIOS = (8, 16, 24, 32, 48)        # turns of the motor for one turn of the drum
FALLS = (1, 2)                      # strands of cable which carry the platform
DRUM = 0.25                         # radius of the drum, metres
MOTOR_SPEED = 96.                   # rad/s
MOTOR_TORQUE = 40.                  # N·m
EFFICIENCY = 0.8
IDLE, WORKING = 2.5, 6.             # shown speed of the engine shaft, rad/s: alone and driving the drum
GRAVITY = 9.81
# kg: the platform less its counterweight, and the loaded wagon
BARE, WAGON = 100., 300.
FASTEST = 1.2                       # m/s, beyond which the governor refuses to start


class Winch:
    def __init__(self):
        self.fitted = list(PARTS)
        self.ratio, self.falls = 32, 1
        self.boiler = Boiler()     # of the engine which turns it
        self.shaft = 0.            # angle of the engine shaft, rad; the drum is clutched to it to move

    @property
    def complete(self):
        """Whether it can drive the platform; the brake only holds it."""
        return all(part in self.fitted for part in PARTS[:3])

    def engine_speed(self, motion):
        """Of its shaft, rad/s, while the platform goes up (1), down (-1) or stands (0)."""
        if not (self.complete and self.boiler.running):
            return 0.
        return WORKING * motion if motion else IDLE

    @property
    def braked(self):
        return "brake" in self.fitted

    @property
    def speed(self):
        """Of the platform, m/s."""
        return MOTOR_SPEED * DRUM / (self.ratio * self.falls)

    def torque(self, laden):
        """Asked of the motor to lift the platform, N·m."""
        mass = BARE + (WAGON if laden else 0.)
        return mass * GRAVITY * DRUM / (self.ratio * self.falls * EFFICIENCY)

    def why(self, way, laden):
        """Why the platform cannot be set moving, or "". Going down asks nothing of the motor."""
        if not self.complete:
            return "no_winch"
        if not self.boiler.running:
            return "no_steam"
        if self.speed > FASTEST:
            return "overspeed"
        return "overload" if way > 0 and self.torque(laden) > MOTOR_TORQUE else ""

    def fit(self):
        """Mounts the next missing part. False when nothing is missing."""
        if len(self.fitted) == len(PARTS):
            return False
        self.fitted.append(PARTS[len(self.fitted)])
        return True

    def remove(self):
        return bool(self.fitted) and bool(self.fitted.pop())

    def change_ratio(self, way):
        index = min(len(RATIOS) - 1, max(0, RATIOS.index(self.ratio) + way))
        self.ratio = RATIOS[index]

    def change_falls(self):
        self.falls = FALLS[(FALLS.index(self.falls) + 1) % len(FALLS)]

    def state(self):
        return {"fitted": list(self.fitted), "ratio": self.ratio, "falls": self.falls,
                "boiler": self.boiler.state()}

    def restore(self, state):
        """Raises on a state that does not hold together."""
        fitted, ratio, falls = list(state["fitted"]), int(state["ratio"]), int(state["falls"])
        if fitted != list(PARTS[:len(fitted)]) or ratio not in RATIOS or falls not in FALLS:
            raise ValueError("impossible winch")
        if "boiler" in state:
            self.boiler.restore(state["boiler"])
        self.fitted, self.ratio, self.falls = fitted, ratio, falls
