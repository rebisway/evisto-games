"""Puzzles of the mechanical world: gear trains, logic benches, conveyors, programmed automatons, clocks and cranes."""

from array import array
import math

from . import railway
from .building import FLOOR
from .finale import cuboid, ease
from .hoists import along, balanced, pulleys, rope, turned
from .mechanical import LANDING
from .models import GOLD, GREY
from .puzzles import WAYS, Pipes
from .surroundings import upload
from .realms_puzzles import reached
from .tasks import CHOICES, LEVELS, TURNS, Route, Spots, Task, closest, distance, near
from .voxels import CLOTHING, DARK, FLUID, FRAME, GREEN, GROUND, RED

Pipes.LOOK.update({"shaft": (.2, FRAME, GOLD), "rail": (.4, FRAME, GOLD)})
GAP = 3.4                    # from the cabin of the freight lift to its counterweight
SIZES = (8, 12, 16, 24)      # teeth of the wheels; eight teeth for each block of radius


class Grow(Spots):
    """A machine which grows at each press of its station, or at each part brought to it."""

    def __init__(self, goal, clue, solution, name, place, yaw=0., first=1, stay=True, spin=0., **options):
        """`place` is the foot of the machine, `first` its stage after one press; `stay` keeps it once complete."""
        super().__init__(goal, clue, solution, **options)
        self.name, self.place, self.yaw, self.first = name, place, yaw, first
        self.stay, self.spin = stay, spin         # turns per second once complete

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        stage = self.first-1+self.pressed
        if (current or self.stay) and stage > 0:
            brush.add(f"{self.name}{stage}", self.place, 1., (self.yaw/math.tau, 0, 0 if current else brush.clock*self.spin % 1.))


class Gearing(Task):
    """Wheels to choose on their axles until each one meshes with the next, from the motor to the output."""

    fields = ("teeth",)

    def __init__(self, goal, clue, solution, pegs, z, ratio=None, height=2.6, scale=1., **options):
        """`pegs` holds (x of the axle, teeth, whether the wheel is fixed), `ratio` the turns of the output for one of the motor."""
        super().__init__(goal, clue, solution, **options)
        self.pegs, self.z, self.ratio, self.height, self.scale = pegs, z, ratio, height, scale
        self.cells = [(math.floor(x), FLOOR, z) for x, _, _ in pegs]
        self.teeth = [teeth for _, teeth, _ in pegs]

    def gap(self, index):
        """Space between a wheel and the next one, in blocks: negative when they collide."""
        away = abs(self.pegs[index+1][0]-self.pegs[index][0])
        return away-self.scale*(self.teeth[index]+self.teeth[index+1])/8

    def done(self, story):
        return (all(abs(self.gap(index)) < .01 for index in range(len(self.pegs)-1))
                and (self.ratio is None or abs(self.teeth[0]/self.teeth[-1]-self.ratio) < .01))

    def loose(self):
        return [cell for cell, (_, _, fixed) in zip(self.cells, self.pegs) if not fixed]

    def target(self, story, position):
        wrong = [self.cells[index+way] for index in range(len(self.pegs)-1) if abs(self.gap(index)) > .01 for way in (0, 1)
                 if not self.pegs[index+way][2]]
        return closest(position, wrong or self.loose())

    def index(self, position):
        found = [index for index, cell in enumerate(self.cells) if not self.pegs[index][2] and near(position, cell)]
        return min(found, key=lambda index: distance(position, self.cells[index])) if found else None

    def dial(self, story, position):
        return None if self.index(position) is None else ("Wheel", ("Smaller", "Larger"))

    def turn(self, story, position, choice):
        index = self.index(position)
        if index is None:
            return False
        self.teeth[index] = SIZES[(SIZES.index(self.teeth[index])+(1 if choice else -1)) % len(SIZES)]
        return True

    def draw(self, story, brush, position, current):
        speed, nearby = .06, self.index(position) if current else None
        for index, ((x, _, fixed), teeth) in enumerate(zip(self.pegs, self.teeth)):
            if index:
                gap = self.gap(index-1)
                # A wheel which does not mesh stays still, and one which collides trembles.
                speed = -speed*self.teeth[index-1]/teeth if abs(gap) < .01 else 0.
            shake = .006*math.sin(brush.clock*40) if index and self.gap(index-1) < -.01 and current else 0.
            brush.add(f"wheel{teeth}", (x+.5, FLOOR+self.height, self.z+.25), self.scale,
                      (0, 0, (brush.clock*speed+(.5/teeth if index % 2 else 0.)+shake) % 1.))
            if current and not fixed:
                brush.symbol(self.cells[index], .7, "cycle", gold=index == nearby)
        if current and self.ratio:
            brush.row(self.cells[-1], self.height+2., [True]*round(self.ratio))


GATES = {"both": lambda a, b: a and b, "either": lambda a, b: a or b, "not": lambda a, b=False: not a, "pass": lambda a, b=False: a,
         "cross": lambda a, b: a != b}


class Logic(Task):
    """Gates to choose on a bench, then every case to test: the answers must repeat the golden row."""

    fields = ("gates", "passed")
    BEAT = .4

    def __init__(self, goal, clue, solution, inputs, slots, answer, board, **options):
        """`inputs` holds (cell, sign), `slots` (cell, gates to choose from, first one, numbers of its sources).

        Sources are counted from the inputs, then the slots; the last slot gives the answer.
        """
        super().__init__(goal, clue, solution, **options)
        self.inputs, self.slots, self.answer, self.board = inputs, slots, answer, board
        self.gates = [start for _, _, start, _ in slots]
        self.passed, self.case, self.wait, self.got = False, None, 0., []
        self.cases = [tuple(bool(number >> bit & 1) for bit in reversed(range(len(inputs)))) for number in range(2**len(inputs))]
        self.wanted = [bool(answer(*case)) for case in self.cases]

    def consoles(self):
        return [cell for cell, _ in self.inputs]+[slot[0] for slot in self.slots]+[self.board]

    def result(self, case, gates=None):
        values = list(case)
        for gate, (_, _, _, sources) in zip(gates or self.gates, self.slots):
            values.append(GATES[gate](*(values[source] for source in sources)))
        return values

    def done(self, story):
        return self.passed

    def right(self):
        return [self.result(case)[-1] for case in self.cases] == self.wanted

    def target(self, story, position):
        return self.board if self.right() else closest(position, [slot[0] for slot in self.slots])

    def index(self, position):
        return reached(position, [slot[0] for slot in self.slots])

    def dial(self, story, position):
        return None if self.index(position) is None else ("Gate", CHOICES)

    def turn(self, story, position, choice):
        index = self.index(position)
        if index is None:
            return False
        options = self.slots[index][1]
        self.gates[index] = options[(options.index(self.gates[index])+(1 if choice else -1)) % len(options)]
        self.case, self.got = None, []
        return True

    def use(self, story, position):
        if self.case is not None or self.passed or not near(position, self.board):
            return False
        self.case, self.wait, self.got = 0, self.BEAT, []
        return True

    def tick(self, story, position, dt):
        if self.case is None:
            return False
        self.wait -= dt
        if self.wait > 0:
            return False
        self.got.append(self.result(self.cases[self.case])[-1])
        if self.got[-1] != self.wanted[self.case]:
            self.case, story.message = None, "This answer differs from the golden row. Change a gate."
            return False
        self.case, self.wait = self.case+1, self.BEAT*(.5 if len(self.cases) > 8 else 1)
        if self.case == len(self.cases):
            self.case, self.passed = None, True
        return self.passed

    def draw(self, story, brush, position, current):
        values = self.result(self.cases[self.case or 0]) if self.case is not None else [False]*(len(self.inputs)+len(self.slots))
        places = [cell for cell, _ in self.inputs]+[slot[0] for slot in self.slots]
        for (cell, _, _, sources) in self.slots:
            for source in sources:
                wire(brush, places[source], cell, values[source] and current)
        wire(brush, places[-1], self.board, values[-1] and current)
        if not current:
            return
        for index, (cell, sign) in enumerate(self.inputs):
            brush.symbol(cell, 1.8, sign, gold=values[index])
        for gate, (cell, *_) in zip(self.gates, self.slots):
            brush.symbol(cell, 1.8, gate, gold=False)
        # Table of the cases: one row for each input, then the answers wanted and given.
        top = 2.5+.36*len(self.inputs)
        shift = -(len(self.cases)/2*min(.3, 2.4/len(self.cases))+.5)
        for index, (_, sign) in enumerate(self.inputs):
            brush.row(self.board, top-.36*index, [case[index] for case in self.cases])
        brush.symbol(self.board, 2.05, "check", side=shift)
        brush.row(self.board, 2.05, self.wanted)
        if self.got:
            brush.row(self.board, 1.6, self.got+[False]*(len(self.cases)-len(self.got)))


def wire(brush, start, end, lit):
    """Cable laid on the ground."""
    dx, dz = end[0]-start[0], end[2]-start[2]
    long = max(.5, math.hypot(dx, dz)-.9)
    material = GOLD if lit else DARK
    brush.shapes(("wire", round(long, 2), material), lambda: (((0, 0, 0), (.12, .1, long), material),),
                 (start[0]+.5+dx/2, start[1]+.05, start[2]+.5+dz/2), 1., math.atan2(dx, dz)/math.tau)


def plate(brush, cell, lit, wide=1.6):
    brush.shapes(("floor plate", wide, lit), lambda: (((0, .04, 0), (wide, .08, wide), GOLD if lit else GREY),
                                                      ((0, .09, 0), (wide-.3, .04, wide-.3), DARK)), (cell[0]+.5, cell[1], cell[2]+.5))


class Latch(Task):
    """A lamp which remembers: one plate lights it, it stays lit from afar, the other plate puts it out."""

    fields = ("stage",)
    guided = True
    AWAY = 6.

    def __init__(self, goal, clue, solution, on, off, lamp, **options):
        super().__init__(goal, clue, solution, **options)
        self.on, self.off, self.lamp, self.stage = on, off, lamp, 0

    def consoles(self):
        return [self.lamp]

    def done(self, story):
        return self.stage > 2

    def target(self, story, position):
        return self.on if self.stage == 0 else self.off

    def tick(self, story, position, dt):
        if (self.stage == 0 and distance(position, self.on) < 1.1 or self.stage == 1 and distance(position, self.on) > self.AWAY
                or self.stage == 2 and distance(position, self.off) < 1.1):
            self.stage += 1
            if self.stage == 1:
                story.message = "The lamp is lit. Walk away: does it remember?"
            return True
        return False

    def draw(self, story, brush, position, current):
        plate(brush, self.on, self.stage in (1, 2))
        plate(brush, self.off, self.stage > 2)
        if current:
            brush.symbol(self.on, 1.7, "sun", gold=self.stage == 0)
            brush.symbol(self.off, 1.7, "moon", gold=self.stage == 2)
            brush.symbol(self.lamp, 2., "lamp", gold=self.stage in (1, 2))


class Counter(Task):
    """Pulses to give by walking on a plate: one too many brings the count back to zero."""

    fields = ("count", "checked")

    def __init__(self, goal, clue, solution, plate_cell, board, wanted=3, **options):
        super().__init__(goal, clue, solution, **options)
        self.plate, self.board, self.wanted = plate_cell, board, wanted
        self.count, self.checked, self.pressed = 0, False, False

    def consoles(self):
        return [self.board]

    def done(self, story):
        return self.checked

    def target(self, story, position):
        return self.board if self.count == self.wanted else self.plate

    def use(self, story, position):
        if not near(position, self.board):
            return False
        if self.count != self.wanted:
            story.message = "The settings do not match yet."
            return False
        self.checked = True
        return True

    def tick(self, story, position, dt):
        away = distance(position, self.plate)
        if self.pressed:
            self.pressed = away < 1.4
        elif away < 1.:
            self.pressed = True
            self.count = (self.count+1) % (self.wanted+1)
            return True
        return False

    def draw(self, story, brush, position, current):
        plate(brush, self.plate, self.pressed and current)
        if current:
            brush.row(self.board, 2.2, [True]*self.wanted)
            brush.row(self.board, 1.7, [step < self.count for step in range(self.wanted)])


class Conveyor(Task):
    """Belts to turn until the pieces roll from the source to their containers."""

    fields = ("turns", "got")
    SPACING, SPEED, EVERY = 3, 2.8, 1.3

    def __init__(self, goal, clue, solution, at, belts, start, source, sinks, count=3, sorter=None, models=("crate", "crate"), **options):
        """`belts` maps places of a grid to their wanted quarter turns and `start` gives the first ones.

        `source` is the place before the first belt; `sinks` holds the place of each container.
        The belt `sorter` sends the second kind of pieces the other way.
        """
        super().__init__(goal, clue, solution, **options)
        self.places, self.ways = list(belts), list(belts.values())
        self.at, self.start, self.source, self.sinks = at, start, source, sinks
        self.count, self.sorter, self.models = count, sorter, models
        self.turns, self.got = list(start), [0]*len(sinks)
        self.items, self.wait, self.kind = [], .5, 0

    def cell(self, place):
        return self.at(place[0]*self.SPACING, place[1]*self.SPACING)

    def route(self, kind):
        """Places crossed by a piece, and whether the last one is its container."""
        path, place = [self.source, self.places[0]], self.places[0]
        seen, before = {place}, None
        while True:
            index = self.places.index(place)
            way = self.turns[index]
            if index == self.sorter and kind:
                way = (way+2) % 4
            if before is not None and (way+2) % 4 == before:
                return path, False
            place = place[0]+WAYS[way][0], place[1]+WAYS[way][1]
            if place not in self.places:
                if place in self.sinks:
                    path.append(place)
                    return path, place == self.sinks[min(kind, len(self.sinks)-1)]
                return path, False
            if place in seen:
                return path, False
            path.append(place)
            seen.add(place)
            before = way

    def done(self, story):
        return min(self.got) >= self.count

    def target(self, story, position):
        wrong = [self.cell(place) for place, turn, way in zip(self.places, self.turns, self.ways) if turn != way]
        return closest(position, wrong or [self.cell(self.places[-1])])

    def index(self, position):
        cells = [self.cell(place) for place in self.places]
        found = [index for index, cell in enumerate(cells) if near(position, cell)]
        return min(found, key=lambda index: distance(position, cells[index])) if found else None

    def dial(self, story, position):
        return None if self.index(position) is None else ("Conveyor", TURNS)

    def turn(self, story, position, choice):
        index = self.index(position)
        if index is None:
            return False
        self.turns[index] = (self.turns[index]+(1 if choice else -1)) % 4
        self.items, self.wait = [], .3
        return True

    def tick(self, story, position, dt):
        if distance(position, self.cell(self.places[0])) > 45:
            return False
        changed, kept, jam = False, [], False
        for kind, rolled in self.items:
            path, good = self.route(kind)
            end = (len(path)-1)*self.SPACING
            rolled += self.SPEED*dt
            if rolled < end:
                kept.append((kind, rolled))
            elif good:
                self.got[min(kind, len(self.got)-1)] += 1
                changed = True
            else:
                jam = True
                kept.append((kind, end))
        self.items = kept
        self.wait -= dt
        if self.wait <= 0 and not jam:
            self.items.append((self.kind, 0.))
            self.wait = self.EVERY
            self.kind = 1-self.kind if len(self.sinks) > 1 else 0
        return changed

    def draw(self, story, brush, position, current):
        nearby = self.index(position) if current else None
        for index, (place, turn) in enumerate(zip(self.places, self.turns)):
            cell = self.cell(place)
            brush.model("conveyor", cell, yaw=math.tau*turn/4)
            if index == self.sorter:
                brush.symbol(cell, 1.5, "eye")
            if current:
                # Chevrons run in the direction of the belt.
                a, b = WAYS[turn]
                for step in range(2):
                    share = (brush.clock*.9+step*.5) % 1.-.5
                    brush.shapes(("chevron",), lambda: (((0, 0, .1), (.14, .05, .3), GOLD), ((.17, 0, -.05), (.2, .05, .16), GOLD),
                                                        ((-.17, 0, -.05), (.2, .05, .16), GOLD)),
                                 (cell[0]+.5+a*share*2.6, cell[1]+.41, cell[2]+.5+b*share*2.6), 1., turn/4)
                if index == nearby:
                    brush.arrow(cell, 1.25, turn/4, True)
        x, y, z = self.cell(self.source)
        brush.shapes(("hopper",), lambda: (((0, .9, 0), (1.5, .8, 1.5), FRAME), ((0, 1.4, 0), (1.9, .2, 1.9), GOLD)), (x+.5, y, z+.5))
        for sink, model, got in zip(self.sinks, self.models, self.got):
            cell = self.cell(sink)
            brush.shapes(("container",), lambda: (((0, .1, 0), (1.9, .2, 1.9), FRAME), ((.9, .5, 0), (.12, .8, 1.9), RED),
                                                  ((-.9, .5, 0), (.12, .8, 1.9), RED), ((0, .5, .9), (1.9, .8, .12), RED),
                                                  ((0, .5, -.9), (1.9, .8, .12), RED)), (cell[0]+.5, cell[1], cell[2]+.5))
            if got or not current:
                brush.model(model, cell, 1.6)
            if current:
                brush.row(cell, 1.8, [step < got for step in range(self.count)])
        if not current:
            # The line goes on for ever once it is right.
            end = (len(self.route(0)[0])-1)*self.SPACING
            self.items = [(kind, (brush.clock*self.SPEED+4.*step) % end) for step, kind in
                          enumerate([0, 1]*3 if len(self.sinks) > 1 else [0]*4)]
        for kind, rolled in self.items:
            path, _ = self.route(kind)
            step = min(int(rolled/self.SPACING), len(path)-2)
            share = min(1., rolled/self.SPACING-step)
            (a, _, c), (d, _, f) = self.cell(path[step]), self.cell(path[step+1])
            brush.add(self.models[min(kind, len(self.models)-1)], (a+.5+(d-a)*share, FLOOR+.38, c+.5+(f-c)*share), .9)


class Boiler(Task):
    """Pressure which follows the valve late: open it little by little, then hold the green zone."""

    fields = ("value", "speed", "valve", "held")
    LOW, HIGH, LIMIT, SECONDS = 5., 6., 8., 6.

    def __init__(self, goal, clue, solution, cell, **options):
        super().__init__(goal, clue, solution, **options)
        self.cell, self.value, self.speed, self.valve, self.held = cell, 0., 0., 0, 0.

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return self.held >= self.SECONDS

    def target(self, story, position):
        return self.cell

    def dial(self, story, position):
        return ("Valve", LEVELS) if near(position, self.cell) else None

    def turn(self, story, position, choice):
        valve = max(0, min(8, self.valve+(1 if choice else -1)))
        if not near(position, self.cell) or valve == self.valve:
            return False
        self.valve = valve
        return True

    def tick(self, story, position, dt):
        self.speed += ((self.valve*1.1-self.value)*1.2-self.speed*.62)*dt
        self.value = max(0., self.value+self.speed*dt)
        if self.value > self.LIMIT:
            self.valve, self.held, story.message = 0, 0., "The safety valve opens: let the pressure rise more slowly."
            return True
        self.held = self.held+dt if self.LOW <= self.value <= self.HIGH else 0.
        return self.done(story)

    def draw(self, story, brush, position, current):
        if not current:
            return
        value = round(self.value*4)/4
        at, turn = brush.side(self.cell, 1.2)

        def parts():
            yield (0, 1., .06), (.7, 2.1, .06), CLOTHING
            yield (0, (self.LOW+self.HIGH)*.1, .02), (.62, .2, .06), GREEN
            yield (0, (self.LIMIT+9.5)*.1, .02), (.62, .3, .06), RED
            yield (0, value*.2, -.03), (.74, .06, .1), DARK
        brush.shapes(("pressure", value), parts, at, 1., turn)
        brush.row(self.cell, 3.5, [index < self.valve for index in range(8)])
        if self.held:
            brush.row(self.cell, 3.9, [self.held*5 > self.SECONDS*index for index in range(5)])


class Winch(Task):
    """A load to wind up faster than it comes down."""

    fields = ("wound", "locked")

    def __init__(self, goal, clue, solution, cell, turns, fall, show=None, rows=(), **options):
        """`show` draws the load from the brush and its share of the way up; `rows` holds the blocks of a shutter, from the ground."""
        super().__init__(goal, clue, solution, **options)
        self.cell, self.turns, self.fall, self.show = cell, turns, fall, show
        self.rows, self.open = rows, 0
        self.wound, self.locked, self.shown = 0., False, 0.

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return self.locked

    def target(self, story, position):
        return self.cell

    def use(self, story, position):
        if self.locked or not near(position, self.cell):
            return False
        self.wound += 1.
        self.locked = self.wound >= self.turns
        self.apply(story)
        return True

    def tick(self, story, position, dt):
        self.wound = max(0., self.wound-self.fall*dt)
        self.apply(story)
        return False

    def apply(self, story):
        """The rows of the shutter go up one after the other."""
        level = len(self.rows) if self.locked else int(self.wound/self.turns*len(self.rows))
        for index in range(min(level, self.open), max(level, self.open)):
            for cell in self.rows[index]:
                if level > self.open:
                    story.world.set(cell, None)
                else:
                    story.world.restore(cell)
        self.open = level

    def draw(self, story, brush, position, current):
        self.shown += (self.wound-self.shown)*.2
        brush.shapes(("winch drum",), lambda: (((0, 1.25, 0), (.5, .5, 1.), FRAME), ((0, 1.25, .62), (.9, .12, .1), GOLD),
                                               ((.4, 1.25, .8), (.1, .1, .4), RED)), (self.cell[0]+.5, self.cell[1], self.cell[2]+.5))
        if current:
            brush.row(self.cell, 2.3, [step < self.wound for step in range(self.turns)])
        if self.show and not self.locked:
            self.show(brush, self.shown/self.turns)


class Needle(Task):
    """A needle which sweeps a dial: press when it crosses the golden mark, several times."""

    fields = ("count",)
    WIDE = .3

    def __init__(self, goal, clue, solution, cell, wanted, speed=1.7, show=None, **options):
        super().__init__(goal, clue, solution, **options)
        self.cell, self.wanted, self.speed, self.show = cell, wanted, speed, show
        self.count, self.time = 0, 0.

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return self.count >= self.wanted

    def target(self, story, position):
        return self.cell

    def swing(self):
        return math.sin(self.time*self.speed)

    def use(self, story, position):
        if self.done(story) or not near(position, self.cell):
            return False
        if abs(self.swing()) > self.WIDE:
            self.count, story.message = max(0, self.count-1), "Too early or too late: wait for the golden mark."
            return True
        self.count += 1
        return True

    def tick(self, story, position, dt):
        self.time += dt
        return False

    def draw(self, story, brush, position, current):
        if self.show:
            self.show(brush, self.count/self.wanted)
        if not current:
            return
        at, turn = brush.side(self.cell, 2.)
        brush.shapes(("needle dial",), lambda: (((0, .3, .1), (2.2, 1.3, .06), CLOTHING), ((0, .75, .04), (.46, .3, .06), GOLD),
                                                ((0, -.36, .1), (2.3, .1, .1), GOLD), ((0, .96, .1), (2.3, .1, .1), GOLD)), at, 1., turn)
        brush.shapes(("needle",), lambda: (((0, .5, 0), (.08, 1., .05), RED), ((0, 0, 0), (.2, .2, .08), DARK)),
                     (at[0], at[1]-.25, at[2]), 1., turn)
        brush.draws[-1]["turn"] = (turn, 0, self.swing()*.17)
        brush.row(self.cell, 3.4, [step < self.count for step in range(self.wanted)])


class Carry(Task):
    """Pieces to take one by one from a place to another."""

    fields = ("moved", "held")

    def __init__(self, goal, clue, solution, source, place, count, model, result=None, **options):
        """`result` is the model of the pile at the place, if it differs."""
        super().__init__(goal, clue, solution, **options)
        self.source, self.place, self.count, self.model, self.result = source, place, count, model, result or model
        self.moved, self.held = 0, False

    def consoles(self):
        return []

    def done(self, story):
        return self.moved >= self.count

    def target(self, story, position):
        return self.place if self.held else self.source

    def use(self, story, position):
        if self.done(story) or not near(position, self.target(story, position)):
            return False
        self.moved += self.held
        self.held = not self.held
        return True

    def draw(self, story, brush, position, current):
        for index in range(min(5, self.moved)):
            brush.model(self.result, self.place, .7, index*1.3, .32*index)
        if not current:
            return
        brush.model(self.model, self.source)
        brush.frame(self.target(story, position))
        brush.row(self.place, 2.4, [step < self.moved for step in range(self.count)])
        if self.held:
            x, y, z = position
            away = math.atan2(self.place[0]+.5-x, self.place[2]+.5-z)
            brush.add(self.model, (x+.95*math.sin(away), y+.75, z+.95*math.cos(away)), .6, (away/math.tau, 0, 0))


STEPS = ("up", "turn left", "turn right")


class Program(Task):
    """An automaton on a board of plates: write its steps, then start it."""

    fields = ("steps", "passed")
    PLATE, BEAT = 2, .5

    def __init__(self, goal, clue, solution, corner, size, start, goals, walls, desk, home=None, limit=15, model="crate", **options):
        """`start` is (x, z, quarter turn). The automaton must cross every goal, and stop at `home` if there is one."""
        super().__init__(goal, clue, solution, **options)
        self.corner, self.size, self.start, self.goals, self.walls = corner, size, start, goals, walls
        self.desk, self.home, self.limit, self.model = desk, home, limit, model
        self.steps, self.passed = [], False
        self.reset()

    def reset(self):
        self.place, self.before, self.taken = self.start, self.start, []
        self.line, self.wait = None, 0.

    def consoles(self):
        return [self.desk]

    def done(self, story):
        return self.passed

    def target(self, story, position):
        return self.desk

    def dial(self, story, position):
        return ("Program", ("Forward", "Turn left", "Turn right", "Erase")) if near(position, self.desk) and self.line is None else None

    def turn(self, story, position, choice):
        if not near(position, self.desk) or self.line is not None or self.passed:
            return False
        if choice == 3:
            self.steps = self.steps[:-1]
        elif len(self.steps) < self.limit:
            self.steps = [*self.steps, choice]
        else:
            story.message = "The program is full."
            return False
        self.reset()
        return True

    def moved(self, place, step):
        """Place after a step, or None against a wall."""
        x, z, way = place
        if step:
            return x, z, (way+(1 if step == 1 else -1)) % 4
        x, z = x+WAYS[way][0], z+WAYS[way][1]
        return None if not (0 <= x < self.size and 0 <= z < self.size) or (x, z) in self.walls else (x, z, way)

    def outcome_of(self, steps):
        """Goals crossed and last place, or None after a collision."""
        place, taken = self.start, set()
        for step in steps:
            place = self.moved(place, step)
            if place is None:
                return None
            if place[:2] in self.goals:
                taken.add(place[:2])
        return taken, place

    def use(self, story, position):
        if not near(position, self.desk) or self.line is not None or self.passed:
            return False
        if not self.steps:
            story.message = "Write the steps first."
            return False
        self.reset()
        self.line, self.wait = 0, self.BEAT
        return True

    def tick(self, story, position, dt):
        if self.line is None:
            return False
        self.wait -= dt
        if self.wait > 0:
            return False
        self.wait, self.before = self.BEAT, self.place
        if self.line >= len(self.steps):
            good = len(self.taken) == len(self.goals) and (self.home is None or self.place[:2] == self.home)
            self.line = None
            if good:
                self.passed = True
            else:
                self.reset()
                story.message = "The automaton has not finished its work. Change the program."
            return good
        following = self.moved(self.place, self.steps[self.line])
        if following is None:
            self.reset()
            story.message = "The automaton bumps into an obstacle and comes back."
            return False
        self.place = following
        if following[:2] in self.goals and following[:2] not in self.taken:
            self.taken.append(following[:2])
        self.line += 1
        return False

    def spot(self, x, z):
        a, b, c = self.corner
        return a+(x+.5)*self.PLATE, b, c+(z+.5)*self.PLATE

    def draw(self, story, brush, position, current):
        if not current:                          # the next program uses the same board
            return
        for x in range(self.size):
            for z in range(self.size):
                home = (x, z) == self.home
                a, b, c = self.spot(x, z)
                brush.shapes(("board plate", home, (x+z) % 2), lambda: (((0, .03, 0), (1.9, .06, 1.9), GOLD if home else FRAME if (x+z) % 2 else GREY),
                                                                        ((0, .05, 0), (1.6, .06, 1.6), DARK if home else GREY)), (a, b, c))
        for x, z in self.walls:
            brush.shapes(("board wall",), lambda: (((0, .5, 0), (1.7, 1., 1.7), FRAME), ((0, 1.05, 0), (1.8, .12, 1.8), RED)), self.spot(x, z))
        for goal in self.goals:
            if goal not in self.taken and not self.passed:
                a, b, c = self.spot(*goal)
                if self.model:
                    brush.add(self.model, (a, b+.1, c))
                else:
                    brush.add("goal", (a, b, c), .8)
        x, z, way = self.place if not self.passed else (*(self.home or self.goals[-1]), 0)
        if self.line is not None:
            share = ease(1-self.wait/self.BEAT*1.2)
            u, v, former = self.before
            turned = math.remainder(way-former, 4)
            x, z, way = u+(x-u)*share, v+(z-v)*share, former+turned*share
        a, b, c = self.spot(x, z)
        walking(brush, (a, b+.06, c), way*math.pi/2, brush.clock if self.line is not None else None)
        for index, step in enumerate(self.steps):
            row, column = divmod(index, 5)
            brush.symbol(self.desk, 4.-row*.85, STEPS[step], gold=index == (self.line or 0)-1, side=(column-2)*.85)
        if len(self.steps) < self.limit:
            row, column = divmod(len(self.steps), 5)
            brush.symbol(self.desk, 4.-row*.85, "one", gold=True, side=(column-2)*.85)


def walking(brush, place, yaw, pace, stage=3, scale=1.):
    """An automaton; its legs move with `pace`, a time, or stay still with None."""
    x, y, z = place
    bob = 0. if pace is None else abs(math.sin(pace*9))*.05
    brush.add(f"automaton{stage}", (x, y+bob*scale, z), scale, (yaw/math.tau, 0, 0))
    sn, cs = math.sin(yaw), math.cos(yaw)
    for side in (-.28, .28):
        swing = 0. if pace is None else math.sin(pace*9)*.09*math.copysign(1, side)
        brush.add("automaton leg", (x+cs*side*scale, y+.56*scale, z-sn*side*scale), scale, (yaw/math.tau, swing, 0))


def crossed(a, b, c, d):
    """Whether two segments of the ground plan cross each other."""
    def side(p, q, r):
        return (q[0]-p[0])*(r[2]-p[2])-(q[2]-p[2])*(r[0]-p[0])
    return side(a, b, c)*side(a, b, d) < 0 and side(c, d, a)*side(c, d, b) < 0


class Crew(Task):
    """Jobs to share between two automatons, whose ways must never cross."""

    fields = ("values",)
    COLORS = GREEN, FLUID

    def __init__(self, goal, clue, solution, homes, jobs, **options):
        super().__init__(goal, clue, solution, **options)
        self.homes, self.jobs = homes, jobs
        self.values = [0]*len(jobs)

    def consoles(self):
        return self.jobs

    def clashes(self, values=None):
        """Jobs whose way crosses one of the other automaton."""
        values = values or self.values
        return {index for index, a in enumerate(values) for other, b in enumerate(values)
                if a != b and crossed(self.homes[a], self.jobs[index], self.homes[b], self.jobs[other])}

    def good(self, values):
        return sum(values)*2 == len(values) and not self.clashes(values)

    def done(self, story):
        return self.good(self.values)

    def target(self, story, position):
        return closest(position, self.jobs)

    def dial(self, story, position):
        return None if reached(position, self.jobs) is None else ("Automaton", CHOICES)

    def turn(self, story, position, choice):
        index = reached(position, self.jobs)
        if index is None:
            return False
        self.values[index] = 1-self.values[index]
        return True

    def draw(self, story, brush, position, current):
        clashes = self.clashes() if current else ()
        for number, (cell, color) in enumerate(zip(self.homes, self.COLORS)):
            work = [job for job, value in zip(self.jobs, self.values) if value == number]
            at, yaw, pace = (cell[0]+.5, cell[1], cell[2]+.5), 0., None
            if not current and work:
                # They take their jobs in turn, one free way after the other.
                turn, share = divmod(brush.clock*.12+number*.5, 1.)
                job = work[int(turn) % len(work)]
                go = 1-abs(2*share-1)
                yaw = math.atan2(job[0]-cell[0], job[2]-cell[2])+(math.pi if share > .5 else 0.)
                at, pace = tuple(a+(b+.5-a)*go*.85 for a, b in zip(at, (job[0], cell[1]-.5, job[2]))), brush.clock
            walking(brush, at, yaw, pace)
            if current:
                brush.shapes(("crew mark", color), lambda: (((0, 0, 0), (.5, .5, .5), color),), (cell[0]+.5, cell[1]+2.9, cell[2]+.5))
        if not current:
            return
        for index, (job, value) in enumerate(zip(self.jobs, self.values)):
            home, color = self.homes[value], RED if index in clashes else self.COLORS[value]
            dx, dz = job[0]-home[0], job[2]-home[2]
            long = math.hypot(dx, dz)-1.
            brush.shapes(("crew way", round(long, 2), color), lambda: (((0, 0, 0), (.16, .08, long), color),),
                         (home[0]+.5+dx/2, home[1]+.08, home[2]+.5+dz/2), 1., math.atan2(dx, dz)/math.tau)
            brush.shapes(("crew mark", color), lambda: (((0, 0, 0), (.5, .5, .5), color),), (job[0]+.5, job[1]+1.8, job[2]+.5))


class Clocks(Task):
    """Wheels to bring to one speed, then to hold back until their hands follow the golden one."""

    fields = ("speeds", "phases", "time")
    PACE, CLOSE = .028, .06

    def __init__(self, goal, clue, solution, wheels, wanted, model=None, scale=1., **options):
        """`wheels` holds (cell, first speed, first phase, shift from the golden hand) in turns."""
        super().__init__(goal, clue, solution, **options)
        self.cells = [wheel[0] for wheel in wheels]
        self.speeds, self.phases = [wheel[1] for wheel in wheels], [wheel[2] for wheel in wheels]
        self.shifts, self.wanted, self.model, self.scale = [wheel[3] for wheel in wheels], wanted, model, scale
        self.time, self.braked = 0., [False]*len(wheels)

    def consoles(self):
        return self.cells

    def leader(self, index):
        return self.time*self.wanted*self.PACE+self.shifts[index]

    def apart(self, index):
        return abs(math.remainder(self.phases[index]-self.leader(index), 1.))

    def right(self, index):
        return self.speeds[index] == self.wanted and not self.braked[index] and self.apart(index) < .01

    def done(self, story):
        return all(self.right(index) for index in range(len(self.cells)))

    def target(self, story, position):
        wrong = [cell for index, cell in enumerate(self.cells) if not self.right(index)]
        return closest(position, wrong or self.cells)

    def dial(self, story, position):
        return None if reached(position, self.cells) is None else ("Speed", LEVELS)

    def turn(self, story, position, choice):
        index = reached(position, self.cells)
        if index is None:
            return False
        self.speeds[index] = max(1, min(8, self.speeds[index]+(1 if choice else -1)))
        return True

    def use(self, story, position):
        index = reached(position, self.cells)
        if index is None:
            return False
        self.braked[index] = not self.braked[index]
        if self.braked[index]:
            story.message = "The wheel waits. Release it when the golden hand comes by."
        elif self.apart(index) < self.CLOSE:
            self.phases[index] = self.leader(index)
        return True

    def tick(self, story, position, dt):
        self.time += dt
        for index, (speed, braked) in enumerate(zip(self.speeds, self.braked)):
            if not braked:
                self.phases[index] += dt*speed*self.PACE
        return False

    def draw(self, story, brush, position, current):
        for index, cell in enumerate(self.cells):
            phase = self.phases[index] if current else brush.clock*self.wanted*self.PACE+self.shifts[index]
            x, y, z = cell[0]+.5, cell[1]+2.7, cell[2]+.5
            if self.model:
                brush.add(self.model, (x, y+self.scale-1., z-1.2), self.scale, (0, 0, phase % 1.))
            if current:
                at, turn = brush.side(cell, 2.4, .6)
                brush.shapes(("clock face",), lambda: (((0, 0, .1), (1.5, 1.5, .06), CLOTHING),
                                                       *(((math.sin(math.tau*step/8)*.66, math.cos(math.tau*step/8)*.66, .04), (.1, .1, .06), DARK)
                                                         for step in range(8))), at, 1., turn)
                for name, long, color, share in (("gold", .62, GOLD, self.leader(index)), ("red", .5, RED, phase)):
                    brush.shapes(("clock hand", name), lambda: (((0, long/2, 0 if name == "red" else .04), (.1, long, .04), color),), at, 1., turn)
                    brush.draws[-1]["turn"] = (turn, 0, share % 1.)
                brush.row(cell, 3.75, [True]*self.wanted)
                brush.row(cell, 3.4, [False]*self.speeds[index])


SIGNS = ("one", "two", "three", "four", "five", "six")


def elevator(brush, at):
    """Cabin of the freight lift, and the counterweight which goes down when it goes up."""
    brush.add("cage", at)
    x, y, z = at
    top, last = GROUND+LANDING+6.5, GROUND+LANDING+1
    over = (x, top, z), (x-GAP, top, z)
    brush.draws.extend(balanced(brush.ui, brush.hoists, brush.models, "elevator", (x, y+2.86, z), over,
                                (x-GAP, FLOOR+.8+last-y, z), at))
    mesh = upload(brush.ui, brush.models, "hoist pulleys", lambda vertices: pulleys(vertices, GAP))
    brush.draws.append({"mesh": mesh, "at": over[0]})


class Crane(Task):
    """Parts to lift and to set on their numbered marks: the arm turns, the hook goes near or far."""

    fields = ("angle", "reach", "hooked", "placed")
    ANGLES, NEAR, FAR = 16, 3, 9
    TIP, TOP = 7.2, 1.6      # height of the end of the arm, and of the hook over the foot of a part
    IDLE, LOADED, LOW = 5.3, 4.3, 5.6        # lengths of the rope
    PACE, WIND, CALM = 4., 3., 1.1           # speeds of the arm and of the winch, and how fast the load settles

    def __init__(self, goal, clue, solution, desk, pivot, parts, marks, model="giant part", **options):
        """`parts` and `marks` hold (sixteenth of a turn, blocks from the mast)."""
        super().__init__(goal, clue, solution, **options)
        self.desk, self.pivot, self.parts, self.marks, self.model = desk, pivot, parts, marks, model
        self.angle, self.reach, self.hooked, self.placed = 0, 5, None, []
        self.seen = [0., 5.]
        self.rope, self.carried, self.job = self.IDLE, None, None        # what is seen: the part follows the hook

    def consoles(self):
        return [self.desk]

    def done(self, story):
        return len(self.placed) == len(self.parts)

    def target(self, story, position):
        return self.desk

    def dial(self, story, position):
        return ("Crane", ("Turn left", "Turn right", "Closer", "Farther")) if near(position, self.desk) else None

    def turn(self, story, position, choice):
        if not near(position, self.desk):
            return False
        if choice < 2:
            self.angle = (self.angle+(1 if choice == 0 else -1)) % self.ANGLES
        else:
            self.reach = max(self.NEAR, min(self.FAR, self.reach+(1 if choice == 3 else -1)))
        return True

    def use(self, story, position):
        if not near(position, self.desk) or self.done(story):
            return False
        here = self.angle, self.reach
        if self.hooked is None:
            found = [index for index, place in enumerate(self.parts) if tuple(place) == here and index not in self.placed]
            if not found:
                story.message = "The hook is not over a part."
                return False
            self.hooked = found[0]
            return True
        if here not in self.marks:
            story.message = "The hook is not over a mark."
            return False
        if self.marks.index(here) != self.hooked:
            story.message = "The number of this mark is not the one of the part."
            return False
        self.placed, self.hooked = [*self.placed, self.hooked], None
        return True

    def tick(self, story, position, dt):
        most = self.PACE*dt
        side = most*self.ANGLES/math.tau/self.seen[1]
        self.seen[0] += max(-side, min(side, math.remainder(self.angle-self.seen[0], self.ANGLES)*min(1., 5*dt)))
        self.seen[1] += max(-most, min(most, (self.reach-self.seen[1])*min(1., 5*dt)))
        return False

    def spot(self, angle, reach):
        x, y, z = self.pivot
        turn = math.tau*angle/self.ANGLES
        return x+.5+reach*math.sin(turn), y, z+.5+reach*math.cos(turn)

    def draw(self, story, brush, position, current):
        x, y, z = self.pivot
        brush.add("crane mast", (x+.5, y, z+.5))
        turn = self.seen[0]/self.ANGLES % 1.
        brush.add("crane arm", (x+.5, y+7.3, z+.5), 1., (turn, 0, 0))
        a, b, c = self.spot(*self.seen)
        if current:
            self.swing(brush, (a, b+self.TIP, c), turn)
        for index, place in enumerate(self.parts):
            if index != self.carried or not current:
                spot = self.spot(*(self.marks[index] if index in self.placed else place))
                brush.add(self.model, spot)
                if current and index not in self.placed:
                    brush.symbol((spot[0]-.5, spot[1], spot[2]-.5), 2.1, SIGNS[index], gold=False)
        for index, place in enumerate(self.marks):
            spot = self.spot(*place)
            if index not in self.placed:
                brush.shapes(("crane mark",), lambda: (((0, .03, 0), (2., .06, 1.5), GOLD), ((0, .05, 0), (1.7, .06, 1.2), DARK)), spot)
                if current:
                    brush.symbol((spot[0]-.5, spot[1], spot[2]-.5), 1.1, SIGNS[index], gold=index == self.hooked)


    def swing(self, brush, tip, turn):
        """The hook on its rope, with the part it carries."""
        ui, hoists, here = brush.ui, brush.hoists, (self.angle, self.reach)
        length = self.IDLE if self.carried is None else self.LOADED
        if self.carried == self.hooked:
            self.job = None
        else:                                    # it goes down to take or to leave a part
            self.job = self.job or here
            length = self.LOW
            settled = abs(math.remainder(self.angle-self.seen[0], self.ANGLES)) < .06 and abs(self.reach-self.seen[1]) < .1
            if self.job != here or settled and self.rope >= self.LOW-.02:
                self.carried, self.job = self.hooked, None
            elif not settled:
                length = self.rope
        step = self.WIND*max(0., min(.05, ui.dt()))
        change = max(-step, min(step, length-self.rope))
        self.rope += change
        hoists.moved = hoists.moved or abs(change) > 1e-3
        at = hoists.hang(ui, "crane", tip, (tip[0], tip[1]-self.rope, tip[2]), 80)
        hoists.wind(ui, "crane", self.rope, self.CALM)
        tilt = along(at, tip)
        brush.draws.append(rope(ui, brush.models, ((tip, at),), tip))
        hook = upload(ui, brush.models, "crane hook", lambda vertices: cuboid(vertices, (0, 0, 0), (.4, .3, .4), RED))
        brush.draws.append({"mesh": hook, "at": at, "transforms": array("f", (0, 0, 0, 1, *tilt))})
        if self.carried is not None:
            foot = tuple(a-(b-a)*self.TOP/self.rope for a, b in zip(at, tip))
            brush.draws.append({"mesh": brush.models.mesh(ui, self.model), "at": foot,
                                "transforms": array("f", (0, 0, 0, 1, *turned(tilt, turn)))})


class Bend(Task):
    """The great joint to move a little, under the limit of its test control, then to bring back."""

    fields = ("angle", "stage", "held")
    GOAL, STEP, SECONDS = 15, 3, 2.

    def __init__(self, goal, clue, solution, cell, joint, **options):
        super().__init__(goal, clue, solution, **options)
        self.cell, self.joint = cell, joint
        self.angle, self.stage, self.held, self.shown = 0, 0, 0., 0.

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return self.stage > 1

    def target(self, story, position):
        return self.cell

    def dial(self, story, position):
        return ("Test control", LEVELS) if near(position, self.cell) else None

    def turn(self, story, position, choice):
        if not near(position, self.cell):
            return False
        angle = self.angle+(self.STEP if choice else -self.STEP)
        if angle > self.GOAL:
            story.message = "The limiter stops the joint at fifteen degrees."
            return False
        if angle < 0:
            return False
        self.angle, self.held = angle, 0.
        return True

    def tick(self, story, position, dt):
        self.shown += (self.angle-self.shown)*min(1., 1.5*dt)
        if self.angle != (0 if self.stage else self.GOAL) or self.done(story):
            return False
        self.held += dt
        if self.held < self.SECONDS:
            return False
        self.stage, self.held = self.stage+1, 0.
        if self.stage == 1:
            story.message = "Fifteen degrees. Bring the joint back to zero."
        return True

    def draw(self, story, brush, position, current):
        beam(brush, self.joint, self.shown if current else 0.)
        if current:
            brush.gauge(self.cell, self.angle, 0 if self.stage else self.GOAL, 20)


def beam(brush, joint, degrees):
    """Arm of the great joint, which turns around its axle."""
    x, y, z = joint
    brush.shapes(("joint arm",), lambda: (((0, 0, 0), (2.2, 2.2, 15.), RED), ((0, 0, 0), (4.6, 4.6, 9.), FRAME), ((5.5, 0, 0), (8., 2.6, 5.), FRAME),
                                          ((5.5, 1.45, 0), (8.2, .3, 5.4), GOLD), ((9.5, 0, 0), (2., 4., 7.), RED)), (x, y, z))
    brush.draws[-1]["turn"] = (0, 0, -degrees/360)


class Haul(Task):
    """The locomotive to drive to a beacon beside the rails."""

    fields = ("arrived",)

    def __init__(self, goal, clue, solution, beacon, **options):
        super().__init__(goal, clue, solution, **options)
        self.beacon, self.arrived = beacon, False
        self.place = railway.closest(beacon[0]+.5, beacon[2]+.5)

    def done(self, story):
        return self.arrived

    def target(self, story, position):
        if getattr(story, "riding", None) == "train":
            return self.beacon
        x, z, _ = railway.pose(story.train["at"])
        return math.floor(x), FLOOR, math.floor(z)

    def tick(self, story, position, dt):
        if railway.apart(story.train["at"], self.place) < 5 and abs(story.train["speed"]) < 5:
            self.arrived = True
        return self.arrived

    def draw(self, story, brush, position, current):
        brush.beacon(self.beacon, current, current, False)


class Tour(Task):
    """Every way of travelling to try once."""

    fields = ("made",)

    def __init__(self, goal, clue, solution, trips, **options):
        """`trips` holds (name of the ride, cell where it starts, sign)."""
        super().__init__(goal, clue, solution, **options)
        self.trips, self.made = trips, []

    def done(self, story):
        return len(self.made) == len(self.trips)

    def target(self, story, position):
        for name, cell, _ in self.trips:
            if name not in self.made:
                if name == "train":
                    x, z, _ = railway.pose(story.train["at"])
                    return math.floor(x), FLOOR, math.floor(z)
                return cell
        return self.trips[0][1]

    def tick(self, story, position, dt):
        new = [name for name, _, _ in self.trips if name in story.trips and name not in self.made]
        self.made = self.made+new
        return bool(new)

    def draw(self, story, brush, position, current):
        if current:
            for name, cell, sign in self.trips:
                if name == "train":
                    x, z, _ = railway.pose(story.train["at"])
                    cell = math.floor(x), FLOOR+2, math.floor(z)
                brush.symbol(cell, 3.4, sign, gold=name not in self.made)


class Descent(Route):
    """Places to reach under the ground: the way starts at the lift."""

    def __init__(self, goal, clue, solution, points, lift, **options):
        super().__init__(goal, clue, solution, points, **options)
        self.lift = lift

    def target(self, story, position):
        return self.lift if position[1] > GROUND-4 else super().target(story, position)
