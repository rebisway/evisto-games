"""People from outside who come along the road, stay a while and leave: where they are follows from the hour."""
from .agents import WALK, Agent
from .clock import MINUTES_PER_TICK


class Caller(Agent):
    """Somebody with a wheelbarrow. `number` tells its look, see people.LOOKS."""

    def __init__(self, number):
        super().__init__(number, "", 0., 0.)
        self.barrow, self.state = True, "away"

    def leave(self):
        self.route, self.state = None, "away"

    def follow(self, route, since, stay):
        """Be where `since` minutes on this way lead, with `stay` minutes at its end. Whether the end is reached."""
        self.leave()
        speed = WALK / MINUTES_PER_TICK
        long = route.length / speed
        if not 0 <= since <= 2 * long + stay:
            return False
        if long <= since <= long + stay:
            self.x, self.z, self.heading = route.at(route.length)
            self.state = "trade"
            return True
        coming = since < long
        self.along = since * speed if coming else (since - long - stay) * speed
        self.before, self.state = max(0., self.along - WALK), "walk"
        self.route = route if coming else type(route)(route.points[::-1])
        self.x, self.z, self.heading = self.route.at(self.along)
        return False

    @property
    def here(self):
        """Whether this person is on the map."""
        return self.state != "away"
