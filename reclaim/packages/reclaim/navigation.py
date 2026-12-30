"""Ways on foot over the relief, from cell to cell, never up a wall nor through a building."""
from bisect import bisect_right
from heapq import heappop, heappush
import math

STEEP = .6          # metres per metre: nobody walks on a steeper cell
SEARCH = 2500       # cells looked at before going through the camp instead
AHEAD = 14          # cells a straight line may replace


class Route:
    """Points in metres, walked by distance from the first one, up to `short` metres before the last."""

    def __init__(self, points):
        self.short = 0.
        self.points = points if len(points) > 1 else points * 2
        self.marks = [0.]
        for (ax, az), (bx, bz) in zip(self.points, self.points[1:]):
            self.marks.append(self.marks[-1] + math.hypot(bx - ax, bz - az))

    @property
    def length(self):
        return max(0., self.marks[-1] - self.short)

    def at(self, distance):
        """(x, z, heading) at this distance; heading 0 looks towards +z."""
        distance = min(self.length, max(0., distance))
        k = min(len(self.points) - 2, bisect_right(self.marks, distance) - 1)
        (ax, az), (bx, bz) = self.points[k], self.points[k + 1]
        t = (distance - self.marks[k]) / ((self.marks[k + 1] - self.marks[k]) or 1.)
        return ax + t * (bx - ax), az + t * (bz - az), math.atan2(bx - ax, bz - az)


class Paths:
    """Ways between any two points, and from everywhere to the home point, worked out once for each state of the relief."""

    def __init__(self, terrain, home, closed=()):
        self.terrain, self.home, self.closed = terrain, home, frozenset(closed)
        self.update()

    def update(self):
        """Follow the relief as it is now."""
        terrain = self.terrain
        cells = terrain.cells
        self.version = terrain.version
        self.side = side = cells + 2        # a closed row all around
        self.hard = hard = [0.] * (side * side)     # effort for a metre, 0 where nobody walks
        heights, row, double = terrain.heights, terrain.side, 2 * terrain.cell_m
        for j in range(cells):
            for i in range(cells):
                n = j * row + i
                a, b, c, d = heights[n], heights[n + 1], heights[n + row], heights[n + row + 1]
                steep = math.hypot(b + d - a - c, c + d - a - b) / double
                if steep < STEEP and (i, j) not in self.closed:
                    hard[(j + 1) * side + i + 1] = 1 + 2 * steep
        diagonal = math.sqrt(2)
        self.around = ((1, 1., 0, 0), (-1, 1., 0, 0), (side, 1., 0, 0), (-side, 1., 0, 0),
                       (side + 1, diagonal, side, 1), (side - 1, diagonal, side, -1),
                       (1 - side, diagonal, -side, 1), (-1 - side, diagonal, -side, -1))
        # effort from every cell to the home point, and the next cell on the way
        start = self.number(self.home)
        self.effort, self.after = {start: 0.}, {start: start}
        heap, effort, after = [(0., start)], self.effort, self.after
        while heap:
            done, n = heappop(heap)
            if done > effort[n]:
                continue
            for step, length, one, other in self.around:
                m = n + step
                if hard[m] and (not one or hard[n + one] and hard[n + other]):
                    total = done + length * (hard[n] + hard[m])
                    if total < effort.get(m, math.inf):
                        effort[m], after[m] = total, n
                        heappush(heap, (total, m))

    def number(self, point):
        i, j = self.terrain.cell(*point)
        return (j + 1) * self.side + i + 1

    def far(self, point):
        """Effort from a point to the home point, infinite without a way."""
        return self.effort.get(self.number(point), math.inf)

    def homewards(self, n):
        cells = [n]
        while self.after[n] != n:
            n = self.after[n]
            cells.append(n)
        return cells

    def search(self, start, goal):
        """Shortest way between two close cells, or None when it takes too long to find."""
        side, hard = self.side, self.hard
        gx, gz = goal % side, goal // side

        def left(n):
            x, z = abs(n % side - gx), abs(n // side - gz)
            return 2 * (max(x, z) + .414 * min(x, z))

        best, before, done = {start: 0.}, {}, set()
        heap = [(left(start), start)]
        while heap and len(done) < SEARCH:
            _, n = heappop(heap)
            if n == goal:
                cells = [n]
                while n != start:
                    n = before[n]
                    cells.append(n)
                return cells[::-1]
            if n in done:
                continue
            done.add(n)
            for step, length, one, other in self.around:
                m = n + step
                if hard[m] and (not one or hard[n + one] and hard[n + other]):
                    total = best[n] + length * (hard[n] + hard[m])
                    if total < best.get(m, math.inf):
                        best[m], before[m] = total, n
                        heappush(heap, (total + left(m), m))
        return None

    def clear(self, a, b):
        """Whether a straight line between two points stays on cells open to walkers."""
        steps = int(2 * math.dist(a, b) / self.terrain.cell_m) + 1
        return all(self.hard[self.number((a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps))]
                   for k in range(steps + 1))

    def route(self, a, b):
        """Way from a point to another in metres, or None."""
        start, goal, home = self.number(a), self.number(b), self.number(self.home)
        if goal == home:
            cells = self.homewards(start) if start in self.after else None
        elif start == home:
            cells = self.homewards(goal)[::-1] if goal in self.after else None
        else:
            cells = self.search(start, goal)
            if cells is None and start in self.after and goal in self.after:
                cells = self.homewards(start) + self.homewards(goal)[-2::-1]
        if cells is None:
            return None
        size = self.terrain.cell_m
        points = [((n % self.side - .5) * size, (n // self.side - .5) * size) for n in cells]
        points[0] = a
        points = points + [b] if len(points) == 1 else points[:-1] + [b]
        # straight lines wherever the ground allows them
        kept, k = [points[0]], 0
        while k < len(points) - 1:
            reach = min(len(points) - 1, k + AHEAD)
            while reach > k + 1 and not self.clear(points[k], points[reach]):
                reach -= 1
            kept.append(points[reach])
            k = reach
        return Route(kept)
