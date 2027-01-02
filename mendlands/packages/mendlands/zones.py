"""The closed zones of a land which was hurt. Nobody walks there: they are mapped from their edge, then a team from outside opens them, or they stay
closed behind a fence. One of them is a place of memory, which is only ever fenced. What the team does is not told: it comes, it stays a day, it leaves."""
import math

from .agents import WALK
from .callers import Caller
from .clock import MINUTES_PER_TICK
from .groundwork import Ground
from .land import here
from .market import TRADER

PRICE = 25              # credits for a visit, once those which are offered are used
OFFERED = 2             # visits which the region pays
HOUR = 8 * 60           # minute of the day when the team comes on the map
STAY = 6 * 60           # minutes spent at the edge of a zone
WOOD = 12               # kg of a fence
BESIDE = 2.6            # metres from a zone to who looks at it
UNKNOWN, KNOWN, ASKED, OPEN, KEPT = STATES = "unknown", "known", "asked", "open", "kept"


class Zones(Ground):
    name, kind, load = "zones", "scrap_wood", WOOD

    def __init__(self, town):
        super().__init__()
        self.town = town
        self.states = [UNKNOWN] * len(here.ZONES)
        self.fenced = set()         # those which are kept, once their fence stands
        self.visits = 0             # of the team so far
        self.coming = None          # [number of a zone, day of the visit]
        self.team = Caller(TRADER)
        self.stands = {}            # where one works at the edge of each, and the ways it was found for
        self.news = None

    @property
    def solid(self):
        """(x, z, radius) of what nobody goes through."""
        return tuple(zone for zone, state in zip(here.ZONES, self.states) if state != OPEN)

    def holds(self, x, z, margin=0.):
        """The number of the closed zone a point is in, or None."""
        return next((n for n, (a, b, r) in enumerate(here.ZONES) if self.states[n] != OPEN and math.dist((x, z), (a, b)) < r + margin), None)

    def near(self, x, z):
        """The number of the zone under a click, opened or not, or None."""
        return next((n for n, (a, b, r) in enumerate(here.ZONES) if math.dist((x, z), (a, b)) < r), None)

    # --- orders of the player

    def price(self):
        return 0 if self.visits + (self.coming is not None) < OFFERED else PRICE

    def refusal(self, number):
        """Why the team cannot be called for a zone, or None."""
        if number == here.MEMORIAL:
            return "zone_memorial"
        if self.states[number] == UNKNOWN:
            return "zone_not_mapped"
        if self.states[number] == OPEN:
            return "zone_is_open"
        if self.coming:
            return "zone_team_busy"
        return "zone_credits" if self.town.trade.credits < self.price() else None

    def call(self, number):
        """Have the team come. Why it cannot, or None."""
        if refused := self.refusal(number):
            return refused
        self.town.trade.credits -= self.price()
        minutes = self.town.minutes
        self.coming = [number, minutes // 1440 + (minutes % 1440 >= HOUR)]
        self.states[number] = ASKED
        self.changes += 1
        return None

    def keep(self, number, wanted=True):
        """Leave a zone closed behind a fence, or not any more. Whether it changed something."""
        if self.states[number] not in (KNOWN, KEPT) or (self.states[number] == KEPT) == wanted:
            return False
        self.states[number] = KEPT if wanted else KNOWN
        self.changes += 1
        return True

    # --- work of the inhabitants, always from outside

    def spot(self, number):
        known = self.town.paths.version, self.town.paths.closed
        if self.stands.get(number, (None, None))[1] != known:
            x, z, radius = here.ZONES[number]
            turn = math.atan2(here.HOME[0] - x, here.HOME[1] - z)
            around = ((x + (radius + BESIDE) * math.sin(turn + a), z + (radius + BESIDE) * math.cos(turn + a)) for k in range(12) for a in (.26 * k, -.26 * k))
            self.stands[number] = next((point for point in around if self.town.terrain.cell(*point) and self.town.paths.far(point) < math.inf), (x + radius + BESIDE, z)), known
        return self.stands[number][0]

    def tasks(self):
        for number, state in enumerate(self.states):
            if state == UNKNOWN:
                yield "survey", number
        for number, state in enumerate(self.states):
            if state == KEPT and number not in self.fenced:
                yield "spread", number

    def did(self, town, task, number):
        if task == "spread":
            self.fenced.add(number)
            self.news = "zone_fenced", number + 1
        else:
            self.states[number] = KNOWN
            self.news = "zone_mapped", sum(state != UNKNOWN for state in self.states)

    # --- the team

    def step(self, minutes):
        """One tick, which ends at this minute of the game. True when a zone has just been opened."""
        self.team.leave()
        if not self.coming:
            return False
        number, day = self.coming
        since = minutes - day * 1440 - HOUR
        if since < 0:
            return False
        route = self.town.paths.route(self.town.road.way[0], self.spot(number))
        if route:
            self.team.follow(route, since, STAY)
        long = route.length * MINUTES_PER_TICK / WALK if route else 0
        if since >= long + STAY and self.states[number] == ASKED:
            self.states[number] = OPEN
            self.visits += 1
            self.changes += 1
            self.news = "zone_opened", number + 1
            return True
        if self.states[number] == OPEN and not self.team.here:
            self.coming = None
        return False

    # --- figures

    @property
    def known(self):
        return sum(state != UNKNOWN for state in self.states)

    @property
    def opened(self):
        return sum(state == OPEN for state in self.states)

    @property
    def settled(self):
        """Zones which are open, or closed for good behind their fence."""
        return self.opened + len(self.fenced & {n for n, state in enumerate(self.states) if state == KEPT})

    @property
    def remembered(self):
        """Whether the place of memory is protected."""
        return bool(here.ZONES) and here.MEMORIAL in self.fenced and self.states[here.MEMORIAL] == KEPT

    # --- saved games

    def pack(self):
        return [self.ordered, list(self.states), sorted(self.fenced), self.visits, self.coming]

    def restore(self, saved):
        self.ordered, states, fenced, self.visits, self.coming = saved
        self.states, self.fenced = list(states), set(fenced)
        if len(self.states) != len(here.ZONES) or not set(self.states) <= set(STATES) or not self.fenced <= set(range(len(here.ZONES))):
            raise ValueError("Unknown zone")
