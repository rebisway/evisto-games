"""One span of wall between two piers."""
from ...render.geometry import ASHLAR, BRICK, IRON
from ..fine import fine
from ..palette import DARK, PALE_STONE

STONES = ("#8E8270", "#9C8E78", "#7E7364")


@fine
def plinth(b, facing, u, wide):
    """Two courses of rough stones, each of its own length and depth."""
    for course, low in enumerate((0., 0.3)):
        x, i = u + 0.25 * course, 0
        while x < u + wide - 0.05:
            size = 0.5 + 0.17 * ((i * 7 + course * 3) % 4)
            end = min(u + wide, x + size)
            facing.block(b, x + 0.012, end - 0.012, low + 0.012, low + 0.29, 0., 0.13 + 0.025 * ((i + course) % 3),
                         ASHLAR, STONES[(i + course) % 3], 0.05)
            x, i = end, i + 1


def arch(b, facing, u, wide, height):
    """A blind arch: darker bricks set back inside a brick hood with a stone key."""
    radius = min(wide / 2 - 0.55, height * 0.3)
    middle, spring = u + wide / 2, height - 0.75 - radius - 0.24
    if spring < 0.9:
        return
    facing.panel(b, ((middle - radius, 0.75), (middle + radius, 0.75), (middle + radius, spring),
                     (middle - radius, spring)), BRICK, "#5E342A")
    for i in range(10):
        a, c = -radius + radius * i / 5, -radius + radius * (i + 1) / 5
        facing.panel(b, ((middle + a, spring), (middle + c, spring),
                         (middle + c, spring + max(0., radius * radius - c * c) ** 0.5),
                         (middle + a, spring + max(0., radius * radius - a * a) ** 0.5)), BRICK, "#5E342A")
    facing.arch(b, middle, spring, radius, 0.24, BRICK, "#A85C42", stones=17)
    facing.block(b, middle - 0.1, middle + 0.1, spring + radius - 0.04, spring + radius + 0.3, 0., 0.12,
                 ASHLAR, PALE_STONE)
    for side in (-1, 1):                            # stone springers and jambs
        x = middle + side * (radius + 0.12)
        facing.block(b, x - 0.15, x + 0.15, spring - 0.14, spring, 0., 0.1, ASHLAR, PALE_STONE)
        facing.block(b, x - 0.09, x + 0.09, 0.62, spring - 0.14, 0., 0.06, BRICK, "#A85C42", 0.015)
    facing.block(b, middle - radius - 0.3, middle + radius + 0.3, 0.6, 0.75, 0., 0.13, ASHLAR, PALE_STONE)
    # Iron tie anchor in the middle of the panel
    centre = 0.75 + (spring - 0.75) * 0.6
    for du, dv in ((0.16, 0.22), (-0.16, 0.22)):
        b.rod(facing.at(middle - du, centre - dv, 0.05), facing.at(middle + du, centre + dv, 0.05), 0.018, IRON, DARK, 6)
    b.ball(facing.at(middle, centre, 0.06), 0.05, IRON, DARK, 8)


def bay(b, facing, u, wide, height):
    plinth(b, facing, u, wide)
    arch(b, facing, u, wide, height)
