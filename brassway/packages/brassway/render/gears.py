"""Involute spur gears of the reducer: two stages whose input and output share one line of shafts."""
import math

from .geometry import Builder

PRESSURE = math.radians(20)
CENTRES = 0.34              # metres between the shaft line and the layshaft
WIDTH = 0.06
FLANK = 5                   # samples of an involute flank
# Reducer ratio -> teeth (pinion, wheel) of the two stages
TRAINS = {8: ((10, 40), (16, 32)), 16: ((10, 40), (10, 40)), 24: ((8, 48), (10, 40)),
          32: ((8, 64), (10, 40)), 48: ((8, 64), (8, 48))}


def module(stage):
    """Size of the teeth which sets the pitch circles of `stage` in contact, metres."""
    return 2 * CENTRES / sum(stage)


def _involute(alpha):
    return math.tan(alpha) - alpha


def outline(teeth, size, phase):
    """Points (y, z) round a gear of module `size`, one of its teeth centred on the angle `phase`."""
    pitch = size * teeth / 2
    base, tip, root = pitch * math.cos(PRESSURE), pitch + size, pitch - 1.25 * size
    low = max(base, root)
    # Half angle of a tooth at each radius of its flank, thinned a little for the backlash
    half = math.pi / (2 * teeth) * 0.94 + _involute(PRESSURE)
    flank = []
    for i in range(FLANK):
        radius = low + (tip - low) * i / (FLANK - 1)
        flank.append((radius, max(0.002, half - _involute(math.acos(min(1., base / radius))))))
    if root < base:
        flank.insert(0, (root, flank[0][1]))        # straight below the base circle
    points = []
    for i in range(teeth):
        middle = phase + math.tau * i / teeth
        polar = [(r, middle - a) for r, a in flank] + [(r, middle + a) for r, a in reversed(flank)]
        polar.append((root, middle + math.pi / teeth))
        points += [(r * math.cos(a), r * math.sin(a)) for r, a in polar]
    return points


def phases(stage, toward):
    """Angles of the pinion and of the wheel of `stage` which interlock, the wheel standing `toward` the pinion."""
    return toward, toward + math.pi - math.pi / stage[1]


def mesh(ui, teeth, size, phase):
    """A gear about the x axis, centred on the origin."""
    b = Builder()
    points = outline(teeth, size, phase)
    near, far = -WIDTH / 2, WIDTH / 2
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        for x, way in ((near, -1), (far, 1)):
            b.face(((x, 0., 0.), (x, y0, z0), (x, y1, z1), (x, y1, z1)), (way, 0, 0), 0, "")
        b.face(((near, y0, z0), (near, y1, z1), (far, y1, z1), (far, y0, z0)), (0, y0 + y1, z0 + z1), 0, "")
    b.disc((0, 0, 0), (1, 0, 0), min(0.06, size * teeth * 0.2), WIDTH + 0.03, 0, "", 14)
    return ui.mesh_upload(b.batches[0, "", ""])
