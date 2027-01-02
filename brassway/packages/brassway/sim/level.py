"""Blockout of the Canal station district, as data: boxes, spawn point and named zones.

Units are metres, Y is up, +Z goes from the start of the street towards the high landing, +X is to the
right of somebody looking that way. Box identifiers are stable: saves and later steps may refer to them.
"""
from dataclasses import dataclass

# Character capsule; its position is its centre
RADIUS, HEIGHT, STEP_UP = 0.3, 1.8, 0.4
EYE = 0.75                          # eye above the centre of the capsule
SPAWN = (0.0, HEIGHT / 2, 0.0)

LANDING = 4.5                       # floor of the high landing
STAIRS_X = (3.5, 5.5)
STEPS, RISE, TREAD = 25, LANDING / 25, 0.3
STAIRS_END = 32.0                   # south edge of the landing
STAIRS_START = STAIRS_END - STEPS * TREAD
LIFT_BAY = (-2.0, 2.0, 28.0, 32.0)  # x0, x1, z0, z1 kept clear for the goods lift

COLORS = {
    "cobbles": "#77706A", "stone": "#9A9284", "brick": "#A0533A", "iron": "#3A4147", "brass": "#C29A4B",
    "teal": "#2F7370", "roof": "#4A4240", "wood": "#7E5C3B", "lamp": "#FFD98A",
}


@dataclass(frozen=True)
class Box:
    id: str
    kind: str           # key of COLORS
    low: tuple          # corner of least x, y, z
    high: tuple
    solid: bool = True

    @property
    def size(self):
        return tuple(round(b - a, 4) for a, b in zip(self.low, self.high))

    @property
    def centre(self):
        return tuple(round((a + b) / 2, 4) for a, b in zip(self.low, self.high))


def box(id, kind, x, y, z, solid=True):
    """A box from its (from, to) extents on each axis."""
    return Box(id, kind, (x[0], y[0], z[0]), (x[1], y[1], z[1]), solid)


def _ground():
    yield box("ground", "cobbles", (-12, 12), (-0.5, 0), (-5, 45))
    yield box("bound_west", "stone", (-12.4, -12), (0, 6), (-5, 40))
    yield box("bound_east", "stone", (12, 12.4), (0, 6), (-5, 40))
    yield box("bound_south", "stone", (-12.4, 12.4), (0, 3), (-5.4, -5))
    yield box("bound_north", "brick", (-12.4, 12.4), (0, 7), (40, 40.4))
    # Joints of the paving, flush with the ground: they give the walker a sense of motion
    for i in range(20):
        yield box(f"joint_{i}", "stone", (-12, 12), (0, 0.004), (-4 + 2 * i, -3.94 + 2 * i), False)


def _office(name, x, floor, ceiling, top, z, door):
    """The walls of a room open on its east side: back, front on both sides of the door, lintel and what is above."""
    west, east = x
    yield box(f"{name}_back", "brick", (west, west + 0.2), (floor, ceiling), z)
    yield box(f"{name}_front_a", "brick", (east - 0.2, east), (floor, ceiling), (z[0], door[0]))
    yield box(f"{name}_front_b", "brick", (east - 0.2, east), (floor, ceiling), (door[1], z[1]))
    yield box(f"{name}_lintel", "brick", (east - 0.2, east), (floor + 2.5, ceiling), door)
    if top > ceiling:
        yield box(f"{name}_upper", "brick", x, (ceiling, top), z)


def _station():
    yield box("platform", "stone", (-8, -5), (0, 0.25), (4, 26))
    yield box("station_south", "brick", (-12, -8), (0, 5.5), (6, 12))
    yield box("station_north", "brick", (-12, -8), (0, 5.5), (18, 24))
    yield from _office("station", (-12, -8), 0, 3.2, 5.5, (12, 18), (14.2, 15.8))
    yield box("station_roof", "roof", (-12, -7.8), (5.5, 5.9), (5.8, 24.2))
    yield box("canopy", "iron", (-8, -5), (3.4, 3.55), (6, 24))
    for i, z in enumerate((6.2, 10.6, 15, 19.4, 23.6)):
        yield box(f"canopy_post_{i}", "iron", (-5.3, -5.14), (0.25, 3.4), (z, z + 0.16))
    yield box("station_floor", "wood", (-11.8, -8), (0, 0.25), (12, 18))
    yield box("desk_station", "wood", (-11.3, -10.3), (0.25, 1.15), (12.9, 14.1))
    for i, z in enumerate((7.5, 10.5, 18.5, 21.5)):
        yield box(f"station_window_{i}", "teal", (-8, -7.96), (1.3, 2.8), (z, z + 1.4), False)
    yield box("station_sign", "brass", (-8, -7.94), (3.8, 4.5), (13, 17), False)


def _factory():
    yield box("factory_front_near", "brick", (6, 6.4), (0, 6), (8, 14))
    yield box("factory_front_far", "brick", (6, 6.4), (0, 6), (20, 30))
    yield box("factory_lintel", "iron", (6, 6.4), (3.8, 6), (14, 20))
    yield box("factory_side_near", "brick", (6, 12), (0, 6), (7.6, 8))
    yield box("factory_side_far", "brick", (6, 12), (0, 6), (30, 30.4))
    yield box("factory_roof", "roof", (6, 12), (6, 6.3), (7.6, 30.4))
    yield box("factory_door_near", "teal", (5.85, 6), (0, 3.8), (11, 14))
    yield box("factory_door_far", "teal", (5.85, 6), (0, 3.8), (20, 23))
    yield box("boiler", "brass", (9.5, 11.5), (0, 2.2), (22, 26))
    yield box("workbench", "wood", (10.6, 11.8), (0, 0.9), (11, 15))
    yield box("crate_a", "wood", (8, 9), (0, 1), (27, 28))
    yield box("crate_b", "wood", (9.1, 9.9), (0, 0.8), (27.2, 28))
    yield box("chimney", "brick", (10, 11.2), (6.3, 11), (24, 25.2))


def _stairs():
    x0, x1 = STAIRS_X
    for i in range(STEPS):
        top = round(RISE * (i + 1), 4)
        z = (round(STAIRS_START + TREAD * i, 4), round(STAIRS_START + TREAD * (i + 1), 4))
        yield box(f"stair_{i}", "stone", STAIRS_X, (0, top), z)
        # Parapets on both sides, following the steps
        yield box(f"stair_left_{i}", "iron", (x0 - 0.1, x0), (0, top + 0.9), z)
        yield box(f"stair_right_{i}", "iron", (x1, x1 + 0.1), (0, top + 0.9), z)


def _landing():
    y, edge = (LANDING, LANDING + 1.1), (STAIRS_END, STAIRS_END + 0.15)
    yield box("landing", "stone", (-12, 12), (LANDING - 0.3, LANDING), (STAIRS_END, 40))
    for i, x in enumerate((-8, -2.8, 2.4, 8)):
        yield box(f"pillar_{i}", "iron", (x, x + 0.4), (0, LANDING - 0.3), (32.2, 32.6))
    yield box("rail_west", "iron", (-12, LIFT_BAY[0]), y, edge)
    yield box("rail_middle", "iron", (LIFT_BAY[1], STAIRS_X[0] - 0.1), y, edge)
    yield box("rail_east", "iron", (STAIRS_X[1] + 0.1, 12), y, edge)
    yield box("high_shed_south", "brick", (-12, -7), (LANDING, 7.5), (36, 36.2))
    yield box("high_shed_north", "brick", (-12, -7), (LANDING, 7.5), (39.8, 40))
    yield from _office("high_shed", (-12, -7), LANDING, 7.5, 7.5, (36.2, 39.8), (37.2, 38.8))
    yield box("desk_shed", "wood", (-11.3, -10.3), (LANDING, LANDING + 0.9), (37.2, 38.4))
    yield box("high_shed_roof", "roof", (-12, -6.8), (7.5, 7.8), (35.8, 40))
    yield box("lantern_post", "iron", (7.9, 8.05), (LANDING, 7), (38, 38.15))
    yield box("lantern", "lamp", (7.7, 8.25), (7, 7.5), (37.8, 38.35), False)


def _lift_bay():
    x0, x1, z0, z1 = LIFT_BAY
    # Fences of the pit: the platform is only reached through its gates
    yield box("pit_left", "iron", (x0 - 0.1, x0), (0, 1.1), (z0, z1))
    yield box("pit_right", "iron", (x1, x1 + 0.1), (0, 1.1), (z0, z1))
    # Set back: a wagon at the end of the deck overhangs it
    yield box("pit_back", "iron", (x0, x1), (0, 1.1), (z1 + 0.35, z1 + 0.45))
    # Call posts, south of the shaft below and beside the upper gate
    yield box("call_post_low", "iron", (-2.5, -2.4), (0, 1.1), (27.6, 27.7))
    yield box("call_post_high", "iron", (-2.5, -2.4), (LANDING, LANDING + 1.1), (32.5, 32.6))
    yield box("lift_guide_left", "iron", (x0 - 0.25, x0), (0, 6.5), (31.7, 31.95))
    yield box("lift_guide_right", "iron", (x1, x1 + 0.25), (0, 6.5), (31.7, 31.95))
    yield box("lift_beam", "iron", (x0 - 0.25, x1 + 0.25), (6.5, 6.8), (31.6, 32.05))


def _lock_posts():
    # Under the drums of the two locks
    for name, x, z in (("lever", -2.45, 7.7), ("stop", -1.55, 25.6), ("joint", 1.5, 26.8),
                       ("winch", -3.1, 26.4)):
        yield box(f"lock_post_{name}", "iron", (x - 0.05, x + 0.05), (0, 0.98), (z - 0.05, z + 0.05))


def _train():
    yield box("locomotive", "iron", (-4.45, -3.25), (0, 2.3), (15.6, 19.7))
    yield box("locomotive_wagons", "wood", (-4.45, -3.25), (0, 1.55), (20.1, 25.3))


BOXES = tuple(b for part in (_ground, _station, _factory, _stairs, _landing, _lift_bay, _lock_posts, _train) for b in part())


LEVELS_HIGH = LANDING       # floor of the upper level


def zone(position):
    """Name of the place where a character centred at `position` stands."""
    x, y, z = position
    feet = y - HEIGHT / 2
    if feet > LANDING - 0.3 and z >= STAIRS_END - RADIUS:
        return "landing"
    if STAIRS_X[0] <= x <= STAIRS_X[1] and STAIRS_START <= z <= STAIRS_END and feet > 0.1:
        return "stairs"
    if x < -5:
        return "station"
    if x > 6.4 and 8 < z < 30:
        return "factory"
    return "street"
