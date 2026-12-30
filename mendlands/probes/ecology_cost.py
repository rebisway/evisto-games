"""Probe: cost of an hourly water and pollution pass in pure Python, by grid size."""
import statistics
import sys
import time

SIZES = (64, 128, 256)
PASSES = 5
SLICED_SIZE = 64
FRAMES_PER_HOUR = 37    # one simulated hour at x8 and 60 fps
SLICED_HOURS = 6


class Field:
    """Water flows between neighbours and carries a pollutant; totals must be conserved."""

    def __init__(self, side):
        self.side = side
        cells = side * side
        self.height = [((i % side) * 7 + (i // side) * 13) % 29 * .1 for i in range(cells)]
        self.water = [.2 + (i % 5) * .05 for i in range(cells)]
        self.soil = [.3] * cells
        self.pollutant = [1. if i % 17 == 0 else 0. for i in range(cells)]
        self.water_change = [0.] * cells
        self.pollutant_change = [0.] * cells

    def flow(self, first, last):
        side, height, water, pollutant = self.side, self.height, self.water, self.pollutant
        water_change, pollutant_change = self.water_change, self.pollutant_change
        for row in range(first, last):
            start = row * side
            for i in range(start, start + side):
                level = height[i] + water[i]
                for j, inside in ((i + 1, i + 1 < start + side), (i + side, row + 1 < side)):
                    if not inside:
                        continue
                    slope = (level - height[j] - water[j]) * .2
                    source, target = (i, j) if slope > 0 else (j, i)
                    amount = min(abs(slope), water[source] * .25)
                    if amount > 0:
                        carried = pollutant[source] * amount / water[source]
                        water_change[source] -= amount
                        water_change[target] += amount
                        pollutant_change[source] -= carried
                        pollutant_change[target] += carried

    def settle(self, first, last):
        side, water, soil, pollutant = self.side, self.water, self.soil, self.pollutant
        water_change, pollutant_change = self.water_change, self.pollutant_change
        for i in range(first * side, last * side):
            surface = max(0., water[i] + water_change[i])
            soaked = min(surface, .02 * (1 - soil[i]))
            water[i] = surface - soaked
            soil[i] += soaked
            pollutant[i] += pollutant_change[i]
            water_change[i] = pollutant_change[i] = 0.

    def totals(self):
        return sum(self.water) + sum(self.soil), sum(self.pollutant)


NAMES = ["eco_done", "eco_python", "eco_water_drift", "eco_pollutant_drift", "eco_slice_ms", "eco_slice_max_ms",
         "eco_frame_ms", "eco_hours"] + [f"eco_ms_{side}" for side in SIZES]
for name in NAMES:
    ui.register(name, "out", kind="number")

results = {"eco_done": 0, "eco_python": sys.version_info[0] * 100 + sys.version_info[1]}
queue = [(side, n) for side in SIZES for n in range(PASSES)]
times = {side: [] for side in SIZES}
field = None
before = None
slices, frames = [], []


def draw(ui):
    global field, before
    if queue:
        side, n = queue.pop(0)
        if n == 0:
            field = Field(side)
            before = field.totals()
        start = time.perf_counter()
        field.flow(0, side)
        field.settle(0, side)
        times[side].append((time.perf_counter() - start) * 1000)
        if n == PASSES - 1:
            results[f"eco_ms_{side}"] = statistics.median(times[side])
            after = field.totals()
            for name, old, new in zip(("eco_water_drift", "eco_pollutant_drift"), before, after):
                results[name] = max(results.get(name, 0), abs(new - old) / old)
        if not queue:
            field = Field(SLICED_SIZE)
    elif len(slices) < FRAMES_PER_HOUR * SLICED_HOURS:
        # Both phases share the frames of the hour: flow reads the old state only.
        k, half = len(slices) % FRAMES_PER_HOUR, FRAMES_PER_HOUR // 2
        phase, step, steps = (field.flow, k, half) if k < half else (field.settle, k - half, FRAMES_PER_HOUR - half)
        start = time.perf_counter()
        phase(SLICED_SIZE * step // steps, SLICED_SIZE * (step + 1) // steps)
        slices.append((time.perf_counter() - start) * 1000)
        frames.append(ui.dt() * 1000)
    elif not results["eco_done"]:
        ordered = sorted(slices)
        results.update(eco_done=1, eco_hours=SLICED_HOURS, eco_slice_ms=ordered[int(len(ordered) * .95)],
                       eco_slice_max_ms=ordered[-1], eco_frame_ms=statistics.median(frames[1:]))
    for name, value in results.items():
        ui.shared[name] = value
        ui.text(f"{name}: {value:.4g}")
