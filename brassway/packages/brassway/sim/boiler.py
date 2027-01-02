"""The boiler of the winch engine: fire, pressure, regulator. No dependency on `ui`."""

BURN = 90.                  # seconds a shovel of coal lasts
MOST_COAL = 3               # shovels the firebox holds
RISE, COOL, DRAW = 0.4, 0.05, 0.15    # bar/s: heating, cooling without fire, steam taken by a working lift
WORKING, SAFETY = 4., 8.    # bar: least to drive the winch, opening of the safety valve


class Boiler:
    def __init__(self):
        self.required = False       # whether the winch asks for steam; older games and tests do without
        self.pressure = 0.
        self.coal = 0.              # shovels left, the one burning included
        self.open = False           # the regulator lets steam to the engine

    @property
    def lit(self):
        return self.coal > 0.

    @property
    def running(self):
        """Whether the engine turns."""
        return not self.required or (self.open and self.pressure >= WORKING)

    @property
    def blowing(self):
        return self.pressure >= SAFETY - 0.05

    def shovel(self):
        """False when the firebox is full."""
        if self.coal > MOST_COAL - 1:
            return False
        self.coal += 1.
        return True

    def step(self, dt, working=False):
        self.coal = max(0., self.coal - dt / BURN)
        change = (RISE if self.lit else -COOL) - (DRAW if working else 0.)
        self.pressure = min(SAFETY, max(0., self.pressure + change * dt))

    def state(self):
        return {"required": self.required, "pressure": self.pressure, "coal": self.coal, "open": self.open}

    def restore(self, state):
        pressure, coal = float(state["pressure"]), float(state["coal"])
        if not (0. <= pressure <= SAFETY and 0. <= coal <= MOST_COAL):
            raise ValueError("impossible boiler")
        self.required, self.pressure, self.coal = bool(state["required"]), pressure, coal
        self.open = bool(state["open"])
