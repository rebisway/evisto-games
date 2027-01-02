"""The drawing of each paper, as strokes in a frame 34 wide and 24 high about its middle.
Used on the walls of the station and on the sheet held up: what is seen from afar is what is read.
A stroke is (points, weight): 1 for the outlines, less for details and dimensions, more for what is stressed."""
import math

OUTLINE, DETAIL, FINE, STRESS = 1., 0.65, 0.4, 1.7


def line(*points, w=OUTLINE):
    return [(points, w)]


def arc(x, y, radius, start=0., end=math.tau, w=OUTLINE, sides=28, flat=1.):
    """Part of a circle, or of an ellipse `flat` times as high as wide."""
    steps = max(3, int(sides * abs(end - start) / math.tau))
    angles = [start + (end - start) * i / steps for i in range(steps + 1)]
    return [(tuple((x + radius * math.cos(a), y + flat * radius * math.sin(a)) for a in angles), w)]


def box(x0, y0, x1, y1, w=OUTLINE):
    return line((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), w=w)


def hatch(x0, y0, x1, y1, step=0.8, w=FINE):
    """Slanting lines which fill a rectangle: a section through solid matter."""
    strokes, c = [], y0 - x1 + step
    while c < y1 - x0:
        a, b = max(x0, y0 - c), min(x1, y1 - c)         # of y = x + c
        if b > a:
            strokes += line((a, a + c), (b, b + c), w=w)
        c += step
    return strokes


def head(x, y, angle, size=0.9, w=DETAIL):
    return line(*((x - size * math.cos(angle + s), y - size * math.sin(angle + s)) for s in (0.4,)), (x, y),
                (x - size * math.cos(angle - 0.4), y - size * math.sin(angle - 0.4)), w=w)


def arrow(start, end, w=DETAIL):
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    return line(start, end, w=w) + head(*end, angle, w=w)


def dimension(start, end, tick=0.9):
    """A measure to be taken: an arrow head and a witness line at each end."""
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    across = -math.sin(angle) * tick, math.cos(angle) * tick
    strokes = line(start, end, w=FINE) + head(*end, angle, w=FINE) + head(*start, angle + math.pi, w=FINE)
    for x, y in (start, end):
        strokes += line((x - across[0], y - across[1]), (x + across[0], y + across[1]), w=DETAIL)
    return strokes


def gear(x, y, radius, teeth, turn=0.):
    """A toothed wheel with its hub, key and spokes."""
    points = []
    for i in range(teeth):
        for share, out in ((0., 0.88), (0.18, 1.08), (0.42, 1.08), (0.6, 0.88)):
            a = turn + math.tau * (i + share) / teeth
            points.append((x + radius * out * math.cos(a), y + radius * out * math.sin(a)))
    strokes = line(*points, points[0]) + arc(x, y, radius * 0.66, w=DETAIL) + arc(x, y, radius * 0.22)
    strokes += box(x - radius * 0.06, y + radius * 0.16, x + radius * 0.06, y + radius * 0.3, FINE)
    for i in range(5):
        a = turn + math.tau * i / 5
        strokes += line((x + radius * 0.22 * math.cos(a), y + radius * 0.22 * math.sin(a)),
                        (x + radius * 0.66 * math.cos(a), y + radius * 0.66 * math.sin(a)), w=DETAIL)
    return strokes


def wheel(x, y, radius, spokes=8):
    """A flanged rail wheel."""
    strokes = arc(x, y, radius) + arc(x, y, radius * 0.8, w=DETAIL) + arc(x, y, radius * 0.18)
    for i in range(spokes):
        a = math.tau * i / spokes
        strokes += line((x + radius * 0.18 * math.cos(a), y + radius * 0.18 * math.sin(a)),
                        (x + radius * 0.8 * math.cos(a), y + radius * 0.8 * math.sin(a)), w=DETAIL)
    return strokes


def airship(x, y, wide):
    """A gondola balloon: ribbed envelope, fins, suspension lines and the basket with its screw."""
    high = wide * 0.4
    strokes = arc(x, y, wide, flat=high / wide)
    for share in (0.35, 0.7):
        strokes += arc(x, y, wide * share, flat=high / (wide * share), w=FINE)
    strokes += line((x - wide, y), (x + wide, y), w=FINE)
    tail = x - wide * 0.86
    strokes += line((tail, y + high * 0.5), (x - wide * 1.2, y + high * 1.05), (x - wide * 1.08, y + high * 0.1),
                    (x - wide * 1.2, y - high * 1.05), (tail, y - high * 0.5), w=DETAIL)
    low, deck = y - high, y - high - wide * 0.24
    for a, b in ((-0.6, -0.3), (-0.2, -0.12), (0.2, 0.12), (0.6, 0.3)):
        strokes += line((x + wide * a, low + high * 0.18), (x + wide * b, deck), w=FINE)
    floor = deck - wide * 0.2
    strokes += line((x - wide * 0.34, deck), (x + wide * 0.34, deck), (x + wide * 0.26, floor),
                    (x - wide * 0.26, floor), (x - wide * 0.34, deck), w=STRESS)
    for i in (-0.14, 0., 0.14):
        strokes += box(x + wide * (i - 0.04), floor + wide * 0.06, x + wide * (i + 0.04), deck - wide * 0.05, FINE)
    strokes += line((x - wide * 0.34, floor + wide * 0.1), (x - wide * 0.44, floor + wide * 0.1), w=DETAIL)
    strokes += line((x - wide * 0.44, floor), (x - wide * 0.44, floor + wide * 0.2))
    return strokes


def wagon(x, y, half=10.):
    """A flat wagon seen from the side, its wheels on the rail at height `y`."""
    radius = half * 0.22
    deck = y + radius * 2.1
    strokes = box(x - half, deck, x + half, deck + half * 0.14, STRESS) + box(x - half * 0.9, deck - half * 0.1,
                                                                            x + half * 0.9, deck)
    for i in range(1, 10):
        strokes += line((x - half + 2 * half * i / 10, deck), (x - half + 2 * half * i / 10, deck + half * 0.14), w=FINE)
    for side in (-1, 1):
        strokes += wheel(x + side * half * 0.6, y + radius, radius)
        strokes += box(x + side * half - 0.5 * side, deck + half * 0.02, x + side * (half + 0.14 * half),
                       deck + half * 0.1, DETAIL)
    return strokes


def rail(x0, x1, y):
    """A rail on its sleepers, seen from the side."""
    strokes = line((x0, y), (x1, y)) + line((x0, y - 0.5), (x1, y - 0.5), w=DETAIL)
    x = x0 + 0.6
    while x < x1 - 1.:
        strokes += box(x, y - 1.4, x + 1.1, y - 0.5, DETAIL) + hatch(x, y - 1.4, x + 1.1, y - 0.5, 0.5)
        x += 2.6
    return strokes


def track(points, gauge=0.9):
    """A track seen from above: two rails and the sleepers under them."""
    strokes = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        long = math.hypot(x1 - x0, y1 - y0)
        ax, ay = (x1 - x0) / long, (y1 - y0) / long
        for side in (-gauge / 2, gauge / 2):
            strokes += line((x0 - ay * side, y0 + ax * side), (x1 - ay * side, y1 + ax * side), w=DETAIL)
        for i in range(int(long / 1.3)):
            cx, cy = x0 + ax * (i * 1.3 + 0.6), y0 + ay * (i * 1.3 + 0.6)
            strokes += line((cx + ay * gauge * 0.9, cy - ax * gauge * 0.9), (cx - ay * gauge * 0.9, cy + ax * gauge * 0.9),
                            w=FINE)
    return strokes


def _order():
    """The gondola ordered, its length to be carried, and the road to the high terraces."""
    strokes = airship(0., 3.5, 11.) + dimension((-11, 10.5), (11, 10.5))
    strokes += wagon(-9., -11., 4.5) + arrow((-3, -8.5), (4, -8.5), STRESS)
    for i in range(5):                          # the terraces, one step above the other
        strokes += line((6 + 2 * i, -11 + 1.5 * i), (6 + 2 * i, -9.5 + 1.5 * i), (8 + 2 * i, -9.5 + 1.5 * i))
        strokes += hatch(6 + 2 * i, -11, 8 + 2 * i, -9.5 + 1.5 * i, 1.)
    return strokes


def _sketch():
    """The gauge from the front: axle, wheels, sleeper, two rods, three sizes to take."""
    strokes = rail(-13, -5, -8.5) + rail(5, 13, -8.5)
    for side in (-1, 1):
        x = side * 7
        strokes += box(x - 0.9, -8.5, x + 0.9, -4.6) + hatch(x - 0.9, -8.5, x + 0.9, -4.6, 0.6)
        strokes += box(x + side * 0.9, -8.9, x + side * 1.4, -4.2, DETAIL)
        strokes += box(side * 9 - 0.3, -2.6, side * 9 + 0.3, 7, DETAIL)         # the rod and its marks
        for i in range(9):
            strokes += line((side * 9 - 0.3, -1.8 + i), (side * 9 - (1. if i % 2 == 0 else 0.6), -1.8 + i), w=FINE)
        strokes += arc(side * 9, 7.6, 0.6)
    strokes += line((-6.1, -6.6), (6.1, -6.6), w=STRESS) + box(-12, -4, 12, -2.6, STRESS)
    strokes += hatch(-12, -4, 12, -2.6, 1.1)
    for x in (-10.5, -6, 6, 10.5):
        strokes += arc(x, -3.3, 0.35, w=DETAIL)
    strokes += dimension((-7, -11), (7, -11)) + dimension((-9, 10), (9, 10)) + dimension((15, -8.5), (15, 7))
    return strokes


def _note():
    """The yard from above: the points, their lever, the goods lift and the works."""
    strokes = track(((-16, -4), (-4, -4), (16, -4)), 1.4) + track(((-4, -4), (1, -2.6), (5, 1.6), (9, 3)), 1.4)
    strokes += arc(-6, -8.6, 0.9) + line((-6, -7.7), (-3.6, -5), w=STRESS) + arc(-3.4, -4.8, 0.5)
    strokes += arrow((-10, -8.4), (-7.6, -8.6))
    strokes += box(12.5, -7, 17, -1) + line((12.5, -7), (17, -1), w=FINE) + line((12.5, -1), (17, -7), w=FINE)
    strokes += arrow((14.75, -0.4), (14.75, 3.6), STRESS)
    strokes += line((9, 2), (9, 8), (11.5, 6), (11.5, 8), (14, 6), (14, 8), (16.5, 6), (16.5, 2), (9, 2), w=STRESS)
    strokes += box(10, 2, 11.6, 4.6, DETAIL) + box(13, 4, 14.2, 5.2, FINE) + box(15.2, 8, 16.5, 11, DETAIL)
    for i, x in enumerate((15.8, 14.8, 13.4)):
        strokes += arc(x, 11. + 0.2 * i, 0.4 + 0.2 * i, w=FINE)
    strokes += wagon(-11.5, -2.6, 3.4) + wagon(6.5, -10, 2.6)
    strokes += arc(6.6, 8, 0.45, w=STRESS) + arc(10.4, -2.6, 0.45, w=STRESS) + arc(11.6, -2.6, 0.45, w=STRESS)
    return strokes + line((4, -11), (9, -6), w=STRESS) + line((4, -6), (9, -11), w=STRESS)     # never two


def _photo():
    """The wagon held by its chock, ringed, in a photograph with its corners."""
    strokes = box(-16, -11, 16, 11, DETAIL)
    for x, y in ((-16, -11), (16, -11), (-16, 11), (16, 11)):
        sx, sy = -x / 16, -y / 11
        strokes += line((x + 2.4 * sx, y), (x, y + 2.4 * sy), w=STRESS)
    strokes += wagon(-1., -6., 10.) + rail(-14, 14, -6.)
    strokes += line((6.4, -6), (9.8, -6), (7.4, -3.6), (6.4, -6), w=STRESS) + hatch(6.8, -6, 8.4, -4.4, 0.4)
    strokes += arc(7.8, -4.8, 3.6, 0.3, math.tau + 0.7, w=STRESS) + arrow((13, 2), (10, -2.2), STRESS)
    for x in (-8, -3, 2):                       # its load, roped
        strokes += box(x, -0.5, x + 4.2, 3.4, DETAIL) + line((x, -0.5), (x + 4.2, 3.4), w=FINE)
    return strokes


def _plan():
    """The winch: engine, coupling, the two wheels of the reducer, drum with its rope and the spring brake."""
    strokes = box(-17, -4, -11.5, 2.5, STRESS) + arc(-14.25, -0.75, 2.) + line((-14.25, -0.75), (-13, 0.6))
    strokes += box(-16, 2.5, -15, 5.5, DETAIL) + hatch(-17, -5.4, -11.5, -4, 0.6) + box(-17, -5.4, -11.5, -4)
    strokes += line((-11.5, -0.4), (-9.6, -0.4)) + line((-11.5, -1.1), (-9.6, -1.1))
    strokes += box(-9.6, -2.2, -8.8, 0.7) + box(-8.6, -2.2, -7.8, 0.7) + line((-7.8, -0.75), (-6, -0.75), w=STRESS)
    strokes += gear(-3.6, -0.75, 2.4, 10) + gear(3.1, -0.75, 4.1, 18, 0.1)
    strokes += box(8.4, -3.6, 13.4, 2.1, STRESS) + line((3.1, -0.75), (8.4, -0.75), w=STRESS)
    for i in range(8):                          # turns of the rope on the drum
        strokes += line((8.9 + 0.55 * i, -3.6), (9.5 + 0.55 * i, 2.1), w=DETAIL)
    strokes += line((13.4, -0.75), (14.6, -0.75)) + arrow((11, -3.6), (11, -10.5), STRESS)
    strokes += arc(11, 2.1, 2.9, 0.35, math.pi - 0.35, w=STRESS) + line((13.7, 3.1), (16, 6.5))
    x, points = 16., [(16, 6.5)]
    for i in range(6):                          # the spring of the brake
        points.append((15.2 if i % 2 else 16.8, 7.2 + 0.6 * i))
    strokes += line(*points, (16, 11), w=DETAIL) + hatch(14.6, 11, 17.4, 11.8, 0.4)
    for number, x in enumerate((-14.25, -8.7, -0.4, 10.9), 1):      # pips count the parts
        strokes += line((x, 4.6 if number != 3 else 5.2), (x, 6.4), w=FINE)
        for i in range(number):
            strokes += arc(x - 0.35 * (number - 1) + 0.7 * i, 7, 0.24, w=STRESS)
    return strokes


def _joint():
    """The two rail heads of the low joint, level with each other: the wrong one is struck out."""
    strokes = []
    for x0, x1 in ((-16, -1), (1, 16)):
        strokes += box(x0, 3.5, x1, 5, STRESS) + box(x0, 0.5, x1, 3.5, DETAIL) + box(x0, -0.5, x1, 0.5)
        strokes += hatch(x0, 3.5, x1, 5, 0.6)
    for x in (-13, -7, -3.4, 3.4, 7, 13):
        strokes += arc(x, 2, 0.55)
    strokes += line((-6, 6.4), (6, 6.4), w=STRESS) + dimension((-1, 8), (1, 8), 0.6) + arc(0, 10, 1.4)
    for x0, x1, y in ((-12, -1, -8), (1, 12, -6.4)):
        strokes += box(x0, y, x1, y + 1.2) + hatch(x0, y, x1, y + 1.2, 0.6)
    return strokes + line((-3, -10), (3, -4), w=STRESS) + line((-3, -4), (3, -10), w=STRESS)


def _register():
    """The platform which ran down on its own between two landings."""
    strokes = []
    for x in (-11, 11):
        strokes += box(x - 0.7, -11, x + 0.7, 11, DETAIL)
        for i in range(14):
            strokes += arc(x, -10 + 1.5 * i, 0.2, w=FINE)
    for y in (-9, 8):
        strokes += line((-16, y), (-11.7, y), w=STRESS) + hatch(-16, y - 1, -11.7, y, 0.6)
    strokes += box(-9, -2.6, 9, -1, STRESS) + hatch(-9, -2.6, 9, -1, 0.7)
    for x in (-9, 9):
        strokes += line((x, -1), (x, 3), w=DETAIL)
    strokes += line((-9, -1), (0, 7), (9, -1)) + arc(0, 8.6, 1.6) + line((0, 10.2), (0, 12), w=DETAIL)
    for x in (-5, 0, 5):
        strokes += arrow((x, -3.6), (x, -7.6), STRESS)
    return strokes + line((3, 10.6), (4.4, 8.8), (3.4, 8.4), (5, 6.4), w=STRESS)       # the snapped rope


def _waybill():
    """The gondola roped down on the wagon, and the passenger on the folding seat."""
    strokes = wagon(-3., -10.5, 12.) + airship(-6., 5., 7.)
    for x in (-10, -2):
        strokes += line((x, -4.9), (x + 0.6, -0.6), (x + 3.4, -0.6), (x + 4, -4.9), w=STRESS)
        strokes += box(x + 1.6, -1, x + 2.4, -0.2, DETAIL)
    strokes += line((5, -3.4), (8, -3.4), w=STRESS) + line((8, -3.4), (8.8, 0.6), w=STRESS) + line((5.4, -3.4), (5.4, -4.9))
    strokes += arc(7.1, 2.2, 1.1) + line((7.2, 1.1), (7.4, -2.4), (5.2, -2.6), (5, -4.6)) + line((7.3, 0), (5.4, -1))
    return strokes


def _saddles():
    """The floor under the beam from above: where the two saddles go, and the hoist over them."""
    strokes = []
    for x in (-9, 9):
        strokes += box(x - 3, -6, x + 3, 6, STRESS) + arc(x, 0, 2.6, w=DETAIL, flat=1.8)
        strokes += line((x - 3, -6), (x + 3, 6), w=FINE) + line((x - 3, 6), (x + 3, -6), w=FINE)
    strokes += airship(0., 0.5, 5.) + line((-16, 9.6), (16, 9.6), w=STRESS) + line((-16, 10.6), (16, 10.6))
    strokes += box(-1.2, 8.6, 1.2, 9.6) + arc(0, 7.8, 0.7) + line((0, 7.1), (0, 3), w=DETAIL)
    return strokes + dimension((-9, -9.5), (9, -9.5))


def _label():
    """The crate for the aerodrome: left on the marked area with the brake of the cart set."""
    strokes = airship(-8., 5., 6.5)
    strokes += box(-14, -6, -5, -1.5, STRESS) + line((-14, -6), (-5, -1.5), w=DETAIL) + line((-14, -1.5), (-5, -6), w=DETAIL)
    strokes += wheel(-12.5, -8, 1.6, 6) + wheel(-6.5, -8, 1.6, 6) + line((-14.6, -6.2), (-4.4, -6.2), w=STRESS)
    strokes += line((-4.4, -6.2), (-2, -3), w=DETAIL)
    strokes += arrow((-1, -5), (3, -5), STRESS) + box(5, -10, 16, -1, STRESS)
    for i in range(6):
        strokes += line((5 + 1.8 * i, -10), (6.4 + 1.8 * i, -8.6), w=DETAIL)
    strokes += box(8, -7, 13, -3.6) + arc(10.5, 4.6, 3.4) + arc(10.5, 4.6, 2., w=DETAIL) + line((13.4, 6.8), (15.6, 9), w=STRESS)
    return strokes + box(15, 8.4, 16.4, 9.8)


def _hours():
    """One hour, two roads: the clock, the wagon going up and the cart leaving."""
    strokes = arc(0, 2, 7.5, w=STRESS) + arc(0, 2, 6.6, w=DETAIL)
    for i in range(12):
        a = math.tau * i / 12
        inner = 5.2 if i % 3 == 0 else 5.9
        strokes += line((inner * math.cos(a), 2 + inner * math.sin(a)), (6.6 * math.cos(a), 2 + 6.6 * math.sin(a)),
                        w=STRESS if i % 3 == 0 else DETAIL)
    strokes += arrow((0, 2), (-2.6, 5), STRESS) + arrow((0, 2), (4.8, 2), OUTLINE) + arc(0, 2, 0.5)
    strokes += wagon(-12., -10., 4.4) + arrow((-12, -5), (-12, 2), STRESS) + rail(-17, -7, -10.)
    strokes += box(9, -7.6, 14, -4.6, STRESS) + wheel(10.2, -8.8, 1.2, 6) + wheel(13, -8.8, 1.2, 6)
    return strokes + arrow((14.6, -6), (17, -6), STRESS) + arrow((12, -3.4), (12, 0), DETAIL)


# name -> strokes
DRAWINGS = {"order": _order(), "sketch": _sketch(), "note": _note(), "photo": _photo(), "plan": _plan(),
            "joint": _joint(), "register": _register(), "waybill": _waybill(), "saddles": _saddles(),
            "label": _label(), "hours": _hours()}
