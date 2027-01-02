"""Orders given to the goods lift, from its post or from the wagon."""


class LiftControl:
    """Part of the simulation: uses its `rail`, `player` and `ride`."""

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
        lift.laden, lift.hold = rail.aboard, rail.freight.why_lift(rail.aboard)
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
