"""Puzzles of the world without a day: lamps to share out, shadows to move, stars to aim at and far lights to join."""

import math

from .drowned_puzzles import Furnish
from .lighthouse import CRYSTAL, LANTERN, SCARLET, SLATE, WHITE
from .models import GOLD, GREY, SYMBOLS
from .realms_puzzles import Seek, Slide, reached
from .tasks import Dials, Route, Spots, Task, closest, distance, near
from .voxels import DARK, FRAME, VIOLET

SYMBOLS.update({
    "bar": ("..#..", "..#..", "..#..", "..#..", "..#.."),
    "star": ("..#..", "#####", ".###.", ".###.", "#...#"),
    "lens": ("..#..", ".###.", ".###.", ".###.", "..#.."),
    "lock": (".###.", ".#.#.", "#####", "##.##", "#####"),
    "book": ("##.##", "#.#.#", "#.#.#", "#.#.#", "#####"),
})


def panel(brush, key, cell, height, squares, side, size=.16):
    """Upright picture which faces the player: `squares` gives (column, row, material) from the top left."""
    def parts():
        middle = (side-1)/2
        yield (0, 0, .06), ((side+.8)*size, (side+.8)*size, .06), DARK
        for column, row, material in squares:
            yield ((column-middle)*size, (middle-row)*size, 0), (size*.8, size*.8, .1), material
    at, turn = brush.side(cell, height, .3)
    brush.shapes(key, parts, at, 1., turn)


class Signs(Spots):
    """Furniture which all looks alike, but for its sign: one holds what is wanted."""

    def __init__(self, goal, clue, solution, model, cells, signs, decoys, **options):
        """`signs` follows the cells, then the decoys."""
        super().__init__(goal, clue, solution, cells=cells, decoys=decoys, look="fit", **options)
        self.furniture, self.signs = model, signs

    def draw(self, story, brush, position, current):
        for cell, sign in zip((*self.cells(story), *self.decoys), self.signs):
            brush.model(self.furniture, cell)
            if current:
                brush.symbol(cell, 2.2, sign, gold=False)


class Talk(Spots):
    """People to meet, who say a few words."""

    def __init__(self, goal, clue, solution, cells, lines, **options):
        super().__init__(goal, clue, solution, cells=cells, look="fit", **options)
        self.lines = lines

    def use(self, story, position):
        before = list(self.hits)
        if not super().use(story, position):
            return False
        for index, hits in enumerate(self.hits):
            if hits > before[index]:
                story.message = self.lines[index]
        return True

    def draw(self, story, brush, position, current):
        for index, (x, y, z) in enumerate(self.cells(story)):
            away = math.atan2(position[0]-x-.5, position[2]-z-.5)+math.pi if current else index*2.1
            brush.person((x+.5, y, z+.5), 0., away, index % 3, raised=.3 if current and self.hits[index] else 0.)
            if current and not self.hits[index]:
                brush.symbol((x, y, z), 2.5, "lamp")


class Patch(Furnish):
    """Plants which need a while between two gestures."""

    fields = ("hits", "pressed", "waited", "ages")
    GROW = 5.

    def __init__(self, goal, clue, solution, kind, **options):
        super().__init__(goal, clue, solution, per=2, look="fit", **options)
        self.kind, self.ages = kind, []

    def use(self, story, position):
        cells = self.cells(story)
        self.ages += [0.]*(len(cells)-len(self.ages))
        found = [index for index in self.left(story) if near(position, cells[index])]
        if found:
            index = min(found, key=lambda index: distance(position, cells[index]))
            if self.hits[index] and self.ages[index] < self.GROW:
                story.message = "It is still growing."
                return False
        return super().use(story, position)

    def tick(self, story, position, dt):
        for index, age in enumerate(self.ages):
            if self.hits[index] == 1 and age < self.GROW:
                self.ages[index] = age+dt
        return super().tick(story, position, dt)

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        for index, cell in enumerate(self.cells(story)):
            if self.hits[index] == 1:
                brush.model(self.kind, cell, .2+.8*min(1., (self.ages[index] if index < len(self.ages) else 0.)/self.GROW))


class Cover(Task):
    """A few lamps to hang on many posts, so that a whole way is lit."""

    fields = ("lit",)

    def __init__(self, goal, clue, solution, posts, way, lamps, reach, **options):
        super().__init__(goal, clue, solution, **options)
        self.posts, self.way, self.lamps, self.reach = posts, way, lamps, reach
        self.lit = []

    def glows(self):
        return [self.posts[index] for index in self.lit]

    def bright(self, cell):
        return any(math.hypot(cell[0]-x, cell[2]-z) <= self.reach for x, _, z in self.glows())

    def done(self, story):
        return all(self.bright(cell) for cell in self.way)

    def target(self, story, position):
        return closest(position, self.posts)

    def use(self, story, position):
        index = reached(position, self.posts)
        if index is None:
            return False
        if index in self.lit:
            self.lit.remove(index)
        elif len(self.lit) >= self.lamps:
            story.message = "No lantern left: take one back."
            return False
        else:
            self.lit.append(index)
        return True

    def draw(self, story, brush, position, current):
        for index, cell in enumerate(self.posts):
            if index in self.lit:
                brush.model("street lamp", cell)
            elif current:
                brush.model("bare post", cell)
        if current:
            for cell in self.way:
                on = self.bright(cell)
                brush.shapes(("way", on), lambda: (((0, .03, 0), (.7, .05, .7), GOLD if on else DARK),), (cell[0]+.5, cell[1], cell[2]+.5))
            for index in range(self.lamps-len(self.lit)):
                brush.shapes(("spare",), lambda: (((0, 0, 0), (.24, .3, .24), GOLD),),
                             brush.side(self.target(story, position), 2.6, .3, (index-(self.lamps-1)/2)*.4)[0])


class Sorting(Task):
    """Crystals which pulse more or less often, to carry to the right tray."""

    fields = ("placed", "carried")

    def __init__(self, goal, clue, solution, crystals, trays, **options):
        """`crystals` holds (cell, pulses), `trays` (cell, pulses accepted, sign)."""
        super().__init__(goal, clue, solution, **options)
        self.crystals, self.trays = crystals, trays
        self.placed, self.carried = [], None

    def done(self, story):
        return len(self.placed) == len(self.crystals)

    def target(self, story, position):
        if self.carried is not None:
            return next(cell for cell, pulses, _ in self.trays if self.crystals[self.carried][1] in pulses)
        left = [cell for index, (cell, _) in enumerate(self.crystals) if index not in self.placed]
        return closest(position, left or [self.trays[0][0]])

    def use(self, story, position):
        if self.carried is None:
            index = reached(position, [cell for cell, _ in self.crystals])
            if index is None or index in self.placed:
                return False
            self.carried = index
            return True
        index = reached(position, [cell for cell, _, _ in self.trays])
        if index is None:
            return False
        if self.crystals[self.carried][1] not in self.trays[index][1]:
            story.message = "It does not beat like the others of this tray."
            return False
        self.placed, self.carried = [*self.placed, self.carried], None
        return True

    def shown(self, brush, at, pulses, heard=False):
        """A crystal whose size follows its pulses."""
        beat = max(0., math.sin(brush.clock*pulses*1.6))**4
        if heard:
            ring(brush, at, pulses)
        brush.add("low crystal" if pulses < 4 else "high crystal", at, .8+.35*beat, (brush.clock*.05 % 1., 0, 0))

    def draw(self, story, brush, position, current):
        for index, (cell, pulses, sign) in enumerate(self.trays):
            brush.shapes(("tray",), lambda: (((0, .3, 0), (1.6, .6, 1.2), SLATE), ((0, .64, 0), (1.4, .08, 1.), GOLD)),
                         (cell[0]+.5, cell[1], cell[2]+.5))
            if current:
                brush.symbol(cell, 2.5, sign)
            for step, item in enumerate(item for item in self.placed if self.crystals[item][1] in pulses):
                self.shown(brush, (cell[0]+.1+.4*step, cell[1]+.7, cell[2]+.5), self.crystals[item][1])
        if not current:
            return
        # Only one crystal is heard: the one carried, or the closest.
        left = [index for index in range(len(self.crystals)) if index not in self.placed]
        singer = None if self.carried is not None or not left else min(left, key=lambda index: distance(position, self.crystals[index][0]))
        for index, (cell, pulses) in enumerate(self.crystals):
            if index not in self.placed and index != self.carried:
                self.shown(brush, (cell[0]+.5, cell[1], cell[2]+.5), pulses, index == singer)
                brush.row(cell, 1.7, [True]*pulses)
        if self.carried is not None:
            x, y, z = position
            a, _, c = self.target(story, position)
            way = math.atan2(a+.5-x, c+.5-z)
            self.shown(brush, (x+.9*math.sin(way), y+.8, z+.9*math.cos(way)), self.crystals[self.carried][1], True)


def ring(brush, at, pulses):
    """Note of a crystal, at the moment when it swells."""
    count = math.floor((brush.clock*pulses*1.6-math.pi/2)/math.tau)
    if brush.beat(("crystal", pulses), count):
        near_ = max(0., 1-math.dist(at, brush.position)/11)
        if near_:
            brush.call("crystal_low" if pulses < 4 else "crystal_high", .55*near_, at)


class Crossing(Route):
    """Lamps to reach one after the other. Between them the lantern weakens and the shadows come closer."""

    SAFE, LOSS = 4.5, 9.     # radius of the light of a lamp, and what the lantern loses in a second
    left, caught = 100., False

    def tick(self, story, position, dt):
        last = self.points[self.passed-1] if self.passed else self.points[0]
        lit = [*self.points[:self.passed], self.points[0]]
        if self.done(story) or any(distance(position, cell) < self.SAFE for cell in lit) or not self.passed:
            self.left = min(100., self.left+80*dt)
        else:
            self.left -= self.LOSS*dt
            if self.left <= 0:
                self.left = 100.
                position[:] = last[0]+.5, float(last[1]), last[2]+1.5
                story.message = "The shadows close in: you step back to the last lamp."
                self.caught = True
                return True
        return super().tick(story, position, dt)

    def draw(self, story, brush, position, current):
        for index, cell in enumerate(self.points):
            brush.model("street lamp" if index < self.passed or not current else "bare post", cell)
        if not current:
            return
        if self.caught:
            self.caught = False
            brush.call("shadow_2", .8)
        brush.beacon(self.points[self.passed], True, True, False)
        x, y, z = position
        if distance(position, self.points[0]) < 70:
            for index in range(7):
                angle = math.tau*index/7+.3*math.sin(brush.clock*.4+index)
                far = 3.+7*self.left/100+.8*math.sin(brush.clock*.9+index*2)
                shadow(brush, (x+far*math.sin(angle), y, z+far*math.cos(angle)), angle, index)
        brush.gauge(self.points[self.passed], self.left, 100, 100)


def shadow(brush, at, angle, index=0, scale=1.):
    """A creature of shadow which looks towards the light."""
    x, y, z = at
    brush.loop("murmur", at, .5, 24)
    if brush.beat(("shadow", index), math.floor(brush.clock/(16+2.3*(index % 5))+index*.37)):
        far = math.dist(at, brush.position)
        if far < 26:
            brush.call(f"shadow_{1+index % 3}", .5*(1-far/26), at)
    y += .12+.1*math.sin(brush.clock*1.7+index)
    brush.add("shadow", (x, y, z), scale*(1.+.05*math.sin(brush.clock*2.3+index)), ((angle+math.pi)/math.tau, 0, 0))


class Reveal(Seek):
    """Prints which only show under the shadow light of the lantern."""

    fields = ("found", "dark")
    dark = False

    def dial(self, story, position):
        away = min(distance(position, cell) for cell in self.cells)
        return ("Lantern", ("White light", "Shadow light")) if away < 30 else None

    def turn(self, story, position, choice):
        if self.dial(story, position) is None or self.dark == bool(choice):
            return False
        self.dark = bool(choice)
        return True

    def use(self, story, position):
        if not self.dark and reached(position, self.cells) is not None:
            story.message = "The ground looks bare in this light."
            return False
        return super().use(story, position)

    def draw(self, story, brush, position, current):
        for index, cell in enumerate(self.cells):
            if index in self.found or current and self.dark and distance(position, cell) < self.SIGHT:
                glow = GOLD if index in self.found else VIOLET
                brush.shapes(("print", glow), lambda: (((0, .04, 0), (.5, .06, .7), glow), *(((x, .04, -.55), (.16, .06, .3), glow) for x in (-.26, 0, .26))),
                             (cell[0]+.5, cell[1], cell[2]+.5), 1., index*.13)
        if current and self.dark:
            x, y, z = position
            brush.shapes(("dim ring",), lambda: tuple(((1.6*math.sin(a*.524), .05, 1.6*math.cos(a*.524)), (.14, .05, .14), VIOLET) for a in range(12)),
                         (x, y, z), 1., brush.clock*.04 % 1.)


class Herd(Slide):
    """A creature of shadow which runs away from the lantern just lit, until something stops it."""

    lamp = None

    def moved(self, weights, way):
        return super().moved(weights, (way+2) % 4)

    def use(self, story, position):
        index = reached(position, self.consoles())
        if super().use(story, position):
            self.lamp = index if index != 4 else None
            return True
        return False

    def draw(self, story, brush, position, current):
        x, y, z = self.corner
        share = min(1., self.since*2.)
        for a, b in self.marks:
            brush.shapes(("exit",), lambda: (((0, .03, 0), (.96, .06, .96), GOLD), ((0, .05, 0), (.7, .06, .7), DARK)), (x+a+.5, y, z+b+.5))
        for a, b in self.walls:
            brush.shapes(("trunk stop",), lambda: (((0, .5, 0), (.8, 1., .8), FRAME), ((0, 1.05, 0), (.5, .1, .5), WHITE)), (x+a+.5, y, z+b+.5))
        if not current:
            return
        (a, b), (c, d) = self.before[0], self.weights[0]
        shadow(brush, (x+a+(c-a)*share+.5, y, z+b+(d-b)*share+.5), math.atan2(c-a, d-b)+math.pi, 0, .8)
        for way, cell in enumerate(self.magnets):
            brush.model("street lamp" if way == self.lamp else "bare post", cell, .7, 0., 1.)
        brush.symbol(self.reset, 1.7, "cycle", gold=False)


class Stars(Task):
    """A telescope to aim at the three fixed stars."""

    fields = ("aim", "found")
    SIDE = 9

    def __init__(self, goal, clue, solution, cell, stars, others, **options):
        super().__init__(goal, clue, solution, **options)
        self.cell, self.stars, self.others = cell, stars, others
        self.aim, self.found = [4, 7], []

    def consoles(self):
        return [self.cell]

    def done(self, story):
        return len(self.found) == len(self.stars)

    def target(self, story, position):
        return self.cell

    def dial(self, story, position):
        return ("Telescope", ("Left", "Right", "Up", "Down")) if near(position, self.cell) else None

    def turn(self, story, position, choice):
        if not near(position, self.cell):
            return False
        axis, way = choice // 2, 1 if choice % 2 else -1
        value = max(0, min(self.SIDE-1, self.aim[axis]+way))
        if value == self.aim[axis]:
            return False
        self.aim[axis] = value
        return True

    def use(self, story, position):
        if not near(position, self.cell):
            return False
        here = tuple(self.aim)
        if here not in self.stars or self.stars.index(here) in self.found:
            story.message = "No fixed star in the glass."
            return False
        self.found.append(self.stars.index(here))
        return True

    def draw(self, story, brush, position, current):
        if not current:
            return
        a, b = self.aim
        squares = [(x, y, WHITE) for x, y in self.others]
        squares += [(x, y, GOLD if index in self.found else CRYSTAL) for index, (x, y) in enumerate(self.stars)]
        squares += [(a+x, b+y, SCARLET) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= a+x < self.SIDE and 0 <= b+y < self.SIDE]
        panel(brush, ("sky chart", a, b, tuple(self.found)), self.cell, 2.5, squares, self.SIDE)


class Plot(Task):
    """Slabs of a grid to light like a drawing."""

    fields = ("lit",)

    def __init__(self, goal, clue, solution, corner, board, wanted, side=4, **options):
        """`wanted` holds (column, row) from the corner."""
        super().__init__(goal, clue, solution, **options)
        self.board, self.wanted, self.side = board, sorted(wanted), side
        x, y, z = corner
        self.cells = [(x+2*(index % side), y, z+2*(index//side)) for index in range(side*side)]
        self.lit = []

    def consoles(self):
        return [self.board]

    def picture(self):
        return sorted((index % self.side, index//self.side) for index in self.lit)

    def done(self, story):
        return self.picture() == self.wanted

    def target(self, story, position):
        return self.cells[len(self.cells)//2+1]

    def use(self, story, position):
        index = reached(position, self.cells)
        if index is None or distance(position, self.cells[index]) > 1.6:
            return False
        if index in self.lit:
            self.lit.remove(index)
        else:
            self.lit.append(index)
        return True

    def draw(self, story, brush, position, current):
        nearest = reached(position, self.cells) if current else None
        for index, cell in enumerate(self.cells):
            on = index in self.lit
            brush.shapes(("grid slab", on), lambda: (((0, .04, 0), (1.7, .08, 1.7), SLATE), ((0, .08, 0), (1.1, .06, 1.1), GOLD if on else GREY)),
                         (cell[0]+.5, cell[1], cell[2]+.5))
            if index == nearest and distance(position, cell) <= 1.6:
                brush.frame(cell)
        if current:
            squares = [(x, y, GOLD if (x, y) in self.wanted else GREY) for x in range(self.side) for y in range(self.side)]
            panel(brush, ("star grid", tuple(self.wanted)), self.board, 2.3, squares, self.side, .3)


class Focus(Dials):
    """A receiver to bring where the rays of a lens meet."""

    def __init__(self, goal, clue, solution, dial, lens, **options):
        super().__init__(goal, clue, solution, [dial], **options)
        self.lens = lens

    def draw(self, story, brush, position, current):
        super().draw(story, brush, position, current)
        x, y, z = self.lens
        value, goal = self.values[0], self.dials[0].goal
        brush.model("lens stand", self.lens)
        brush.add("receiver", (x+.5+value, y, z+.5), 1., (.25, 0, 0))
        if not current:
            return
        # Drops of light follow both rays; the spot is what they draw on the receiver.
        for side in (-1, 1):
            for step in range(int(2*value)):
                far = (step+brush.clock*3 % 1.)/2
                brush.shapes(("drop of light",), lambda: (((0, 0, 0), (.1, .1, .1), LANTERN),),
                             (x+.5+far, y+1.5+side*.6*(1-far/goal), z+.5))
        wide = .12+.6*abs(1-value/goal)
        brush.shapes(("spot",), lambda: (((0, 0, 0), (.1, 1.6, 1.6), LANTERN),), (x+.42+value, y+1.5, z+.5), wide)


class Sight(Task):
    """Far lights to look at from a high place, to join them to it."""

    fields = ("joined",)
    guided = False
    WIDE, HIGH = .07, .3     # radians around the direction

    def __init__(self, goal, clue, solution, cell, marks, **options):
        """`marks` holds the points to look at."""
        super().__init__(goal, clue, solution, **options)
        self.cell, self.marks, self.joined = cell, marks, []

    def done(self, story):
        return len(self.joined) == len(self.marks)

    def target(self, story, position):
        return self.cell

    def seen(self, story, position):
        """Light in front of the eyes, or None."""
        yaw, pitch = story.looking
        for index, (x, y, z) in enumerate(self.marks):
            dx, dy, dz = x-position[0], y-position[1]-1.6, z-position[2]
            if abs(math.remainder(math.atan2(dx, dz)-yaw, math.tau)) < self.WIDE and abs(math.atan2(dy, math.hypot(dx, dz))-pitch) < self.HIGH:
                return index
        return None

    def use(self, story, position):
        if distance(position, self.cell) > 14 or abs(position[1]-self.cell[1]) > 4:
            return False
        index = self.seen(story, position)
        if index is None or index in self.joined:
            story.message = "Look straight at a light which blinks."
            return False
        self.joined.append(index)
        return True

    def draw(self, story, brush, position, current):
        if not current:
            return
        for index, mark in enumerate(self.marks):
            joined = index in self.joined
            size = 5. if joined else 4.+3.5*max(0., math.sin(brush.clock*3+index*1.7))
            afar(brush, ("signal light", joined), lambda: (((0, 0, 0), (1, 1, 1), GOLD if joined else CRYSTAL),), mark, size)
            if joined:
                beam(brush, mark, (self.cell[0]+.5, self.cell[1]+3., self.cell[2]+.5))
        brush.row(self.cell, 1.7, [index in self.joined for index in range(len(self.marks))])


def afar(brush, key, parts, at, scale):
    """Draw something at any distance."""
    kept, brush.position = brush.position, at
    brush.shapes(key, parts, at, scale)
    brush.position = kept


def beam(brush, start, end, wide=1.):
    """Ray of light through the sky between two points."""
    flat, long = math.hypot(end[0]-start[0], end[2]-start[2]), math.dist(start, end)
    if long < .1:
        return
    middle = tuple((a+b)/2 for a, b in zip(start, end))
    kept, brush.position = brush.position, middle
    name = "great ray" if wide >= 2 else "light ray" if long*wide > 60 else "wide ray"
    brush.add(name, middle, long, (math.atan2(end[0]-start[0], end[2]-start[2])/math.tau, -math.atan2(end[1]-start[1], flat)/math.tau, 0))
    brush.position = kept
