"""Help from the region: when the camp is about to run out of food, somebody brings meals the next morning, twice at most."""
from .callers import Caller
from .land import here
from .meals import HOURS
from .market import TRADER

MOST = 2                # deliveries in a game
LAST = 1.               # days of food left when help is asked for
BRINGS = 5              # days of meals of a delivery
HOUR = 8 * 60           # minute of the day when it comes on the map
STAY = 30               # minutes spent at the depot


class Relief:
    def __init__(self, town):
        self.town = town
        self.sent = 0           # deliveries asked for so far
        self.day = None         # day of the next one, or of the one which is under way
        self.given = True       # its meals are unloaded
        self.news = None        # name of the text which tells what has just happened, and a number
        self.visitor = Caller(TRADER)

    @property
    def left(self):
        return MOST - self.sent

    @property
    def coming(self):
        """Whether meals are on their way."""
        return not self.given

    def ask(self):
        """Have meals sent. Whether the region still can."""
        if not self.left or self.coming:
            return False
        minutes = self.town.minutes
        self.day = minutes // 1440 + (minutes % 1440 >= HOUR)
        self.sent, self.given, self.news = self.sent + 1, False, ("relief_asked", self.left - 1)
        return True

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        town = self.town
        if self.given and town.meals.left < LAST:
            self.ask()
        self.visitor.leave()
        if self.day is None:
            return
        since = minutes - self.day * 1440 - HOUR
        if since < 0:
            return
        route = town.paths.route(town.road.way[0], here.HOME)
        there = self.visitor.follow(route, since, STAY) if route else True      # nobody is left hungry by a closed way
        if there and not self.given:
            meals = BRINGS * len(HOURS) * len(town.agents)
            town.meals.bring(meals)
            self.given, self.news = True, ("relief_came", meals)
        elif self.given and not self.visitor.here:
            self.day = None

    # --- saved games

    def pack(self):
        return [self.sent, self.day, self.given]

    def restore(self, saved):
        self.sent, self.day, self.given = saved
        if not 0 <= self.sent <= MOST:
            raise ValueError("Unknown help")
