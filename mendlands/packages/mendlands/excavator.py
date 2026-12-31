"""The old excavator: once repaired, somebody drives it to the basins the player has ordered, and it digs them faster than spades."""
import math

from . import basins
from .engines import EVENING, Engine

BITE = 9                    # effort of a basin done in a cycle: three buckets, 6 m³ in an hour
CYCLE = 12                  # minutes
STANDS = 7.5                # metres from the middle of a basin to the excavator
FREE = 6.                   # metres it keeps from the middle of the other ones


class Excavator(Engine):
    name = "excavator"
    needs = 5
    fast = 2
    moves, digs = 4., 10.

    def __init__(self, town):
        super().__init__(town)
        self.digging = True         # the player wants the basins dug with it
        self.basin = None           # the one it digs or goes to
        self.bite = 0               # effort under way
        self.moved = 0.             # m³ since the beginning

    def start(self):
        self.town.records["machines"] += 1
        self.town.machines.news = "excavator_runs", 0

    # --- where it digs

    def stand(self, basin):
        """The nearest place to dig a basin from, or None."""
        others = [(other.x, other.z) for other in self.town.terrain.basins if other is not basin]
        around = [(basin.x + away * math.sin(k * math.tau / 12), basin.z + away * math.cos(k * math.tau / 12)) for away in (STANDS, STANDS + .8) for k in range(12)]
        free = [point for point in around if self.town.paths.far(point) < math.inf and all(math.dist(point, other) > FREE for other in others)]
        return min(free, key=lambda point: math.dist(point, (self.x, self.z)), default=None)

    def next_basin(self):
        """The nearest basin with something left to dig, or None."""
        left = [basin for basin in self.town.terrain.basins if basin.done + basin.under_way < basin.effort and self.stand(basin)]
        return min(left, key=lambda basin: (basin is not self.basin, math.dist((basin.x, basin.z), (self.x, self.z))), default=None)

    @property
    def wanted(self):
        """Whether somebody should drive it now."""
        return self.works and self.able and self.digging and not self.driver and not self.cared and self.next_basin() is not None

    # --- a day of work

    def leave(self):
        basin = self.next_basin() if self.digging and self.able and self.town.hour < EVENING else None
        if basin is None:
            self.park()
            return
        self.basin = basin
        if STANDS - .5 < math.dist((self.x, self.z), (basin.x, basin.z)) < STANDS + 1.5:
            self.arrive()
        else:
            self.drive_to("way", self.stand(basin))

    def arrive(self):
        """Begin a cycle, unless spades have done the rest of the basin meanwhile."""
        basin = self.basin
        self.bite = min(BITE, basin.effort - basin.done - basin.under_way)
        if self.bite <= 0:
            self.bite = 0
            self.leave_again()
            return
        basin.under_way += self.bite
        self.heading = math.atan2(basin.x - self.x, basin.z - self.z)
        self.phase, self.wait = "dig", CYCLE

    def leave_again(self):
        self.basin = None
        self.leave()

    def go_on(self):
        """The cycle is over: the ground has moved by what was dug, no more."""
        basin, town = self.basin, self.town
        stage, stones = basin.stage, basins.STONES * basin.stage // basins.STAGES
        before = basin.done
        self.put_down()
        basin.build(self.bite)
        self.moved += basins.VOLUME * (basin.done - before) / basins.EFFORT
        self.bite = 0
        if basin.stage > stage:
            town.nature.dig(basin)
            town.drop("gravel", basins.STONES * basin.stage // basins.STAGES - stones, *self.beside(basin.x, basin.z, basins.REACH))
        self.leave()

    def put_down(self):
        if self.basin:
            self.basin.under_way -= self.bite

    def park(self):
        """What was in the bucket is still to be dug."""
        self.put_down()
        self.basin, self.bite = None, 0
        super().park()

    # --- saved games

    def pack(self):
        pits = self.town.terrain.basins
        return {**super().pack(), "digging": self.digging, "basin": pits.index(self.basin) if self.basin in pits else None, "bite": self.bite, "moved": self.moved}

    def restore(self, saved):
        super().restore(saved)
        self.digging, self.moved = saved["digging"], saved["moved"]
        if saved["basin"] is not None:
            self.basin, self.bite = self.town.terrain.basins[saved["basin"]], saved["bite"]
            self.basin.under_way += self.bite
        elif self.phase != "parked":        # its basin was given up meanwhile
            self.phase, self.route = "parked", None
