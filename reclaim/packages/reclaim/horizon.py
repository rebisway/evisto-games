"""What the relief hides from the eye: the highest slope met along rays all around it."""
import math
import time

RAYS = 360
STEP = 6.           # metres between two looks along a ray
MOVED = 2.          # metres the eye may move before what was found is wrong
MARGIN = .012       # slope: a thing which only just goes past the crest is kept
WORK = .001         # seconds given to a frame


class Horizon:
    def __init__(self):
        self.eye = None         # where the rays were cast from
        self.version = None     # and the state of the relief
        self.rays = []          # for each angle: distance of the first look, then the highest slope up to each look
        self.making = None

    def update(self, terrain, eye):
        """Cast some of the rays, once the eye is somewhere else."""
        state = terrain.version, eye
        if self.making is None:
            if self.eye and self.version == terrain.version and math.dist(self.eye, eye) < .05:
                return
            self.making = state, self.cast(terrain, eye), []
        (version, start), rays, found = self.making
        if version != terrain.version or math.dist(start, eye) > MOVED:
            self.making = None
            return
        end = time.perf_counter() + WORK
        for ray in rays:
            found.append(ray)
            if time.perf_counter() > end:
                return
        self.version, self.eye, self.rays, self.making = version, start, found, None

    @staticmethod
    def cast(terrain, eye):
        ex, ey, ez = eye
        heights, side, cell, size = terrain.heights, terrain.side, terrain.cell_m, terrain.size_m
        for n in range(RAYS):
            a = math.tau * n / RAYS
            dx, dz = math.sin(a), math.cos(a)
            first, last = STEP, math.inf
            for start, way in ((ex, dx), (ez, dz)):
                if abs(way) < 1e-9:
                    if not 0 <= start <= size:
                        last = 0.
                    continue
                enter, leave = sorted(((0 - start) / way, (size - start) / way))
                first, last = max(first, enter), min(last, leave)
            slopes, highest = [], -math.inf
            away = first
            while away < last:
                corner = int((ez + dz * away) / cell + .5) * side + int((ex + dx * away) / cell + .5)
                slope = (heights[corner] - ey) / away
                if slope > highest:
                    highest = slope
                slopes.append(highest)
                away += STEP
            yield first, slopes

    def hides(self, terrain, eye, x, y, z, radius):
        """Whether a ball is behind the relief for sure, `y` being the height of its top."""
        if self.eye is None or self.version != terrain.version or math.dist(self.eye, eye) > MOVED:
            return False
        dx, dz = x - self.eye[0], z - self.eye[2]
        away = math.hypot(dx, dz)
        near = away - radius - STEP
        if near < 4 * STEP:
            return False
        rise = y - self.eye[1]
        slope = rise / (near if rise > 0 else away + radius) + MARGIN
        middle, half = math.atan2(dx, dz) * RAYS / math.tau, math.asin(min(1., radius / away)) * RAYS / math.tau
        for n in range(math.floor(middle - half), math.ceil(middle + half) + 1):
            first, slopes = self.rays[n % RAYS]
            look = int((near - first) / STEP)
            if look < 0 or not slopes or slopes[min(look, len(slopes) - 1)] < slope:
                return False
        return True
