"""Freight of the Canal station: wheel chock, the nacelle and its straps, the hand cart and the buffer area.
No dependency on `ui`."""
import math

from .tipper import Tipper

# Where the nacelle waits before being loaded: centre of its cradle on the ground
STAND = (-1.4, 4.85)
STAND_REACH = 2.0               # metres from the stand at which the wagon can take the nacelle
BUFFER = (-4.1, -2.5, 6.0, 7.6)  # x0, x1, z0, z1 of the waiting area of the crates
CART_START = (-3.0, 3.0, 0.)    # (x, z, yaw)
PLACES = ("stand", "wagon", "hangar")
TRAVEL = 2.5                    # seconds the nacelle takes from one place to another


class Freight:
    def __init__(self):
        self.required = False           # whether the lift asks for a chocked and strapped load
        self.chocked = self.strapped = False
        self.nacelle = "stand"
        self.origin, self.travel = "stand", 1.     # where the nacelle comes from, how far it has come
        self.cart = CART_START          # pose of the hand cart, as the physics left it
        self.crate = None               # (x, y, z) of its crate, None: on the cart
        self.tied = True                # the crate is strapped to the cart
        self.braked = False             # the shoe of the cart is set
        self.sensed = None              # what the sensor of the buffer area says, None without physics
        self.tipper = Tipper()          # the skip of the station and its balls
        self.moved = True               # the physics bodies have to be put back where this says

    def why_lift(self, aboard):
        """Why the platform cannot start with what is on it, or ""."""
        if not (self.required and aboard):
            return ""
        if not self.chocked:
            return "chock_open"
        return "unstrapped" if self.nacelle == "wagon" and not self.strapped else ""

    def handle_nacelle(self, wagon, speed, cargo):
        """The action on the nacelle, for a wagon centred at `wagon`. Returns why it cannot, or ""."""
        if self.nacelle == "hangar":
            return "delivered"
        if speed:
            return "ride_rolling"
        if self.travel < 1.:
            return "in_the_air"
        if self.nacelle == "wagon" and self.strapped:
            return "strapped"
        if self.nacelle == "wagon" and cargo == "high":
            self._send("hangar")
        elif math.hypot(wagon[0] - STAND[0], wagon[2] - STAND[1]) > STAND_REACH or cargo != "low":
            return "wagon_away"
        else:
            self._send("wagon" if self.nacelle == "stand" else "stand")
        return ""

    def _send(self, place):
        self.origin, self.nacelle, self.travel = self.nacelle, place, 0.

    def step(self, dt):
        self.tipper.step(dt)
        self.travel = min(1., self.travel + dt / TRAVEL)

    def strap(self):
        if self.nacelle != "wagon" or self.travel < 1.:
            return "not_loaded"
        self.strapped = not self.strapped
        return ""

    @property
    def received(self):
        """Whether the crate was left in the buffer area."""
        if self.tied or self.sensed is not None:
            return bool(self.sensed) and not self.tied
        if self.crate is None:
            return False
        x0, x1, z0, z1 = BUFFER
        return x0 <= self.crate[0] <= x1 and z0 <= self.crate[2] <= z1 and self.crate[1] < 0.6

    def state(self):
        return {"required": self.required, "chocked": self.chocked, "strapped": self.strapped,
                "nacelle": self.nacelle, "cart": list(self.cart), "crate": self.crate and list(self.crate),
                "tied": self.tied, "braked": self.braked, "balls_in_skip": self.tipper.loaded}

    @classmethod
    def restore(cls, state):
        """An absent state gives a freight which asks nothing; a broken one raises."""
        freight = cls()
        if not state:
            return freight
        nacelle = state["nacelle"]
        cart = tuple(float(v) for v in state["cart"])
        crate = state["crate"] and tuple(float(v) for v in state["crate"])
        if nacelle not in PLACES or len(cart) != 3 or not all(map(math.isfinite, cart + (crate or ()))):
            raise ValueError("impossible freight")
        freight.required, freight.chocked = bool(state["required"]), bool(state["chocked"])
        freight.strapped = bool(state["strapped"]) and nacelle == "wagon"
        freight.nacelle, freight.cart, freight.crate = nacelle, cart, crate
        freight.tied, freight.braked = bool(state["tied"]), bool(state.get("braked", False))
        freight.tipper.loaded = bool(state.get("balls_in_skip", True))
        freight.tipper.moved = True
        return freight
