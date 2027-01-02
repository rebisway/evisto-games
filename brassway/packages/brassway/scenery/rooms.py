"""The offices where papers are left: desks, shelves and their lamps."""
from ..render.geometry import BRASS, CANVAS, IRON, PLANKS
from ..sim.level import BOXES
from .lanterns import lantern
from .palette import DARK, GOLD, WOOD

SHEET, INK, BOARD = "#EAD9AE", "#3A2A18", "#4E3521"
# Ceiling lamps of the rooms, also known to the lighting shader
LIGHTS = ((-9.9, 2.65, 15.0), (-9.6, 6.9, 38.0))
# Shelves: x0, x1, z0, z1, floor
SHELVES = ((-11.8, -11.4, 16.3, 17.8, 0.25),)


def desk(b, box):
    """A top on four legs, with a drawer and a brass knob."""
    (x0, y0, z0), (x1, y1, z1) = box.low, box.high
    b.chamfered((x0, y1 - 0.08, z0), (x1, y1, z1), PLANKS, WOOD, 0.02)
    for x in (x0 + 0.08, x1 - 0.08):
        for z in (z0 + 0.08, z1 - 0.08):
            b.rod((x, y0, z), (x, y1 - 0.08, z), 0.04, PLANKS, BOARD, 8)
    b.box((x0 + 0.1, y1 - 0.24, z0 + 0.1), (x1 - 0.1, y1 - 0.08, z1 - 0.1), PLANKS, BOARD)
    b.ball((x1 - 0.08, y1 - 0.16, (z0 + z1) / 2), 0.03, BRASS, GOLD, 8)


def shelves(b, x0, x1, z0, z1, floor):
    for level in range(4):
        y = floor + 0.35 + 0.5 * level
        b.box((x0, y, z0), (x1, y + 0.04, z1), PLANKS, BOARD)
        z, i = z0 + 0.06, level
        while z < z1 - 0.14:                    # a row of registers of uneven heights
            tall = 0.24 + 0.05 * (i % 3)
            b.box((x0 + 0.05, y + 0.04, z), (x1 - 0.08, y + 0.04 + tall, z + 0.09), CANVAS,
                  ("#6E2F28", "#2F5560", "#6B5A2E")[i % 3])
            z, i = z + 0.11, i + 1
    for z in (z0, z1 - 0.04):
        b.box((x0, floor, z), (x1, floor + 2.0, z + 0.04), PLANKS, BOARD)


def rooms(b):
    for box in BOXES:
        if box.id.startswith("desk"):
            desk(b, box)
    for shelf in SHELVES:
        shelves(b, *shelf)
    for x, y, z in LIGHTS:
        b.rod((x, y + 0.55, z), (x, y + 0.15, z), 0.012, IRON, DARK, 6)
        lantern(b, x, y, z)
