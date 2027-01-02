"""Conveyors: each leads from a place which gives something to a storage area, and carries by itself what the player lets through.
Two of them from a same place, each with its kind, sort what goes out."""
from collections import Counter
import math

from .clock import MINUTES_PER_TICK
from .groundwork import Spread

PIECE = 4.              # metres
METAL = 5               # kg of a piece
SHORTEST, LONGEST = 6., 60.         # metres
AN_HOUR = 300           # kg a belt carries
POWER = .5              # kW while it carries
FROM = "sorting", "recycler", "craft_shop", "mechanic", "garden", "market", "composter", "mill", "bakery"      # places it can begin at
CHOICES = "all", "scrap_metal", "scrap_wood", "board", "gravel", "organic_waste", "scrap_glass", "scrap_plastic", "vegetables", "compost", "grain", "flour", "bread"
INSIDE = 2.4            # metres from the middle of a place to its end
CLEAR = .5              # metres to what stands beside
CLICK = 4.              # metres around a place where a click means it
NEAR = 1.2              # the same around a belt


class Belt:
    def __init__(self, start, end, choice="all", done=0, carried=0):
        self.start, self.end, self.choice = start, end, choice
        self.done, self.carried = done, carried     # pieces which are fitted, and kg since the beginning
        self.busy = set()                           # pieces somebody fits
        self.moving = None                          # kind which is carried now
        long = math.dist((start.x, start.z), (end.x, end.z))
        self.heading = math.atan2(end.x - start.x, end.z - start.z)
        self.long = long - 2 * INSIDE

    def at(self, metres):
        """Point of the map at this length from the beginning."""
        away = INSIDE + metres
        return self.start.x + away * math.sin(self.heading), self.start.z + away * math.cos(self.heading)

    @property
    def pieces(self):
        return max(1, round(self.long / PIECE))

    @property
    def runs(self):
        return self.done >= self.pieces

    def middle(self, number):
        return self.at(self.long * (number + .5) / self.pieces)


class Fit(Spread):
    """Some metal to take from a place, then a piece of belt to fit."""
    kg = 30                 # of what hands sort in the same time

    def __init__(self, belts, belt, number, source, full=False):
        self.belts, self.belt, self.number, self.source, self.full = belts, belt, number, source, full
        self.kind, self.load = "scrap_metal", METAL
        x, z = belt.middle(number)
        side = 1.1
        self.shore, self.faces = source.front, (x, z)
        self.x, self.z = next((point for point in ((x + k * side * math.cos(belt.heading), z - k * side * math.sin(belt.heading)) for k in (1, -1)) if belts.town.paths.far(point) < math.inf), (x, z))

    def pack(self):
        return ["fit", self.belts.lines.index(self.belt), self.number, self.belts.town.yard.places.index(self.source), self.full]

    def begin(self):
        self.belt.busy.add(self.number)
        if not self.full:
            self.source.promise(self.kind, self.load)

    def give_up(self):
        self.belt.busy.discard(self.number)
        if self.full:
            self.source.held[self.kind] = self.source.held.get(self.kind, 0) + self.load
        else:
            self.source.keep(self.kind, self.load)

    def finish(self):
        self.belt.busy.discard(self.number)
        self.belt.done += 1
        self.belts.changes += 1


class Belts:
    def __init__(self, town):
        self.town = town
        self.lines = []
        self.carried = Counter()    # kg of each kind since the beginning
        self.changes = 0            # grows when what is drawn changes

    # --- orders of the player

    def place(self, x, z):
        """The place a click means, or None."""
        found = min((place for place in self.town.yard.places if place.built and place.kind in (*FROM, "storage")), key=lambda place: math.dist((place.x, place.z), (x, z)), default=None)
        return found if found and math.dist((found.x, found.z), (x, z)) < max(CLICK, max(found.plan.half) + .5) else None

    def refusal(self, start, end):
        """Why no belt can go from a place to another, or None."""
        if not start or start.kind not in FROM:
            return "belt_source"
        if not end or end.kind != "storage":
            return "belt_end"
        belt = Belt(start, end)
        if not SHORTEST <= belt.long <= LONGEST:
            return "belt_long"
        others = [circle for circle in self.town.solids if min(math.dist(circle[:2], (place.x, place.z)) for place in (start, end)) > max(*start.plan.half, *end.plan.half) + 1]
        points = [belt.at(belt.long * n / 60) for n in range(61)]
        if any(math.dist(point, (x, z)) < radius + CLEAR for point in points for x, z, radius in others):
            return "belt_blocked"
        if any(line.start is start and line.end is end for line in self.lines):
            return "belt_same"
        return None

    def lay(self, start, end):
        """Ask for a belt. Why it cannot be, or None."""
        refused = self.refusal(start, end)
        if not refused:
            self.lines.append(Belt(start, end))
            self.changes += 1
        return refused

    def remove(self, belt):
        """Take a belt back: its metal lies where it was."""
        town = self.town
        for agent in town.agents:
            if getattr(agent.item, "belt", None) is belt:
                town.release(agent)
                agent.route, agent.state = None, "stuck"        # chooses again at the next tick
        for number in range(belt.done):
            town.drop("scrap_metal", METAL, *belt.middle(number))
        self.lines.remove(belt)
        self.changes += 1

    def forget(self, place):
        """A place is gone, and the belts which led to it."""
        for belt in [belt for belt in self.lines if place in (belt.start, belt.end)]:
            self.remove(belt)

    def near(self, x, z):
        """The belt which passes there, or None."""
        return next((belt for belt in self.lines if any(math.dist(belt.at(belt.long * n / 40), (x, z)) < NEAR for n in range(41))), None)

    @property
    def steps(self):
        """The points no building may cover."""
        return [belt.at(belt.long * n / 20) for belt in self.lines for n in range(21)]

    # --- work of the inhabitants

    def to_fit(self):
        """The next piece to fit, or None."""
        for belt in self.lines:
            number = belt.done + len(belt.busy)
            if number >= belt.pieces:
                continue
            number = next(n for n in range(belt.done, belt.pieces) if n not in belt.busy)
            source = max((place for place in self.town.yard.places if place.built), key=lambda place: place.available("scrap_metal"))
            if source.available("scrap_metal") >= METAL and "scrap_metal" not in self.town.yard.for_filter:
                return Fit(self, belt, number, source)
        return None

    # --- time

    def step(self):
        """One tick: each belt carries what there is most of, as far as there is energy and room."""
        energy, hours = self.town.energy, MINUTES_PER_TICK / 60
        powered = energy.stock >= POWER * hours
        for place in self.town.yard.places:
            place.belted = powered and any(belt.start is place and belt.runs for belt in self.lines)
        for belt in self.lines:
            belt.moving = None
            if not belt.runs or not powered:
                continue
            kinds = [kind for kind in belt.start.held if kind != "mixed_waste"] if belt.choice == "all" else [belt.choice]
            kind = max(kinds, key=belt.start.available, default=None)
            kg = kind and min(round(AN_HOUR * hours), belt.start.available(kind), belt.end.room_for(kind))
            if not kg or kg < 0:
                continue
            belt.start.promise(kind, kg)
            belt.start.take(kind, kg)
            belt.end.held[kind] = belt.end.held.get(kind, 0) + kg
            belt.moving = kind
            belt.carried += kg
            self.carried[kind] += kg
            energy.use(POWER * hours)

    # --- figures

    @property
    def metres(self):
        """Of those which can carry."""
        return sum(belt.long for belt in self.lines if belt.runs)

    # --- saved games

    def pack(self):
        places = self.town.yard.places
        return [[[places.index(belt.start), places.index(belt.end), belt.choice, belt.done, belt.carried] for belt in self.lines], dict(self.carried)]

    def restore(self, saved):
        """After the places."""
        lines, carried = saved
        places = self.town.yard.places
        self.lines = [Belt(places[start], places[end], *kept) for start, end, *kept in lines]
        self.carried = Counter(carried)
        if any(belt.choice not in CHOICES or not 0 <= belt.done <= belt.pieces for belt in self.lines):
            raise ValueError("Unknown belt")
