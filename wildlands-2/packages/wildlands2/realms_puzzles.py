"""Puzzles of the ten realms: hidden places, tracks, basins, coloured light, shadows, magnets, memory and ages."""

import math

from .models import GOLD, GREY, SYMBOLS
from .puzzles import BEAM_HEIGHT, RANGE, WAYS
from .realms import ESSENCE
from .staging import walk
from .tasks import TURNS, Dials, Route, Task, closest, distance, near
from .voxels import BLUE, BRONZE, CLOTHING, DARK, FLUID, FRAME, RED

WHITE = ESSENCE+9
COLORS = {"red": ESSENCE+2, "green": ESSENCE+7, "blue": ESSENCE+8}


def reached(position, cells):
    """Index of the closest cell in reach, or None."""
    found = [index for index, cell in enumerate(cells) if near(position, cell)]
    return min(found, key=lambda index: distance(position, cells[index])) if found else None


class Seek(Task):
    """Hidden places. A glimmer rises from them, slower and fainter from afar."""

    fields = ("found",)
    guided = False
    SIGHT = 17.

    def __init__(self, goal, clue, solution, cells, item=None, model=None, light=GOLD, **options):
        super().__init__(goal, clue, solution, **options)
        self.cells, self.item, self.model, self.light = cells, item, model, light
        self.found = []

    def left(self):
        return [cell for index, cell in enumerate(self.cells) if index not in self.found]

    def done(self, story):
        return not self.left()

    def target(self, story, position):
        return closest(position, self.left() or self.cells)

    def use(self, story, position):
        index = reached(position, self.cells)
        if index is None or index in self.found:
            return False
        self.found.append(index)
        if self.item:
            story.add(self.item)
        return True

    def draw(self, story, brush, position, current):
        for index, cell in enumerate(self.cells):
            if index in self.found:
                if self.model:
                    brush.model(self.model, cell)
                continue
            away = distance(position, cell)
            if not current or away > self.SIGHT:
                continue
            force = 1-away/self.SIGHT
            for step in range(5):
                phase = (brush.clock*(.18+.5*force)+step/5) % 1.
                brush.shapes(("glimmer", self.light), lambda: (((0, 0, 0), (.13, .13, .13), self.light),),
                             (cell[0]+.5+.3*math.sin(step*2.4+phase*4), cell[1]+phase*(.6+1.9*force),
                              cell[2]+.5+.3*math.cos(step*2.4+phase*4)), (.4+.9*force)*(1-phase*.6))


class Trail(Task):
    """Something to follow from place to place: it waits, then leaves when the player comes close."""

    fields = ("passed",)
    guided = False
    REACH = 3.6

    def __init__(self, goal, clue, solution, points, kind, **options):
        super().__init__(goal, clue, solution, **options)
        self.points, self.kind = points, kind
        self.passed, self.left = 0, 99.      # seconds since it left the last place

    def done(self, story):
        return self.passed >= len(self.points)

    def target(self, story, position):
        return self.points[min(self.passed, len(self.points)-1)]

    def tick(self, story, position, dt):
        self.left += dt
        if self.done(story) or distance(position, self.points[self.passed]) > self.REACH:
            return False
        self.passed, self.left = self.passed+1, 0.
        return True

    def draw(self, story, brush, position, current):
        if self.kind == "swarm":
            for cell in self.points[:self.passed]:
                brush.model("flower", cell, 1.5)
        if not current or self.done(story):
            return
        start, end = self.points[max(0, self.passed-1)], self.points[self.passed]
        a, b = ((cell[0]+.5, float(cell[1]), cell[2]+.5) for cell in (start, end))
        if self.kind == "drops":
            length = max(1, round(math.dist(a, b)/1.6))
            for step in range(1, length+1):
                share = step/length
                at = tuple(p+(q-p)*share for p, q in zip(a, b))
                brush.shapes(("wet stone",), lambda: (((0, .05, 0), (.8, .12, .6), DARK), ((0, .12, 0), (.5, .05, .36), FLUID)),
                             (at[0]+.4*math.sin(step*2.1), at[1], at[2]+.4*math.cos(step*1.7)), 1., step*.17)
            brush.shapes(("droplet",), lambda: (((0, 0, 0), (.12, .3, .12), FLUID),),
                         (b[0], b[1]+1.6-(brush.clock*.9 % 1.)*1.5, b[2]))
            return
        place, yaw, gait, step = walk((a, b), self.left, 3.2)
        if self.kind == "swarm":
            brush.model("swarm", (place[0]-.5, place[1]+.3, place[2]-.5))
            brush.model("bud", end, 1.5)
            return
        first = len(brush.draws)
        brush.person(place, gait, yaw, step=step)
        for draw in brush.draws[first:]:
            draw["color"] = "#5a4a9c"


class Pour(Task):
    """Basins without marks between them: one is poured into another until it is empty or the other is full."""

    fields = ("levels",)

    def __init__(self, goal, clue, solution, basins, sizes, start, wanted, tap, **options):
        super().__init__(goal, clue, solution, **options)
        self.basins, self.sizes, self.start, self.wanted, self.tap = basins, sizes, start, wanted, tap
        self.levels, self.picked = list(start), None

    def consoles(self):
        return [self.tap]

    def done(self, story):
        return tuple(self.levels) == tuple(self.wanted)

    def target(self, story, position):
        wrong = [cell for cell, level, wanted in zip(self.basins, self.levels, self.wanted) if level != wanted]
        return closest(position, wrong or self.basins)

    @staticmethod
    def poured(levels, sizes, a, b):
        """Levels once basin `a` is poured into basin `b`."""
        amount = min(levels[a], sizes[b]-levels[b])
        return [level-amount if index == a else level+amount if index == b else level for index, level in enumerate(levels)]

    def use(self, story, position):
        index = reached(position, [*self.basins, self.tap])
        if index is None:
            return False
        if index == len(self.basins):
            self.levels, self.picked = list(self.start), None
            return True
        if self.picked is None:
            if not self.levels[index]:
                story.message = "This basin is empty."
                return False
            self.picked = index
            story.message = "Now choose the basin which receives this water."
            return True
        picked, self.picked = self.picked, None
        if picked != index:
            self.levels = self.poured(self.levels, self.sizes, picked, index)
        return True

    def draw(self, story, brush, position, current):
        for index, (cell, size, level) in enumerate(zip(self.basins, self.sizes, self.levels)):
            brush.model("stone basin", cell)
            if level:
                brush.shapes(("basin water",), lambda: (((0, 0, 0), (1.1, .1, 1.1), FLUID),),
                             (cell[0]+.5, cell[1]+.2+1.3*level/size, cell[2]+.5))
            if current:
                brush.row(cell, 2.8, [True]*self.wanted[index])
                brush.row(cell, 2.4, [False]*level)
                brush.row(cell, .8, [True]*size)
                if index == self.picked:
                    brush.frame(cell)
        if current:
            brush.symbol(self.tap, 1.7, "cycle", gold=False)


class Rays(Task):
    """White light split by a prism: each colour leaves on its own side, towards mirrors to turn."""

    fields = ("turns",)
    SPLIT = (("red", 3), ("green", 0), ("blue", 1))        # quarter turns from the way of the white ray

    def __init__(self, goal, clue, solution, source, way, prism, mirrors, receivers, **options):
        """`mirrors` holds (cell, first turn), `receivers` (cell, colours wanted, sign)."""
        super().__init__(goal, clue, solution, **options)
        self.source, self.way, self.prism, self.receivers = source, way, prism, receivers
        self.mirrors = [cell for cell, _ in mirrors]
        self.turns = [turn for _, turn in mirrors]
        self.parts, self.crossed = [], {}

    def consoles(self):
        return [self.source, *self.mirrors]

    def follow(self, world):
        """Straight parts of the light as (start, end, colour), and the colours which cross each cell."""
        height, turns = self.source[1]+1, {(x, z): turn for (x, _, z), turn in zip(self.mirrors, self.turns)}
        prism = self.prism[0], self.prism[2]
        self.parts, self.crossed = [], {}
        rays, seen = [((self.source[0], self.source[2]), self.way, "white")], set()
        while rays:
            start, way, color = rays.pop()
            if (start, way, color) in seen:
                continue
            seen.add((start, way, color))
            cell = start
            for _ in range(RANGE):
                following = cell[0]+WAYS[way][0], cell[1]+WAYS[way][1]
                if world.solid(following[0], height, following[1]):
                    break
                cell = following
                self.crossed.setdefault(cell, set()).add(color)
                if cell == prism and color == "white":
                    rays += [(cell, (way+turn) % 4, tint) for tint, turn in self.SPLIT]
                    break
                if cell in turns:
                    rays.append((cell, turns[cell], color))
                    break
            if cell != start:
                self.parts.append((start, cell, color))

    def lit(self):
        return [set(colors) <= self.crossed.get((cell[0], cell[2]), set()) for cell, colors, _ in self.receivers]

    def apply(self, story):
        self.follow(story.world)

    def done(self, story):
        self.follow(story.world)
        return all(self.lit())

    def target(self, story, position):
        return closest(position, [cell for (cell, _, _), on in zip(self.receivers, self.lit()) if not on]
                       or [self.receivers[0][0]])

    def dial(self, story, position):
        return None if reached(position, self.mirrors) is None else ("Mirror", TURNS)

    def turn(self, story, position, choice):
        index = reached(position, self.mirrors)
        if index is None:
            return False
        self.turns[index] = (self.turns[index]+(1 if choice else -1)) % 4
        self.follow(story.world)
        return True

    def draw(self, story, brush, position, current):
        brush.model("prism stand", self.prism)
        if not current:
            return
        height = self.source[1]+BEAM_HEIGHT
        for cell, turn in zip(self.mirrors, self.turns):
            brush.arrow(cell, BEAM_HEIGHT, turn/4, False)
        for start, end, color in self.parts:
            brush.beam(start, end, height, COLORS.get(color, WHITE))
        for (cell, colors, sign), on in zip(self.receivers, self.lit()):
            brush.model("post", cell)
            brush.symbol(cell, 2.1, sign, gold=on)
            here = self.crossed.get((cell[0], cell[2]), set())
            for index, color in enumerate(colors):
                material = COLORS[color] if color in here else GREY
                at, turn = brush.side(cell, 1.4, .2, (index-(len(colors)-1)/2)*.4)
                brush.shapes(("pip", material), lambda: (((0, 0, 0), (.24, .24, .14), material),), at, 1., turn)


class Sweep(Task):
    """Plates which can be read only while the turning light of a tower passes over them."""

    fields = ("found",)
    guided = False
    PERIOD, WIDTH = 9., .3

    def __init__(self, goal, clue, solution, tower, plates, height, **options):
        """`plates` holds (cell, signs)."""
        super().__init__(goal, clue, solution, **options)
        self.tower, self.plates, self.height = tower, plates, height
        self.found, self.clock = [], 0.

    def done(self, story):
        return len(self.found) == len(self.plates)

    def target(self, story, position):
        return closest(position, [cell for index, (cell, _) in enumerate(self.plates) if index not in self.found]
                       or [self.plates[0][0]])

    def lit(self, cell):
        angle = math.atan2(cell[0]-self.tower[0], cell[2]-self.tower[2])
        return abs(math.remainder(angle-math.tau*self.clock/self.PERIOD, math.tau)) < self.WIDTH

    def tick(self, story, position, dt):
        self.clock = (self.clock+dt) % self.PERIOD
        return False

    def use(self, story, position):
        index = reached(position, [cell for cell, _ in self.plates])
        if index is None or index in self.found:
            return False
        if not self.lit(self.plates[index][0]):
            story.message = "The plate is blank in the dark. Wait for the light."
            return False
        self.found.append(index)
        return True

    def draw(self, story, brush, position, current):
        for index, (cell, signs) in enumerate(self.plates):
            brush.model("stele", cell)
            if current and (index in self.found or self.lit(cell)):
                for step, sign in enumerate(signs):
                    brush.symbol(cell, 2.2, sign, gold=index in self.found, side=(step-(len(signs)-1)/2)*.85)
        if current:
            x, y, z = self.tower
            for spread in (-.09, 0, .09):
                brush.shapes(("sweep",), lambda: (((0, 0, 11), (.12, .12, 22), WHITE),),
                             (x+.5, y+self.height, z+.5), 1., self.clock/self.PERIOD+spread/math.tau)


class Silhouettes(Task):
    """Carved objects to turn: from each side they throw another shadow on the wall behind them."""

    fields = ("turns",)
    SIZE = .3

    def __init__(self, goal, clue, solution, objects, wall, **options):
        """`objects` holds (cell, sign of the front, sign of the side, first turn, wanted sign); the wall is at z."""
        super().__init__(goal, clue, solution, **options)
        self.objects, self.wall = objects, wall
        self.turns = [turn for _, _, _, turn, _ in objects]

    def consoles(self):
        return [cell for cell, *_ in self.objects]

    def shadow(self, index):
        _, front, side, _, _ = self.objects[index]
        return side if self.turns[index] % 2 else front

    def right(self):
        return [self.shadow(index) == item[4] for index, item in enumerate(self.objects)]

    def done(self, story):
        return all(self.right())

    def target(self, story, position):
        cells = self.consoles()
        return closest(position, [cell for cell, on in zip(cells, self.right()) if not on] or cells)

    def dial(self, story, position):
        return None if reached(position, self.consoles()) is None else ("Carved stone", TURNS)

    def turn(self, story, position, choice):
        index = reached(position, self.consoles())
        if index is None:
            return False
        self.turns[index] = (self.turns[index]+(1 if choice else -1)) % 4
        return True

    @staticmethod
    def carved(front, side):
        """Boxes seen as one sign from the front and as the other one from the side."""
        for row, (a, b) in enumerate(zip(SYMBOLS[front], SYMBOLS[side])):
            for column, mark in enumerate(a):
                for depth, other in enumerate(b):
                    if mark == other == "#":
                        yield ((column-2)*.2, (2-row)*.2, (depth-2)*.2), (.2, .2, .2), CLOTHING

    def picture(self, brush, sign, material, at, size):
        def parts():
            for row, line in enumerate(SYMBOLS[sign]):
                for column, mark in enumerate(line):
                    if mark == "#":
                        yield ((column-2)*size, (2-row)*size, 0), (size, size, .06), material
        brush.shapes(("shadow", sign, material, size), parts, at)

    def draw(self, story, brush, position, current):
        for index, (cell, front, side, _, wanted) in enumerate(self.objects):
            x, y, z = cell
            brush.shapes(("carved", front, side), lambda: self.carved(front, side), (x+.5, y+1.7, z+.5), 1., self.turns[index]/4)
            if current:
                self.picture(brush, self.shadow(index), DARK, (x+.5, y+1.7, self.wall+1.04), self.SIZE)
                self.picture(brush, wanted, GOLD, (x+.5, y+4., self.wall+1.04), .16)


class Maze(Task):
    """Moon doors shut in the light of their lamp, sun doors in its absence."""

    fields = ("states", "crossed")

    def __init__(self, goal, clue, solution, lamps, doors, end, material, **options):
        """`lamps` holds (cell, sign, door); `doors` gives the blocks of each door."""
        super().__init__(goal, clue, solution, **options)
        self.lamps, self.doors, self.end, self.material = lamps, doors, end, material
        self.states, self.crossed = [True]*len(lamps), False

    def done(self, story):
        return self.crossed

    def closed(self, door):
        return any(state == (sign == "moon") for (_, sign, index), state in zip(self.lamps, self.states) if index == door)

    def apply(self, story):
        for door, cells in self.doors.items():
            shut = not self.crossed and self.closed(door)
            for cell in cells:
                story.world.set(cell, self.material if shut else None)

    def target(self, story, position):
        for door, cells in self.doors.items():
            if self.closed(door):
                return closest(position, [cell for (cell, sign, index), state in zip(self.lamps, self.states)
                                          if index == door and state == (sign == "moon")])
        return self.end

    def use(self, story, position):
        index = reached(position, [cell for cell, _, _ in self.lamps])
        if index is None:
            return False
        self.states[index] = not self.states[index]
        self.apply(story)
        return True

    def tick(self, story, position, dt):
        if not self.crossed and distance(position, self.end) < 1.6:
            self.crossed = True
            self.apply(story)
            return True
        return False

    def draw(self, story, brush, position, current):
        for (cell, sign, _), on in zip(self.lamps, self.states):
            brush.model("moon lamp" if on else "dark lamp", cell)
            if current:
                brush.symbol(cell, 2.7, sign, gold=on)
        if current:
            brush.model("goal", self.end)


class Bloom(Task):
    """Flowers which open in turn, only while the moon is up."""

    fields = ("picked",)
    DAY = 16.

    def __init__(self, goal, clue, solution, cells, board, item, **options):
        super().__init__(goal, clue, solution, **options)
        self.cells, self.board, self.item = cells, board, item
        self.picked, self.clock = [], 0.

    def done(self, story):
        return len(self.picked) == len(self.cells)

    def night(self):
        return self.clock > .35*self.DAY

    def open(self, index):
        start = .35+.09*index
        return start < self.clock/self.DAY < start+.28

    def target(self, story, position):
        left = [index for index in range(len(self.cells)) if index not in self.picked]
        ready = [index for index in left if self.open(index)]
        return closest(position, [self.cells[index] for index in ready or left or [0]])

    def tick(self, story, position, dt):
        self.clock = (self.clock+dt) % self.DAY
        return False

    def use(self, story, position):
        index = reached(position, self.cells)
        if index is None or index in self.picked:
            return False
        if not self.open(index):
            story.message = "The bud is closed."
            return False
        self.picked.append(index)
        story.add(self.item)
        return True

    def draw(self, story, brush, position, current):
        if not current:
            return
        for index, cell in enumerate(self.cells):
            if index not in self.picked:
                brush.model("night flower" if self.open(index) else "bud", cell, 1.3)
        brush.model("post", self.board)
        brush.symbol(self.board, 2.2, "moon" if self.night() else "sun")
        brush.row(self.board, 1.5, [self.clock > self.DAY*step/6 for step in range(6)])


class Slide(Task):
    """Iron weights which slide together towards the magnet switched on, until something stops them."""

    fields = ("weights",)

    def __init__(self, goal, clue, solution, corner, size, start, marks, walls, magnets, reset, **options):
        """Board of `size` squares from `corner`; `magnets` holds the cell of each side, in the order of WAYS."""
        super().__init__(goal, clue, solution, **options)
        self.corner, self.size, self.start, self.marks, self.walls = corner, size, start, marks, walls
        self.magnets, self.reset = magnets, reset
        self.weights = [list(cell) for cell in start]
        self.before, self.since = self.weights, 9.

    def consoles(self):
        return [*self.magnets, self.reset]

    def moved(self, weights, way):
        """Places of the weights once a magnet has pulled them."""
        dx, dz = WAYS[way]
        result = [tuple(cell) for cell in weights]
        for index in sorted(range(len(result)), key=lambda index: -result[index][0]*dx-result[index][1]*dz):
            while True:
                a, b = result[index][0]+dx, result[index][1]+dz
                if not (0 <= a < self.size and 0 <= b < self.size) or (a, b) in self.walls or (a, b) in result:
                    break
                result[index] = a, b
        return [list(cell) for cell in result]

    def done(self, story):
        return {tuple(cell) for cell in self.weights} == set(self.marks)

    def target(self, story, position):
        return closest(position, self.magnets)

    def use(self, story, position):
        index = reached(position, self.consoles())
        if index is None or self.done(story):
            return False
        after = [list(cell) for cell in self.start] if index == 4 else self.moved(self.weights, index)
        self.before, self.weights, self.since = self.weights, after, 0.
        return True

    def tick(self, story, position, dt):
        self.since += dt
        return False

    def draw(self, story, brush, position, current):
        x, y, z = self.corner
        share = min(1., self.since*2.5)
        for a, b in self.marks:
            brush.shapes(("mark",), lambda: (((0, .03, 0), (.96, .06, .96), GOLD), ((0, .05, 0), (.7, .06, .7), DARK)),
                         (x+a+.5, y, z+b+.5))
        for a, b in self.walls:
            brush.shapes(("stop",), lambda: (((0, .4, 0), (.9, .8, .9), FRAME),), (x+a+.5, y, z+b+.5))
        for old, new in zip(self.before, self.weights):
            a, b = (p+(q-p)*share for p, q in zip(old, new))
            brush.add("weight", (x+a+.5, y+.05, z+b+.5))
        if current:
            for way, cell in enumerate(self.magnets):
                brush.arrow(cell, 1.5, way/4, True)
            brush.symbol(self.reset, 1.7, "cycle", gold=False)


class Pairs(Task):
    """Stelae turned over two by two: equal signs stay visible."""

    fields = ("found",)

    def __init__(self, goal, clue, solution, spots, **options):
        """`spots` holds (cell, sign), each sign twice."""
        super().__init__(goal, clue, solution, **options)
        self.spots, self.found = spots, []
        self.shown, self.wait = [], 0.

    def done(self, story):
        return len(self.found) == len(self.spots)

    def target(self, story, position):
        return closest(position, [cell for index, (cell, _) in enumerate(self.spots) if index not in self.found]
                       or [self.spots[0][0]])

    def use(self, story, position):
        index = reached(position, [cell for cell, _ in self.spots])
        if index is None or index in self.found or index in self.shown:
            return False
        if len(self.shown) == 2:
            self.shown = []
        self.shown.append(index)
        if len(self.shown) == 2:
            a, b = self.shown
            self.wait = 2.5
            if self.spots[a][1] == self.spots[b][1]:
                self.found += self.shown
                self.shown = []
        return True

    def tick(self, story, position, dt):
        if len(self.shown) == 2:
            self.wait -= dt
            if self.wait <= 0:
                self.shown = []
        return False

    def draw(self, story, brush, position, current):
        for index, (cell, sign) in enumerate(self.spots):
            brush.model("stele", cell)
            if index in self.found or current and index in self.shown:
                brush.symbol(cell, 2.2, sign, gold=index in self.found)


class Match(Task):
    """Things to carry one by one to the place which bears the matching sign."""

    fields = ("placed", "carried")

    def __init__(self, goal, clue, solution, sources, places, model, **options):
        """`sources` and `places` hold (cell, sign) in the same order of pairs; `model` draws the thing of a pair."""
        super().__init__(goal, clue, solution, **options)
        self.sources, self.places, self.model = sources, places, model
        self.placed, self.carried = [], None

    def consoles(self):
        return [cell for cell, _ in self.places]

    def done(self, story):
        return len(self.placed) == len(self.places)

    def target(self, story, position):
        if self.carried is not None:
            return self.places[self.carried][0]
        return closest(position, [cell for index, (cell, _) in enumerate(self.sources) if index not in self.placed]
                       or [self.places[0][0]])

    def use(self, story, position):
        if self.carried is None:
            left = [index for index in range(len(self.sources)) if index not in self.placed]
            index = reached(position, [self.sources[index][0] for index in left])
            if index is None:
                return False
            self.carried = left[index]
            return True
        index = reached(position, self.consoles())
        if index is None or index in self.placed:
            return False
        if index != self.carried:
            story.message = "It does not fit there."
            self.carried = None
            return True
        self.placed.append(index)
        self.carried = None
        return True

    def draw(self, story, brush, position, current):
        def show(index, cell, lift):
            name, scale = self.model(index)
            brush.add(name, (cell[0]+.5, cell[1]+lift, cell[2]+.5), scale, (brush.clock*.08 % 1., 0, 0))

        for index, ((cell, sign), (place, function)) in enumerate(zip(self.sources, self.places)):
            if index in self.placed:
                show(index, place, 1.4)
            elif current:
                if index == self.carried:
                    x, y, z = position
                    away = math.atan2(place[0]+.5-x, place[2]+.5-z)
                    show(index, (x-.5+.9*math.sin(away), y, z-.5+.9*math.cos(away)), 1.)
                else:
                    show(index, cell, 1.4)
                    brush.symbol(cell, 2.4, sign)
                brush.symbol(place, 2.1, function, gold=index == self.carried)


class Ages(Task):
    """A room which exists in three ages; one dial shows them in turn."""

    fields = ("age", "seen")
    PRESENT = 1

    def __init__(self, goal, clue, solution, cell, wanted, place, blocks, needed=None, **options):
        """`wanted` is the age in which `place` must be visited, `blocks` the room in each age."""
        super().__init__(goal, clue, solution, **options)
        self.cell, self.wanted, self.place, self.blocks = cell, wanted, place, blocks
        self.age, self.seen = self.PRESENT, False

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return self.seen

    def target(self, story, position):
        return self.place if self.age == self.wanted else self.cell

    def dial(self, story, position):
        return ("Ages", ("Earlier", "Later")) if near(position, self.cell) else None

    def show(self, story, age):
        for state in self.blocks:
            for cell in state:
                if cell not in self.blocks[age]:
                    story.world.set(cell, None)
        for cell, material in self.blocks[age].items():
            story.world.set(cell, material)

    def apply(self, story):
        self.show(story, self.age)

    def leave(self, story):
        self.age = self.wanted if self.wanted > self.PRESENT else self.PRESENT
        self.show(story, self.age)
        super().leave(story)

    def turn(self, story, position, choice):
        age = max(0, min(2, self.age+(1 if choice else -1)))
        if age == self.age or not near(position, self.cell):
            return False
        self.age = age
        self.show(story, age)
        return True

    def use(self, story, position):
        if not near(position, self.place):
            return False
        if self.age != self.wanted:
            story.message = "Not in this age."
            return False
        self.seen = True
        return True

    def draw(self, story, brush, position, current):
        if current:
            brush.row(self.cell, 2.1, [index == self.wanted for index in range(3)])
            brush.row(self.cell, 1.6, [index != self.age for index in range(3)])
            if self.age == self.wanted:
                brush.frame(self.place)


class Flight(Route):
    """Rings to cross in the air, joined by a stream of lights."""

    def draw(self, story, brush, position, current):
        places = [self.start, *self.points]
        for index, cell in enumerate(self.points):
            x, _, z = places[index]
            turn = math.atan2(cell[0]-x, cell[2]-z)/math.tau
            size = 1.5+.12*math.sin(brush.clock*3)*(index == self.passed)
            brush.add("ring", (cell[0]+.5, cell[1]+.5, cell[2]+.5), size, (turn, 0, 0))
        if not current or self.done(story):
            return
        a, b = places[self.passed], places[self.passed+1]
        length = math.dist(a, b)
        for step in range(int(length/3)):
            share = ((brush.clock*6+step*3) % length)/length
            brush.shapes(("stream",), lambda: (((0, 0, 0), (.16, .16, .5), WHITE),),
                         tuple(p+.5+(q-p)*share for p, q in zip(a, b)), 1., math.atan2(b[0]-a[0], b[2]-a[2])/math.tau)


class Swing(Dials):
    """Pendulums: each swings as many times as its setting before a rest."""

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        for dial, value in zip(self.dials, self.values):
            x, y, z = dial.cell
            beat = (brush.clock*.9) % (value+1.5)
            angle = .09*math.sin(math.tau*beat) if beat < value else 0.
            brush.model("pendulum", (x, y, z-2))
            brush.add("bob", (x+.5, y+2.5, z-1.5), 1., (0, 0, angle))
