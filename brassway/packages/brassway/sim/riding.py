"""Getting on, riding and getting off the wagon."""
import math

from .level import EYE
from .ride import BOARD_SPEED, PARK, SEAT, Ride, exit_spot, refusal


class Riding:
    """Part of the simulation: uses its `rail`, `player`, `ride` and `clock`."""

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
