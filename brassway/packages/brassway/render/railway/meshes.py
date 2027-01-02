"""Small tools shared by the views of the railway."""
import math
from array import array

from ...sim.level import COLORS
from ..geometry import Builder

GAUGE = 0.8                 # between the two rails
RAIL, SLEEPER = 0.5, 0.65   # spacing of rail pieces and of sleepers, in metres
LIT = "#FFF0B8"             # tint of the aimed thing
GLOW = 0.45                 # share of the tint, low enough to keep the relief of the part
STEEL, TIMBER = "#2B3034", "#5E4A36"


def lit(color):
    """`color` tinted to show that it is aimed at."""
    mixed = (round(int(color[i:i + 2], 16) * (1 - GLOW) + int(LIT[i:i + 2], 16) * GLOW) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(mixed)


def pieces(edge, step, start=0., end=None):
    """(position, heading, length) of the pieces covering an edge from `start` to `end`."""
    end = edge.length if end is None else end
    count = max(1, round((end - start) / step))
    length = (end - start) / count
    for i in range(count):
        yield *edge.pose(start + length * (i + 0.5)), length


def copies(ui, places):
    """Kept copies from (x, y, z, heading)."""
    data = array("f")
    for x, y, z, yaw in places:
        data.extend((x, y, z, 1, 0, math.sin(yaw / 2), 0, math.cos(yaw / 2)))
    return ui.copies_upload(data)


def shifted(position, yaw, side, up, ahead=0.):
    """A point in the frame of something at `position` heading `yaw`."""
    x, y, z = position
    sin, cos = math.sin(yaw), math.cos(yaw)
    return x + side * cos + ahead * sin, y + up, z - side * sin + ahead * cos


def box(ui, *size):
    """A box mesh around its centre, with the metric texture coordinates the materials need."""
    builder = Builder()
    builder.box(tuple(-s / 2 for s in size), tuple(s / 2 for s in size), 0, "")
    return ui.mesh_upload(builder.batches[0, "", ""])
