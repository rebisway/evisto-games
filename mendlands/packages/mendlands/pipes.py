"""Water brought by pipes: by itself where it goes down, with a hand pump or the motor pump where it has to climb. None is ever made."""
import math

from .basins import RADIUS, Basin
from .chores import Lay, Pump
from .pond import depth, near_pond
from .rainwater import Tank
from .watering import BARRELS, Barrels

LENGTH = 10.            # metres of a pipe made at the workshop
FLOW = 3.               # m³ in an hour, going down
DRIVEN = 1.               # m³ in an hour with the motor pump
PUMPED = .25            # m³ moved by somebody before looking for something else
VALVES = {"open": 0., "half": .5, "closed": 1.}      # of the valve of a pipe: part of its water which is kept
SIPHON = 2.             # metres above the water a pipe may pass over a bank
SPRAY = 6.              # metres watered around an open end
SPRINKLED = .02         # m³ it takes
NEAR = 2.5              # metres around the barrels or a tower where a click means them
SAME = 1.5              # metres between two clicks on a same place
ARM = 1.12              # metres between a pump and who works it
TALL = 1.1              # metres of the barrels


class Line:
    """A pipe from a water to another one, or to the plants around its end when `end` is None."""

    def __init__(self, source, end, points, pumped, done=0, pump=None, valve="open"):
        self.source, self.end, self.pumped = source, end, pumped
        self.points = [tuple(point) for point in points]
        self.done, self.under_way = done, 0     # pieces laid, and being laid
        self.busy = False                       # somebody pumps
        self.pump = pump                        # x, z and turn of the pump
        self.valve = valve                      # one of VALVES
        self.marks = [0.]
        for a, b in zip(self.points, self.points[1:]):
            self.marks.append(self.marks[-1] + math.dist(a, b))

    @property
    def long(self):
        return self.marks[-1]

    @property
    def pieces(self):
        return max(1, math.ceil(self.long / LENGTH - 1e-6))

    @property
    def spare(self):
        """m³ the valve lets out of the source. The pond never runs dry: only a closed valve keeps it."""
        if self.valve == "closed":
            return 0.
        source = self.source
        most = BARRELS if isinstance(source, Barrels) else source.holds if isinstance(source, Tank) else source.most if isinstance(source, Basin) else 0.
        return max(0., source.volume - VALVES[self.valve] * most)

    @property
    def laid(self):
        return self.done >= self.pieces

    def at(self, metres):
        """Point of the map at this length from the source."""
        for n, (a, b) in enumerate(zip(self.marks, self.marks[1:])):
            if metres <= b or n == len(self.marks) - 2:
                part = min(1., max(0., (metres - a) / ((b - a) or 1.)))
                (x, z), (u, v) = self.points[n:n + 2]
                return x + (u - x) * part, z + (v - z) * part

    def steps(self, step=1.):
        """Points at most `step` metres apart, both ends included."""
        count = max(1, math.ceil(self.long / step))
        return [self.at(self.long * n / count) for n in range(count + 1)]


class Pipes:
    def __init__(self, terrain, paths, watering, yard, motor=lambda: False, powered=lambda: True):
        self.motor, self.powered = motor, powered       # tell whether the old motor pump is repaired, and whether it can run
        self.terrain, self.paths, self.watering, self.yard = terrain, paths, watering, yard
        self.lines = []
        self.changes = 0            # grows when what is drawn changes
        self.brought = 0.           # m³ since the beginning
        self.moved = False          # a pump has changed the level of a basin since the last tick

    # --- what the player has

    @property
    def free(self):
        """Pieces of pipe made and not used by a line."""
        return self.yard.count("pipe") - sum(line.pieces for line in self.lines)

    @property
    def motored(self):
        """The line which the motor pump works: the oldest of those which climb, or None."""
        return next((line for line in self.lines if line.pumped), None) if self.motor() else None

    @property
    def free_pumps(self):
        return self.yard.count("pump") + self.motor() - sum(line.pumped for line in self.lines)

    @property
    def steps(self):
        """The points no building nor hollow may cover."""
        return [point for line in self.lines for point in line.steps()]

    @property
    def vessels(self):
        """The waters above the ground."""
        return [self.watering.barrels, *self.yard.tanks]

    # --- altitudes

    def vessel(self, x, z):
        """The water kept at a point of the map, or None."""
        for vessel in self.vessels:
            if math.dist((x, z), (vessel.x, vessel.z)) < NEAR:
                return vessel
        for basin in self.terrain.basins:
            if basin.dug and math.dist((x, z), (basin.x, basin.z)) < RADIUS:
                return basin
        return self.watering.pond if near_pond(x, z) and depth(self.terrain, x, z) > 0 else None

    def surface(self, source, most=False):
        """Altitude of a water, `most` being that of a full basin."""
        if isinstance(source, Barrels):
            return self.terrain.height(source.x, source.z) + TALL
        if isinstance(source, Tank):
            return source.tower.floor(self.terrain) + source.tower.outlet
        if isinstance(source, Basin):
            return source.brim if most else source.level
        return self.terrain.water

    def mouth(self, line):
        """Altitude the water has to reach at the end."""
        return self.top(line.end) if line.end else self.terrain.height(*line.points[-1])

    def top(self, vessel):
        """Altitude at which water comes into the barrels, a tower or a hollow."""
        if isinstance(vessel, Basin):
            return vessel.brim
        if isinstance(vessel, Tank):
            return vessel.tower.floor(self.terrain) + vessel.tower.inlet
        return self.terrain.height(vessel.x, vessel.z) + TALL

    def climbs(self, line):
        """Whether the water does not go to the end by itself, even from a full basin."""
        level = self.surface(line.source, True)
        return self.mouth(line) > level - .1 or max(self.terrain.height(*point) for point in line.steps()) > level + SIPHON

    # --- orders of the player

    def drawn(self, points, end=None):
        """The line through the clicked points, its ends being set in their water."""
        def inside(vessel, point, other):
            if vessel is None or vessel is self.watering.pond:
                return point
            away = (1. if vessel is self.watering.barrels else .25 if isinstance(vessel, Tank) else 1.4) / max(.1, math.dist((vessel.x, vessel.z), other))
            return vessel.x + (other[0] - vessel.x) * away, vessel.z + (other[1] - vessel.z) * away

        source = self.vessel(*points[0])
        points = [inside(source, points[0], points[1]), *points[1:-1], inside(end, points[-1], points[-2])]
        line = Line(source, end, points, False)
        line.pumped = self.climbs(line)
        return line

    def refusal(self, line, solids):
        """Why this line cannot be laid, or None."""
        if line.long < 2 or line.end is line.source:
            return "pipe_short"
        if line.end is self.watering.pond:
            return "pipe_pond"
        ends = [(vessel.x, vessel.z) for vessel in self.vessels if vessel in (line.source, line.end)]
        for point in line.steps(.5):
            if all(math.dist(point, end) > NEAR for end in ends) and any(math.dist(point, (x, z)) < radius for x, z, radius in solids):
                return "pipe_blocked"
        if line.pieces > self.free:
            return "pipe_lacking"
        if line.pumped and self.free_pumps < 1:
            return "pump_lacking"
        if any(self.stand(line, n) is None for n in range(line.pieces)) or line.pumped and not self.place_pump(line):
            return "far_away"
        return None

    def add(self, line):
        if line.pumped and not line.pump:
            line.pump = self.place_pump(line)
        self.lines.append(line)
        self.changes += 1

    def near(self, x, z, away=SAME):
        """The line which passes there, or None."""
        found = min(((math.dist(point, (x, z)), n) for n, line in enumerate(self.lines) for point in line.steps()), default=(math.inf, 0))
        return self.lines[found[1]] if found[0] < away else None

    def remove(self, line):
        self.lines.remove(line)
        self.changes += 1

    # --- work

    def beside(self, x, z, nearest=.8):
        """The nearest point somebody can reach around a place, or None."""
        for k in range(40):
            for turn in range(8):
                away, a = nearest + .5 * k, turn * math.tau / 8
                point = x + away * math.sin(a), z + away * math.cos(a)
                if self.terrain.cell(*point) and self.paths.far(point) < math.inf:
                    return point
        return None

    def stand(self, line, number):
        """Where one lays a piece."""
        return self.beside(*line.at((number + .5) * line.long / line.pieces))

    def place_pump(self, line):
        """(x, z, turn towards who works it): the first dry ground along the line."""
        for point in line.steps(.5)[1:]:
            if depth(self.terrain, *point) <= 0 and self.paths.far(point) < math.inf and (stand := self.beside(*point, ARM)):
                return *point, math.atan2(stand[0] - point[0], stand[1] - point[1])
        return None

    def to_lay(self):
        """The next piece to lay, or None."""
        for line in self.lines:
            if line.done + line.under_way < line.pieces and (stand := self.stand(line, line.done + line.under_way)):
                return Lay(self, line, *stand)
        return None

    def to_pump(self, plants):
        """The next pump to work, for thirsty `plants` or to fill something, or None."""
        motored = self.motored
        for line in self.lines:
            if line is not motored and line.pumped and line.laid and not line.busy and (line.end is None) == plants and self.wanted(line, PUMPED):
                if stand := self.beside(*line.pump[:2], ARM):
                    return Pump(self, line, *stand)
        return None

    # --- water

    def thirsty(self, line):
        return any(self.watering.thirsty(plant) and math.dist((plant.x, plant.z), line.points[-1]) < SPRAY for plant in self.watering.growing)

    def wanted(self, line, least=0.):
        """Whether there is water to bring, and use for it."""
        if line.end is None:
            return line.spare >= SPRINKLED and self.thirsty(line)
        return line.spare > least and line.end.room > least

    def runs(self, line):
        """Whether the water can go through by itself."""
        return line.laid and (self.powered() if line is self.motored else not line.pumped and self.surface(line.source) > self.mouth(line))

    def move(self, line, volume):
        """Bring at most this volume. True when the level of a basin has changed enough to be seen."""
        if not self.wanted(line):
            return False
        if line.end is None:
            self.watering.soak(line.points[-1], SPRAY)
            self.brought += SPRINKLED
            return bool(line.source.pour(-SPRINKLED))
        volume = min(volume, line.spare, line.end.room)
        self.brought += volume
        return any([line.source.pour(-volume), line.end.pour(volume)])

    def pump(self, line):
        """Somebody has worked a pump."""
        self.moved |= self.move(line, PUMPED)

    def flow(self, hours):
        """What goes down by itself or with the motor pump in this time. The same answer as move(), for the pumps too."""
        moved, self.moved = self.moved, False
        return any([moved, *(self.move(line, (DRIVEN if line.pumped else FLOW) * hours) for line in self.lines if self.runs(line))])

    @property
    def taps(self):
        """The open ends which water their plants without a bucket."""
        return [line.points[-1] for line in self.lines
                if line.end is None and line.spare >= SPRINKLED and (self.runs(line) or line.laid and line.pumped)]

    def state(self, line):
        """Name, in the texts, of what a line does."""
        if not line.laid:
            return "pipe_rises"
        if line.valve == "closed":
            return "pipe_closed"
        motored = line is self.motored
        least = PUMPED if line.pumped and line.end and not motored else .01
        if line.end and line.end.room <= least and not line.busy:
            return "pipe_full"
        if motored and not self.powered():
            return "pipe_no_power"
        if line.spare <= least < line.source.volume and not line.busy:
            return "pipe_keeps"
        if line.source.volume <= least and not line.busy or not line.pumped and not self.runs(line):
            return "pipe_dry"
        if line.end is None and not self.thirsty(line):
            return "pipe_rests"
        return "pipe_runs" if not line.pumped else "pipe_motor" if motored else "pipe_pumped" if line.busy else "pipe_waits"

    # --- saved games

    def pack(self):
        basins, tanks = self.terrain.basins, self.yard.tanks

        def name(vessel):
            if vessel in tanks:
                return ["tank", tanks.index(vessel)]
            return None if vessel is None else basins.index(vessel) if vessel in basins else "barrels" if vessel is self.watering.barrels else "pond"
        return [[name(line.source), name(line.end), line.points, line.pumped, line.done, line.pump, line.valve] for line in self.lines]

    def restore(self, saved):
        def vessel(name):
            if isinstance(name, list):
                return self.yard.tanks[name[1]]
            return name if name is None else {"barrels": self.watering.barrels, "pond": self.watering.pond}.get(name) or self.terrain.basins[name]
        for source, end, *more in saved:
            self.add(Line(vessel(source), vessel(end), *more))
            if self.lines[-1].valve not in VALVES:
                raise ValueError("Unknown valve")
