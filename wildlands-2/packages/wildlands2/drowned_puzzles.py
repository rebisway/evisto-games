"""Puzzles of the drowned lands: fishing, echoes, remembered settings, leaks, depths, pulses and crossings."""

import math

from .drowned import BUBBLE, CANVAS, GLOW, LAMP
from .models import GOLD, GREY
from .puzzles import Tune
from .realms_puzzles import Trail
from .tasks import Choose, Dials, Route, Spots, Task, closest, distance, near
from .voxels import BRONZE, FRAME, HULL, RED, RELIC


class Fishing(Task):
    """Schools of fish: cast the line, then pull when the float dives."""

    fields = ("caught",)
    CAST, WINDOW, AGAIN = 6., 1.2, 2.4

    def __init__(self, goal, clue, solution, schools, item="fish", amount=1, **options):
        super().__init__(goal, clue, solution, **options)
        self.schools, self.item, self.amount = schools, item, amount
        self.caught, self.line, self.clock, self.bite, self.tries = [], None, 0., 0., 0

    def left(self):
        return [index for index in range(len(self.schools)) if index not in self.caught]

    def done(self, story):
        return not self.left()

    def target(self, story, position):
        return closest(position, [self.schools[index] for index in self.left()] or self.schools)

    @property
    def diving(self):
        return self.line is not None and self.bite <= self.clock < self.bite+self.WINDOW

    def use(self, story, position):
        reach = [index for index in self.left() if distance(position, self.schools[index]) < self.CAST]
        if not reach:
            return False
        index = min(reach, key=lambda index: distance(position, self.schools[index]))
        if self.line != index:
            self.tries += 1
            self.line, self.clock, self.bite = index, 0., 1.6+.8*((self.tries*7+index*3) % 4)
            story.message = "The float is on the water: pull when it dives."
            return True
        if self.diving:
            self.caught.append(index)
            story.add(self.item, self.amount)
        else:
            story.message = "Too early: the fish let go."
        self.line = None
        return True

    def tick(self, story, position, dt):
        self.clock += dt
        if self.line is not None:
            if distance(position, self.schools[self.line]) > self.CAST+3:
                self.line = None
            elif self.clock > self.bite+self.WINDOW:
                self.bite += self.WINDOW+self.AGAIN
        return False

    def draw(self, story, brush, position, current):
        if not current:
            return
        for index in self.left():
            x, y, z = self.schools[index]
            surface = brush.sea
            for step in range(5):
                angle = brush.clock*(.7+.1*step)+step*1.3
                away = .8+.3*(step % 3)
                brush.add(f"fish{step % 3}{int(brush.clock*8+step) % 4}",
                          (x+.5+away*math.cos(angle), surface-.75-.12*step, z+.5+away*math.sin(angle)), .9, (-angle/math.tau, 0, 0))
            wide = (brush.clock*.5+index*.3) % 1.
            ripple(brush, (x+.5, surface+.06, z+.5), .5+1.6*wide, CANVAS)
            if index == self.line:
                dive = self.diving
                brush.shapes(("float", dive), lambda: (((0, 0, 0), (.24, .26, .24), RED), ((0, .22, 0), (.1, .24, .1), GOLD if dive else CANVAS)),
                             (x+.5, surface+(-.12 if dive else .1+.05*math.sin(brush.clock*4)), z+.5), 1.3)
                if dive:
                    brush.symbol((x, math.floor(surface), z), 2., "down")


def ripple(brush, place, radius, material, count=20):
    """Circle on the water, whose radius may change at each frame."""
    def ring():
        for index in range(count):
            angle = math.tau*index/count
            yield (math.cos(angle), 0, math.sin(angle)), (.12, .03, .12), material
    brush.shapes(("ripple", material), ring, place, radius)


class Echo(Task):
    """Something far away to find: by the echo of the sonar, by the warmth of the water, or by the flares."""

    fields = ("found",)
    guided = False
    SPEED, SHOWN = 42., 2.6

    def __init__(self, goal, clue, solution, places, kind="sonar", reach=9., model=None, item=None, **options):
        super().__init__(goal, clue, solution, **options)
        self.places, self.kind, self.reach, self.model, self.item = places, kind, reach, model, item
        self.found, self.age, self.source = [], 99., None

    def left(self):
        return [index for index in range(len(self.places)) if index not in self.found]

    def done(self, story):
        return not self.left()

    def target(self, story, position):
        return closest(position, [self.places[index] for index in self.left()] or self.places)

    def reached(self, story, position):
        for index in self.left():
            if distance(position, self.places[index]) < self.reach:
                self.found.append(index)
                if self.item:
                    story.add(self.item)
                return True
        return False

    def use(self, story, position):
        beside = story.rover and not story.driving and math.dist(position, story.rover[:3]) < 5
        if self.kind != "sonar" or self.age < .8 or beside:       # going aboard comes first
            return False
        self.age, self.source = 0., tuple(position)
        self.reached(story, position)
        return True

    def tick(self, story, position, dt):
        self.age += dt
        return self.kind != "sonar" and self.reached(story, position)

    def draw(self, story, brush, position, current):
        for index, place in enumerate(self.places):
            if index in self.found and self.model:
                brush.model(self.model, place)
        if not current or self.done(story):
            return
        x, y, z = position
        if self.kind == "sonar" and self.source and self.age < 6:
            if self.age < 3:
                ripple(brush, (self.source[0], self.source[1]+.3, self.source[2]), max(.6, self.SPEED*self.age), GLOW, 48)
            for index in self.left():
                a, b, c = self.places[index]
                away = math.hypot(a+.5-self.source[0], c+.5-self.source[2])
                delay = min(3., 2*away/self.SPEED/2)
                if not delay < self.age < delay+self.SHOWN:
                    continue
                # The echo comes back from there: the closer, the larger.
                force, angle = max(1, 5-int(away/45)), math.atan2(a+.5-x, c+.5-z)
                for step in range(force):
                    reach = 7+step*1.1
                    brush.shapes(("echo",), lambda: (((0, 0, 0), (1.9, .16, .2), GOLD),),
                                 (x+reach*math.sin(angle), y+1.1+.25*step, z+reach*math.cos(angle)), .5+.17*step, angle/math.tau)
        elif self.kind == "heat":
            away = min(distance(position, self.places[index]) for index in self.left())
            lit = max(0, min(7, round(7*(1-(away-self.reach)/75))))
            at = x+3.4*math.sin(brush.yaw), y+2.7, z+3.4*math.cos(brush.yaw)
            brush.shapes(("warmth", lit), lambda: ((((step-3)*.24, 0, 0), (.17, .1+.05*step, .08), RED if step < lit else GREY)
                                                   for step in range(7)), at, 1., brush.yaw/math.tau+.5)
        elif self.kind == "flare":
            for index in self.left():
                a, b, c = self.places[index]
                age = (brush.clock+index*2.3) % 6.5
                if age < 4.5:
                    high = 26*(1-math.exp(-1.6*age))-1.2*age*age*.5
                    for step in range(6):
                        brush.shapes(("flare", step > 1), lambda: (((0, 0, 0), (.6, .6, .6), RED if step > 1 else LAMP),),
                                     (a+.5+.1*step, b+max(1., high-step*(1.1 if age < 1.5 else -.5)), c+.5), 1.5-.2*step)


class Recall(Dials):
    """Settings whose wanted values are read elsewhere, on marks numbered like the settings."""

    def __init__(self, goal, clue, solution, dials, marks, **options):
        """`marks` holds the cell where each value can be read, or None."""
        super().__init__(goal, clue, solution, dials, **options)
        self.marks = marks

    def draw(self, story, brush, position, current):
        if not current:
            return
        for index, (dial, value, mark) in enumerate(zip(self.dials, self.values, self.marks)):
            brush.row(dial.cell, 2.9, [True]*(index+1))
            for cell, shown, gold in ((dial.cell, value, False), (mark, dial.goal, True)):
                if cell is None:
                    continue
                if gold:
                    brush.row(cell, 3.9, [True]*(index+1))
                height = 2.9 if gold else 1.8
                if dial.style == "arrow":
                    brush.arrow(cell, height-.2, shown/dial.high, gold)
                elif dial.style == "symbol":
                    brush.symbol(cell, height, dial.signs[shown], gold=gold)
                else:
                    brush.row(cell, height, [gold]*shown)
        if self.confirm:
            brush.row(self.confirm, 1.7, [False]*self.presses)


class Cord(Trail):
    """A rope of lights to follow from pocket to pocket."""

    def draw(self, story, brush, position, current):
        for index, (a, b) in enumerate(zip(self.points, self.points[1:])):
            length = max(1, round(math.dist(a, b)))
            for step in range(length):
                share = (step+.5)/length
                lit = index < self.passed or (brush.clock*1.4-step*.12) % 1. < .35
                brush.shapes(("cord", lit), lambda: (((0, 0, 0), (.16, .16, .16), GLOW if lit else HULL),),
                             tuple(p+(q-p)*share+(.5, 2.5+.12*math.sin(step), .5)[axis] for axis, (p, q) in enumerate(zip(a, b))))
        if current and not self.done(story):
            brush.beacon(self.points[self.passed], True, False, False)


class Fragments(Dials):
    """Two halves of a plan on a table, to turn until their streets meet."""

    def __init__(self, goal, clue, solution, table, dials, **options):
        super().__init__(goal, clue, solution, dials, **options)
        self.table = table

    @staticmethod
    def half(side):
        """Streets of a half, whose inner edge is on `side`."""
        def parts():
            yield (0, 0, 0), (2.2, .05, 2.2), HULL
            yield (0, .05, -.55), (2.2, .04, .2), GOLD
            yield (-side*.45, .05, .3), (.2, .04, 1.6), GOLD
            for step in range(7):                        # half of the round square
                angle = -math.pi/2+math.pi*step/6
                yield (side*(1.1-.62*math.cos(angle)), .05, .35+.62*math.sin(angle)), (.2, .04, .2), GOLD
        return parts

    def draw(self, story, brush, position, current):
        x, y, z = self.table
        brush.add("tablet map", (x+.5, y, z+.5))
        for side, value in zip((1, -1), self.values):
            brush.shapes(("plan half", side), self.half(side), (x+.5-side*1.12, y+.98, z+.5), 1., value/4)


class Flow(Choose):
    """Places to compare, then the best one to equip: wheels in the current, or a machine out of the heat."""

    def __init__(self, goal, clue, solution, spots, values, wanted, high, machine="tide rotor", **options):
        super().__init__(goal, clue, solution, spots, values, wanted, high, **options)
        self.machine = machine

    def consoles(self):
        return ()

    def draw(self, story, brush, position, current):
        for index, (cell, value) in enumerate(zip(self.spots, self.values)):
            chosen = self.chosen and value == self.wanted
            if self.machine != "tide rotor":
                if chosen:
                    brush.model(self.machine, cell)
                elif current:
                    brush.frame(cell)
            elif current or chosen:
                x, _, z = cell
                brush.add("tide rotor", (x+.5, brush.sea-.4, z+.5), 1.3 if chosen else .8, (0, 0, brush.clock*value*.09 % 1.))
                brush.add("buoy", (x+.5, brush.sea-.1, z+2.9), .8)
        if current:
            super().draw(story, brush, position, True)


class Furnish(Spots):
    """Places which each receive their own model, beside furniture already there."""

    def __init__(self, goal, clue, solution=None, models=(), props=(), **options):
        super().__init__(goal, clue, solution, **options)
        self.models, self.props = models, props

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        for name, cell in self.props:
            brush.model(name, cell)
        for index, name in enumerate(self.models):
            if self.hits[index] >= self.per:
                brush.model(name, self.cells(story)[index], lift=float(self.desk))


class Assembly(Spots):
    """A vessel which grows on its berth at each press of the station."""

    def __init__(self, goal, clue, solution, vessel, berth, first=1, **options):
        """`berth` is the place and the angle of the vessel, `first` its stage after one press."""
        super().__init__(goal, clue, solution, **options)
        self.vessel, self.berth, self.first = vessel, berth, first

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        stage = self.first-1+self.pressed
        if current and stage:
            x, _, z, yaw = self.berth
            brush.add(f"{self.vessel}{stage}", (x, brush.sea, z), 1., (yaw/math.tau, 0, 0))


class Tank(Dials):
    """One setting which moves the water of a glass tank."""

    def __init__(self, goal, clue, solution, dials, tank, **options):
        super().__init__(goal, clue, solution, dials, **options)
        self.tank = tank

    def draw(self, story, brush, position, current):
        dial = self.dials[0]
        tide(brush, self.tank, self.values[0], dial.goal, dial.high)
        if current:
            brush.dial(dial, self.values[0])


class Leaks(Task):
    """Leaks which open one after the other around a hull, then a pressure to hold."""

    fields = ("plugged", "held")

    def __init__(self, goal, clue, solution, places, order, seconds, board, **options):
        super().__init__(goal, clue, solution, **options)
        self.places, self.order, self.seconds, self.board = places, order, seconds, board
        self.plugged, self.held = 0, 0.

    def consoles(self):
        return [self.board]

    def done(self, story):
        return self.plugged >= len(self.order) and self.held >= self.seconds

    def target(self, story, position):
        return self.places[self.order[self.plugged]] if self.plugged < len(self.order) else self.board

    def use(self, story, position):
        if self.plugged >= len(self.order) or not near(position, self.places[self.order[self.plugged]]):
            return False
        self.plugged += 1
        return True

    def tick(self, story, position, dt):
        if self.plugged < len(self.order) or self.held >= self.seconds:
            return False
        self.held += dt
        return self.held >= self.seconds

    def draw(self, story, brush, position, current):
        if not current:
            return
        brush.row(self.board, 1.7, [index < self.plugged for index in range(len(self.order))])
        if self.plugged < len(self.order):
            x, y, z = self.places[self.order[self.plugged]]
            bubbles(brush, (x+.5, y-.6, z+.5), 2.6, 9, .5)
            brush.frame((x, y, z))
        else:
            brush.row(self.board, 2.2, [self.held*5 > self.seconds*index for index in range(5)])


def bubbles(brush, place, height, count, spread=.35, size=1.):
    """Column of bubbles which rises from a place."""
    x, y, z = place
    for index in range(count):
        share = (brush.clock*.45+index/count) % 1.
        angle = index*2.4+share*3
        brush.add("air", (x+spread*share*math.cos(angle), y+height*share, z+spread*share*math.sin(angle)), (.6+.9*share)*size)


class Hover(Task):
    """Rings at several depths: keep the submarine in each of them for a while."""

    fields = ("passed", "held")
    REACH, SECONDS = 2.6, 2.5

    def __init__(self, goal, clue, solution, zones, **options):
        super().__init__(goal, clue, solution, **options)
        self.zones, self.passed, self.held = zones, 0, 0.

    def done(self, story):
        return self.passed >= len(self.zones)

    def target(self, story, position):
        if not story.driving and story.rover:
            return [math.floor(value) for value in story.rover[:3]]
        return self.zones[min(self.passed, len(self.zones)-1)]

    def tick(self, story, position, dt):
        if self.done(story) or not story.driving:
            return False
        x, y, z = self.zones[self.passed]
        inside = math.dist(position, (x+.5, y+.5, z+.5)) < self.REACH
        self.held = self.held+dt if inside else max(0., self.held-dt)
        if self.held < self.SECONDS:
            return False
        self.passed, self.held = self.passed+1, 0.
        return True

    def draw(self, story, brush, position, current):
        if not current:
            return
        for index, (x, y, z) in enumerate(self.zones):
            active = index == self.passed
            ripple(brush, (x+.5, y+.5, z+.5), 2.4+(.12*math.sin(brush.clock*3) if active else 0), GOLD if active else RELIC, 28)
            if active:
                brush.row((x, y, z), 2., [self.held*5 > self.SECONDS*step for step in range(5)])


class Pulses(Task):
    """Groups of pulses sent by a wall, to send back: a rest ends each group."""

    fields = ("entered",)
    REST, BEAT = 1.3, .38

    def __init__(self, goal, clue, solution, board, wall, groups, **options):
        super().__init__(goal, clue, solution, **options)
        self.board, self.wall, self.groups = board, wall, groups
        self.entered, self.count, self.quiet, self.melody = [], 0, 0., Tune(len(groups))

    def consoles(self):
        return [self.board]

    def done(self, story):
        return self.entered == list(self.groups)

    def target(self, story, position):
        return self.board

    def use(self, story, position):
        if self.done(story) or not near(position, self.board):
            return False
        self.count, self.quiet = self.count+1, 0.
        self.melody.notes.append(len(self.entered) % 4)
        return True

    def tick(self, story, position, dt):
        self.quiet += dt
        if not self.count or self.quiet < self.REST:
            return False
        if self.count == self.groups[len(self.entered)]:
            self.entered.append(self.count)
        else:
            self.entered = []
            story.message = "The wall stays silent. Listen again, then start over."
        self.count = 0
        return True

    def draw(self, story, brush, position, current):
        if not current:
            return
        beats = [(group, step) for group, count in enumerate(self.groups) for step in range(count+3)]
        lit = beats[int(brush.clock/self.BEAT) % len(beats)]
        for group, count in enumerate(self.groups):
            on = brush.clock/self.BEAT % 1. < .6 and lit[0] == group and lit[1] < count
            brush.symbol(self.wall, 3.4, "circle", gold=on, side=(group-(len(self.groups)-1)/2)*1.1)
            at, turn = brush.side(self.wall, 2.5, .3, (group-(len(self.groups)-1)/2)*1.1)
            brush.shapes(("pulses", count, group < len(self.entered)),
                         lambda: (((((step-(count-1)/2)*.26), 0, 0), (.18, .18, .14), GOLD if group < len(self.entered) else GREY)
                                  for step in range(count)), at, 1., turn)
        brush.row(self.board, 1.7, [True]*self.count)


class Beat(Dials):
    """Lamps which flash as often as their setting: the golden one in the middle gives the time."""

    def __init__(self, goal, clue, solution, dials, leader, **options):
        super().__init__(goal, clue, solution, dials, **options)
        self.leader = leader

    def draw(self, story, brush, position, current):
        def flash(cell, count, material):
            on = brush.clock*.5*count % 1. < .32
            brush.model("tidal clock", cell)
            brush.shapes(("flash", on, material), lambda: (((0, 0, 0), (.6, .6, .6), material if on else FRAME),),
                         (cell[0]+.5, cell[1]+2.1, cell[2]+.5))

        flash(self.leader, self.dials[0].goal, LAMP)
        for dial, value in zip(self.dials, self.values):
            flash(dial.cell, value if current else dial.goal, GLOW)
            if current:
                brush.row(dial.cell, 2.9, [dial.reached(value)]*value)


class Passage(Route):
    """Places to reach at the helm. Birds or boats may show the way or follow."""

    def __init__(self, goal, clue, solution, points, birds=False, convoy=0, signs=(), ribbons=(), **options):
        super().__init__(goal, clue, solution, points, vehicle="rover", **{"reach": 5., **options})
        self.birds, self.convoy, self.signs = birds, convoy, signs
        self.ribbons = ribbons   # quarter turns of the current at each point
        self.wake = []           # last places of the vessel, followed by the convoy

    def tick(self, story, position, dt):
        if self.convoy and story.driving and (not self.wake or math.dist(self.wake[-1], position) > 2):
            self.wake = [*self.wake[-40:], tuple(position)]
        return super().tick(story, position, dt)

    def draw(self, story, brush, position, current):
        for index, (cell, sign) in enumerate(self.signs):
            brush.model("post", cell)
            brush.symbol(cell, 3.4, sign, gold=not current or index < self.passed)
            brush.row(cell, 4.4, [True]*(index+1))
        for index, (cell, turn) in enumerate(zip(self.points, self.ribbons)):
            x, _, z = cell
            brush.add("buoy", (x+.5, brush.sea, z+.5), 1.5)
            brush.row((x, math.floor(brush.sea), z), 5.2, [True]*(index+1))
            for step in range(4):
                sway = .25*math.sin(brush.clock*3-step)
                a, b = math.sin(turn*math.pi/2), math.cos(turn*math.pi/2)
                brush.shapes(("ribbon",), lambda: (((0, 0, 0), (.5, .08, .9), RED),),
                             (x+.5+a*(1.4+step)+b*sway, brush.sea+.15, z+.5+b*(1.4+step)-a*sway), 1., turn/4)
        if not current:
            return
        for index, cell in enumerate(self.points):
            if index >= self.passed:
                x, y, z = cell
                deep = y < brush.sea-3
                ripple(brush, (x+.5, y+.6 if deep else brush.sea+.1, z+.5), 3.2+.2*math.sin(brush.clock*2+index),
                       GOLD if index == self.passed else RELIC, 28)
                if index == self.passed:
                    brush.shapes(("pillar",), lambda: (((0, 0, 0), (.14, 14, .14), GOLD),), (x+.5, y+9, z+.5))
        for x, y, z, radius in self.dangers:
            for ring in range(4):
                wide = radius*(1-.24*ring)
                for step in range(9):
                    angle = math.tau*step/9+brush.clock*(1.1+.7*ring)
                    brush.shapes(("whirl",), lambda: (((0, 0, 0), (1.6, .08, .22), CANVAS),),
                                 (x+.5+wide*math.cos(angle), brush.sea+.08-.05*ring, z+.5+wide*math.sin(angle)), 1.-.14*ring, -angle/math.tau+.25)
        if self.birds and not self.done(story):
            ahead = self.points[self.passed]
            for index in range(5):
                angle = brush.clock*.8+index*1.26
                brush.bird((ahead[0]+3*math.cos(angle), ahead[1]+7+index*.5, ahead[2]+3*math.sin(angle)), -angle/math.tau, index)
        for index in range(self.convoy):
            place = self.wake[-min(len(self.wake), 5*(index+1))] if self.wake else None
            if place and math.dist(place, position) > 4*(index+1):
                after = self.wake[min(len(self.wake)-1, max(0, len(self.wake)-5*(index+1)+1))]
                turn = math.atan2(after[0]-place[0], after[2]-place[2]) if after != place else 0.
                brush.add("skiff", (place[0], brush.sea, place[2]), 1.1, (turn/math.tau, 0, 0))
                brush.person((place[0], brush.sea+.35, place[2]), 0., turn+math.pi, index % 3)


def tide(brush, cell, value, goal, limit, wide=2.):
    """Glass tank which shows a level of water, with a golden mark."""
    x, y, z = cell
    level = 2.4*value/limit
    brush.shapes(("tank", round(level, 1)), lambda: (((0, .1, 0), (wide+.2, .2, wide+.2), BRONZE), ((0, .2+level/2, 0), (wide, level, wide), BUBBLE),
                                                     *(((a, 1.4, b), (.1, 2.6, .1), FRAME) for a in (-wide/2, wide/2) for b in (-wide/2, wide/2))),
                 (x+.5, y, z+.5))
    brush.shapes(("tank mark",), lambda: (((0, 0, 0), (wide+.3, .07, wide+.3), GOLD),), (x+.5, y+.2+2.4*goal/limit, z+.5))
