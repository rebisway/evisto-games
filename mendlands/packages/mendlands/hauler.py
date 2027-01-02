"""The old lorry of the landfill. Once repaired, somebody drives it between the foot of the mountain and the place which sorts, or a storage area."""
import math

from .engines import EVENING, Engine

LOAD = 400              # kg
LOADING, TIPPING = 24, 8        # minutes
BESIDE = 5.5            # metres from the middle of a place to the lorry
WIDE = 4.               # metres from the edge of the mountain
LEAST = 60              # kg worth a journey


class Hauler(Engine):
    """Its phases: "parked", "heap", "load", "carry" and "dump"."""
    name = "hauler"
    needs, effort, away = 3, 260, 3.8
    fast = 4
    moves, digs = 4., 4.

    def __init__(self, town):
        super().__init__(town)
        self.hauling = True         # the player wants it to run
        self.held = 0               # kg in its bed
        self.carried = 0            # kg since the beginning

    def start(self):
        self.town.records["hauler"] += 1
        self.town.machines.news = "hauler_runs", 0

    # --- its round

    @property
    def target(self):
        """The place which needs its load most: what sorts by itself, a sorting area, then a storage area. None without room."""
        order = {"recycler": 0, "sorting": 1, "storage": 2}
        places = [place for place in self.town.yard.places if place.built and place.kind in order and place.room_for("mixed_waste") >= LEAST]
        return min(places, key=lambda place: (order[place.kind], -place.room_for("mixed_waste")), default=None)

    def face(self):
        """Where it is loaded: at the foot of the mountain, on the side it comes from."""
        mountain = self.town.mountain
        to = self.town.yard.depot.front
        from .land import here
        x, z, *_ = here.MOUNTAIN
        turn = math.atan2(to[0] - x, to[1] - z)
        for aside in (.5, -.5, .9, -.9, .2, 1.3, -1.3):
            point = mountain.foot(turn + aside, WIDE)
            if self.town.paths.far(point) < math.inf:
                return point
        return None

    @property
    def wanted(self):
        """Whether somebody should drive it now."""
        mountain = self.town.mountain
        return (self.works and self.able and self.hauling and not self.driver and not self.cared and self.town.hour < EVENING
                and (self.held > 0 or mountain.ordered and mountain.left > 0) and self.target is not None)

    def leave(self):
        if self.held:
            self.deliver()
        elif self.hauling and self.able and self.town.hour < EVENING and self.town.mountain.ordered and self.town.mountain.left > 0 and self.target and (face := self.face()):
            self.drive_to("heap", face)
        else:
            self.park()

    def deliver(self):
        target = self.target
        stand = target and self.beside(target.x, target.z, BESIDE)
        if stand:
            self.drive_to("carry", stand)
        else:
            self.park()

    def arrive(self):
        self.phase, self.wait = ("load", LOADING) if self.phase == "heap" else ("dump", TIPPING)

    def go_on(self):
        """It is full, or empty."""
        town = self.town
        if self.phase == "load":
            self.held = town.mountain.take(LOAD)
            town.mountain.spill(town, self.held, (self.x, self.z))
            self.deliver() if self.held else self.leave()
            return
        target = self.target
        kg = min(self.held, target.room_for("mixed_waste")) if target else 0
        if kg > 0:
            target.held["mixed_waste"] = target.held.get("mixed_waste", 0) + kg
            self.held -= kg
            self.carried += kg
        self.leave()

    # --- saved games

    def pack(self):
        return {**super().pack(), "hauling": self.hauling, "held": self.held, "carried": self.carried}

    def restore(self, saved):
        super().restore(saved)
        self.hauling, self.held, self.carried = saved["hauling"], saved["held"], saved["carried"]
