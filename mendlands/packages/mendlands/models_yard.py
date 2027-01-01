"""Models of what the player builds in the camp, and of the materials which come from the sorting."""
import math

from .shapes import Shape, wavy

FLOOR = .17             # metres of the floor of a storage area above the ground
FEET = -.7              # metres down to which the posts go, on a slope


def stakes(wide, deep):
    """Stakes and cord around a site, in half metres sizes of its ground."""
    shape = Shape()
    corners = (-wide, -deep), (wide, -deep), (wide, deep), (-wide, deep)
    for n, (x, z) in enumerate(corners):
        shape.bar((x, FEET, z), (x + .03, .62, z + .02), .028, "wood", 8, .95 + .05 * n, end=.022)
        shape.turned((x + .03, .60, z + .02), ((.03, 0), (.032, .05), (.026, .06)), "can", sides=8)
        following = corners[(n + 1) % 4]
        for k in range(6):
            a, b = ((x + (following[0] - x) * t, .52 - .16 * t * (1 - t), z + (following[1] - z) * t) for t in (k / 6, (k + 1) / 6))
            shape.bar(a, b, .007, "rope", 5, 1.2)
    return shape


def stakes_storage():
    return stakes(2.1, 2.1)


def stakes_sorting():
    return stakes(3., 2.)


def stakes_craft_shop():
    return stakes(3., 2.)


def storage():
    """Raised floor of old boards on beams, edged with logs, with a low fence on three sides."""
    shape = Shape()
    for n in range(9):
        a = n * 2.4
        shape.loft((2.0 * math.sin(a), -.12, 2.0 * math.cos(a)), ((0, .30, .26), (.10, .27, .22), (.17, .14, .12)), "gravel", (a, 0, 0), 9, .9 + .05 * (n % 4), rough=.18, seed=n)
    for x in (-1.6, -.55, .55, 1.6):
        shape.box((x, -.25, 0), (.14, .74, 4.1), "dark_wood", tone=1.05)
    for n in range(20):
        shape.box((.012 * (n * 7 % 5 - 2), FLOOR - .015, -2. + .2105 * n), (4.1 + .03 * (n * 5 % 4), .03, .195), "old_wood", tone=.84 + .05 * (n * 7 % 6))
    posts = [(-2., z) for z in (-2., -.67, .67, 2.)] + [(2., z) for z in (-2., -.67, .67, 2.)] + [(x, -2.) for x in (-.67, .67)]
    for n, (x, z) in enumerate(posts):
        shape.bar((x, FEET, z), (x + .01 * (n % 3 - 1), 1.02 + .03 * (n * 3 % 4), z), .052, "wood", 10, .9 + .04 * (n % 4), end=.045)
    for y in (.45, .82):
        for x in (-2., 2.):
            shape.box((x * 1.025, y, 0), (.03, .13, 4.15), "old_wood", (0, .006, 0), .88 + .1 * (y > .5))
        shape.box((0, y, -2.05), (4.1, .13, .03), "old_wood", (0, 0, .005), .95)
    # tally board at the entrance
    shape.box((2.02, .98, 1.82), (.03, .32, .44), "wood", tone=1.15)
    for n in range(5):
        shape.box((2.04, 1.0, 1.70 + .055 * n), (.006, .16, .014), "soot", (0, 0, .12 if n == 4 else 0))
    return shape


def sorting():
    """A table under an awning, its sloping sieve, and open boxes for what is sorted."""
    shape = Shape()
    # table, near the front
    for x in (-1.15, 0, 1.15):
        for z in (1.12, 1.82):
            shape.box((x, .08, z), (.09, 1.56, .09), "dark_wood", tone=1.1)
    for n in range(5):
        shape.box((0, .87, 1.13 + .172 * n), (2.6, .035, .16), "old_wood", tone=.86 + .06 * (n * 3 % 4))
    shape.box((0, .96, 1.03), (2.6, .16, .03), "wood")
    for x in (-1.29, 1.29):
        shape.box((x, .96, 1.47), (.03, .16, .9), "wood", tone=.95)
    # what is being sorted
    shape.turned((-.55, .92, 1.45), ((.036, 0), (.04, .012), (.04, .19), (.015, .25), (.015, .285)), "bottle", (.6, 1.53, 0), 12)
    shape.turned((-.2, .92, 1.62), ((.031, 0), (.033, .005), (.033, .11), (.028, .118)), "can", (2, 1.55, 0), 12)
    shape.box((.35, .91, 1.4), (.30, .02, .22), "carton", (.4, 0, 0))
    shape.box((.75, .92, 1.6), (.07, .03, .40), "wood", (1.1, 0, 0))
    # sieve, on the left
    for x in (-2.75, -1.65):
        shape.beam((x, .25, 1.5), (x, 1.35, .25), .06, "wood")
        shape.bar((x, FEET, .3), (x, 1.30, .3), .035, "dark_wood", 8, 1.1)
        shape.bar((x, FEET, 1.4), (x, .34, 1.4), .035, "dark_wood", 8, 1.1)
    for n in range(12):
        t = n / 11
        shape.bar((-2.75, .28 + 1.04 * t, 1.46 - 1.18 * t), (-1.65, .28 + 1.04 * t, 1.46 - 1.18 * t), .006, "steel", 5)
    for n in range(13):
        x = -2.70 + n * .083
        shape.bar((x, .27, 1.48), (x, 1.33, .27), .005, "steel", 5)
    # boxes, along the back and on the right
    for x, z in BINS:
        for side in (-1, 1):
            shape.box((x + side * .41, .27, z), (.03, .54, .84), "old_wood", tone=.9 + .06 * side)
            shape.box((x, .27, z + side * .41), (.84, .54, .03), "old_wood", tone=.98)
        shape.box((x, .05, z), (.80, .04, .80), "dark_wood")
        for a in (-1, 1):
            for b in (-1, 1):
                shape.box((x + a * .38, -.05, z + b * .38), (.06, 1.24, .06), "dark_wood", tone=1.15)
    # awning over the table and the first boxes
    for x in (-1.45, 1.45):
        shape.bar((x, FEET, -.45), (x, 2.25, -.45), .05, "wood", 10, end=.042)
        shape.bar((x, FEET, 2.), (x, 2.62, 2.), .05, "wood", 10, end=.042)
        shape.bar((x, 2.2, -.65), (x, 2.66, 2.2), .036, "wood", 8)

    def cloth(u, v):
        sag = .12 * math.sin(math.pi * u) * math.sin(math.pi * v) + .02 * math.sin(11 * u) * math.sin(math.pi * v)
        return -1.65 + 3.3 * u, 2.27 + .44 * (1 - v) - sag, 2.25 - 2.95 * v
    shape.sheet(cloth, 24, 12, "canvas", 1.05, inner=.7)
    shape.sheet(lambda u, v: (-1.65 + 3.3 * u, 2.71 - .15 * v - .02 * math.sin(40 * u) * v, 2.25 + .02 * math.sin(30 * u) * v), 36, 2, "canvas", .95)
    return shape


def craft_shop():
    """Open shed: a wall of planks where the tools hang, an iron roof, a workbench with its vice, trestles and a rack for the boards."""
    shape = Shape()
    for x in (-2.8, 0, 2.8):
        shape.box((x, .55, -1.8), (.13, 2.5, .13), "dark_wood", tone=1.1)
    for x in (-2.8, 2.8):
        shape.box((x, .85, 1.3), (.13, 3.1, .13), "dark_wood", tone=1.1)
        shape.beam((x, 1.83, -2.1), (x, 2.42, 1.7), .10, "dark_wood", 1.05)
        shape.beam((x, 1.75, .75), (x, 2.33, 1.28), .07, "wood")
    for n in range(12):         # wall
        shape.box((.01 * (n % 3 - 1), .16 + .145 * n, -1.72), (5.75, .138, .028), "old_wood", (0, 0, .002 * (n % 3 - 1)), .82 + .05 * (n * 5 % 7))
    for z in (-1.9, -.2, 1.5):
        shape.box((0, 1.88 + .155 * (z + 2.1), z), (5.9, .07, .09), "dark_wood")
    for n in range(5):          # roof
        x = -3.1 + 1.24 * n
        shape.sheet(wavy((x, 1.90 + .012 * (n % 2), -2.25), (0, .62, 4.1), (1.30, 0, 0), (0, .99, -.15), 9, .016), 36, 2, "rust" if n == 3 else "tin", (.95, 1.05, 1., .9, 1.02)[n])
    # workbench
    for x in (-.85, 1.15):
        for z in (.72, 1.34):
            shape.box((x, .1, z), (.10, 1.5, .10), "wood", tone=.9)
        shape.box((x, .28, 1.03), (.08, .09, .6), "wood", tone=.9)
    for n in range(3):
        shape.box((.15, .87, .74 + .29 * n), (2.5, .07, .28), "wood", tone=.96 + .07 * n)
    shape.box((.15, .32, 1.03), (2.0, .025, .5), "old_wood")
    shape.box((-.80, .97, 1.36), (.16, .13, .14), "steel", tone=.8)
    shape.box((-.80, .97, 1.56), (.16, .13, .05), "steel", tone=.9)
    shape.bar((-.80, .96, 1.4), (-.80, .96, 1.70), .016, "steel", 8)
    shape.bar((-.90, .96, 1.70), (-.70, .96, 1.70), .009, "steel", 6)
    shape.box((.45, .925, 1.02), (.9, .03, .16), "wood", (.10, 0, 0), 1.2)       # board being planed
    shape.box((.62, .98, 1.02), (.24, .07, .065), "dark_wood", (.10, 0, 0), 1.3)
    shape.turned((1.05, .905, .85), ((.05, 0), (.055, .10), (.05, .10), (.045, .01)), "can", sides=14)
    for n in range(9):          # shavings
        a = n * 2.4
        shape.turned((.4 + .5 * math.sin(a), .02, 1.35 + .35 * math.cos(a)), ((.022, 0), (.026, .02), (.022, .03)), "wood", (a, 1.2, 0), 8, tone=1.25, ends=False)
    # tools on the wall
    shape.box((.1, 1.36, -1.69), (2.6, .09, .03), "wood")
    for n in range(4):
        x = -.95 + .55 * n
        if n % 2:
            shape.box((x, 1.12, -1.66), (.03, .40, .03), "wood")
            shape.box((x, 1.30, -1.65), (.17, .055, .05), "steel")
        else:
            shape.box((x, 1.26, -1.66), (.10, .12, .025), "wood", tone=1.1)
            shape.box((x, 1.02, -1.66), (.09, .40, .005), "tin", (0, 0, .05), narrow=.6)
    shape.turned((1.25, 1.12, -1.66), ((.10, 0), (.13, .03), (.10, .05)), "rope", (0, 1.57, 0), 16, ends=False)
    # trestles, on the left
    for x in (-2.3, -1.45):
        for side in (-1, 1):
            shape.beam((x, .62, .95), (x + .05 * side, 0, .95 + .26 * side), .05, "wood", .92)
    shape.box((-1.88, .65, .95), (1.3, .06, .09), "wood", tone=1.05)
    # rack for the boards, on the right
    for x in (1.75, 2.55):
        for y in (.10, .75):
            shape.box((x, y, -1.05), (.07, .06, 1.2), "dark_wood")
        shape.box((x, .45, -.50), (.07, 1.2, .07), "dark_wood", tone=1.1)
    return shape


def board():
    """A neat pile of three sawn boards."""
    shape = Shape()
    for n in range(3):
        shape.box((.012 * (n - 1), .018 + .036 * n, .02 * (n % 2)), (.30, .03, 1.5), "wood", (.01 * (n - 1), 0, 0), 1.08 + .06 * n)
    return shape


def wheelbarrow():
    """Wheel in front (+z), legs and handles behind. The middle is between the legs and the wheel."""
    shape = Shape()
    shape.turned((-.04, .19, .55), ((.125, 0), (.18, .005), (.19, .02), (.19, .06), (.18, .075), (.125, .08), (.125, 0)), "sole", (0, 0, -math.pi / 2), 24, tone=1.2, ends=False)
    shape.turned((-.015, .19, .55), ((.03, 0), (.13, .005), (.13, .025), (.03, .03)), "steel", (0, 0, -math.pi / 2), 18)
    shape.bar((-.13, .19, .55), (.13, .19, .55), .013, "steel", 8)
    for side in (-1, 1):
        shape.beam((side * .11, .20, .62), (side * .27, .60, -.95), .042, "wood", 1.05)
        shape.bar((side * .262, .588, -.90), (side * .285, .635, -1.10), .022, "wood", 10, 1.2)
        shape.beam((side * .215, .42, -.28), (side * .24, .0, -.40), .038, "dark_wood", 1.1)
    shape.bar((-.235, .13, -.36), (.235, .13, -.36), .010, "steel", 6)
    # box, wider at its top
    for n in range(4):
        shape.box((-.195 + .13 * n, .43, .06), (.125, .022, .72), "wood", (0, .13, 0), .95 + .05 * (n % 3))
    for side in (-1, 1):
        shape.box((side * .30, .57, .06), (.022, .27, .80), "wood", (0, .13, -side * .22), 1.02)
    shape.box((0, .56, -.33), (.58, .28, .022), "wood", (0, -.10, 0), .97)
    shape.box((0, .50, .45), (.58, .30, .022), "wood", (0, .42, 0), 1.06)
    return shape


BINS = tuple((-2.55 + .93 * n, -1.5) for n in range(6)) + ((2.55, -.45), (2.55, .55))


def glass_crate():
    shape = Shape()
    for side in (-1, 1):
        shape.box((side * .29, .13, 0), (.02, .26, .42), "wood", tone=.95)
        shape.box((0, .07, side * .21), (.58, .10, .02), "wood")
        shape.box((0, .21, side * .21), (.58, .07, .02), "wood", tone=1.08)
    shape.box((0, .02, 0), (.58, .02, .42), "old_wood")
    for n in range(12):
        x, z = -.21 + .14 * (n % 4), -.13 + .13 * (n // 4)
        shape.turned((x, .03, z), ((.036, 0), (.04, .012), (.04, .19), (.015, .25), (.015, .29)), "bottle" if n % 3 else "glass", (n, .05 * (n % 3 - 1), 0), 10, tone=.9 + .1 * (n % 4))
    return shape


def plastic():
    """Cans and drums of plastic tied together."""
    shape = Shape()
    for n, (x, z, paint) in enumerate(((-.2, -.1, "blue"), (.12, -.14, "yellow"), (-.05, .19, "shirt"))):
        shape.loft((x, 0, z), ((0, .12, .10), (.02, .14, .115), (.30, .14, .115), (.36, .09, .07), (.38, .035, .035), (.42, .035, .035)), paint, (n * .9, 0, 0), 14, 1., square=.6)
        shape.bar((x - .06, .40, z), (x + .07, .37, z), .012, paint, 6, .9)
    return shape.turned((.27, .11, .17), ((.10, 0), (.115, .02), (.115, .30), (.10, .32)), "blue", (.8, 1.5, 0), 14, tone=1.15)


def tyres():
    shape = Shape()
    profile = ((.17, .03), (.20, 0), (.29, .005), (.32, .04), (.32, .14), (.29, .175), (.20, .18), (.17, .15), (.19, .09), (.17, .03))
    for n, (x, z) in enumerate(((0, 0), (.04, .02), (-.02, .03))):
        shape.turned((x, .18 * n, z), profile, "sole", (n, 0, 0), 22, tone=1.2 + .1 * n, ends=False)
    return shape


def heap(paint, second, seed, rough=.12):
    shape = Shape()
    shape.loft((0, -.02, 0), ((0, .40, .38), (.05, .37, .35), (.15, .26, .24), (.24, .13, .12), (.28, .03, .03)), paint, (seed, 0, 0), 16, rough=rough, seed=seed)
    for n in range(12):
        a, away = n * 2.4, .10 + .30 * (n * 5 % 7) / 7
        size = .035 + .015 * (n % 3)
        shape.loft((away * math.sin(a), .27 - .62 * away, away * math.cos(a)), ((-size, .4 * size, .4 * size), (0, size, size), (size, .4 * size, .4 * size)),
                   second, (a, .3, 0), 7, .85 + .08 * (n % 5), rough=.2, seed=n)
    return shape


def organic():
    """Peelings, leaves and earth, on their way to be compost."""
    shape = heap("bark", "olive", 5)
    for n in range(7):
        a = n * 2.1
        shape.box((.2 * math.sin(a), .19, .2 * math.cos(a)), (.10, .006, .06), "ochre" if n % 2 else "olive", (a, .5, .3))
    return shape


def gravel():
    return heap("gravel", "stone", 8, .08)


def residue():
    """Closed grey bag."""
    shape = Shape()
    shape.loft((0, 0, 0), ((0, .13, .12), (.03, .24, .19), (.12, .27, .21), (.21, .24, .19), (.28, .12, .10), (.32, .05, .05), (.36, .09, .06)),
               "burlap", sides=20, rough=.04, pleats=.06, seed=3, tone=.85)
    return shape.turned((0, .305, 0), ((.052, 0), (.06, .012), (.052, .025)), "rope", sides=10)


def pipe():
    """A metre of pipe along +z, with its joint."""
    shape = Shape().bar((0, 0, -.02), (0, 0, 1.02), .055, "blue", 10, .95)
    return shape.bar((0, 0, -.06), (0, 0, .06), .075, "steel", 10, 1.1)


PIVOT = .98             # metres of the axis of the handle above the ground


def pump():
    """Hand pump on a wooden base. Who works it stands in front (+z)."""
    shape = Shape().box((0, .05, 0), (.62, .10, .62), "dark_wood", tone=1.1)
    shape.turned((0, .10, 0), ((.17, 0), (.17, .03), (.10, .05), (.095, .30), (.12, .32), (.12, .74), (.14, .76), (.14, .80), (.05, .84)), "can", sides=20, tone=1.05)
    shape.bar((0, .62, -.08), (0, .60, -.30), .045, "can", 12, 1.05)
    shape.bar((0, .60, -.29), (0, .10, -.30), .04, "steel", 10)
    shape.box((0, PIVOT - .02, .04), (.07, .20, .06), "steel")
    return shape.bar((-.06, PIVOT, .04), (.06, PIVOT, .04), .018, "steel", 8, 1.2)


def pump_handle():
    """The same, from its axis."""
    shape = Shape().beam((0, 0, -.12), (0, .02, .62), .035, "steel")
    shape.bar((-.11, .02, .62), (.11, .02, .62), .02, "wood", 10, 1.2)
    return shape.bar((0, -.01, -.10), (0, -.20, -.02), .014, "steel", 8, 1.2)


def valve(turn):
    """A brass valve on a pipe along +z, its lever turned from the way of the water."""
    shape = Shape().turned((0, 0, -.13), ((.075, 0), (.075, .26)), "yellow_paint", (0, math.pi / 2, 0), 18, tone=1.15)
    for z in (-.13, .13):
        shape.turned((0, 0, z), ((.098, -.025), (.098, .025)), "yellow_paint", (0, math.pi / 2, 0), 6, tone=1.05)
    shape.bar((0, .04, 0), (0, .15, 0), .030, "steel", 12)
    s, c = math.sin(turn), math.cos(turn)
    shape.box((.11 * s, .165, .11 * c), (.055, .022, .34), "can", (turn, 0, 0), 1.2)
    return shape.turned((0, .165, 0), ((.036, -.01), (.036, .02), (.01, .026)), "steel", sides=12)


def valve_open():
    return valve(0.)


def valve_half():
    return valve(math.pi / 4)


def valve_closed():
    return valve(math.pi / 2)


def sand():
    return heap("carton", "carton", 11, .04)


def charcoal():
    """Burnt sticks in a heap."""
    shape = heap("sole", "sole", 6)
    for n in range(9):
        a, away = n * 2.4, .08 + .03 * (n % 7)
        shape.bar((away * math.sin(a) - .09 * math.cos(a), .25 - .5 * away, away * math.cos(a)), (away * math.sin(a) + .09 * math.cos(a), .28 - .5 * away, away * math.cos(a) + .05), .024, "sole", 7, .7 + .1 * (n % 4))
    return shape


def stakes_shelter():
    return stakes(2.1, 2.1)


def shelter():
    """Cabin of salvaged planks on posts, its iron roof leaning to the back, a curtain for door towards +z."""
    shape = Shape()
    wide, deep, floor, front, back = 1.95, 1.75, .30, 2.62, 2.05       # half sizes, then heights
    for x in (-1.85, 0, 1.85):
        for z in (-1.65, 0, 1.65):
            shape.bar((x, FEET, z), (x, floor - .04, z), .085, "bark", 10)
    for x in (-1.85, 0, 1.85):
        shape.box((x, floor - .09, 0), (.11, .12, 3.6), "dark_wood")
    for n in range(18):         # floor, longer than the walls: it makes the threshold
        shape.box((0, floor - .015, -1.75 + .213 * n), (4., .03, .20), "old_wood", tone=.84 + .05 * (n * 7 % 6))
    shape.box((0, floor + .9, -.04), (2 * wide - .12, 1.8, 2 * deep - .16), "soot")      # dark behind the gaps
    for x in (-wide, wide):
        for z, high in ((deep, front), (-deep, back)):
            shape.box((x, floor + (high - floor) / 2, z), (.11, high - floor, .11), "dark_wood", tone=1.15)

    def top(z):
        """Height of the walls under the roof."""
        return back + (front - back) * (z + deep) / (2 * deep)

    for side in (-1, 1):
        for n in range(21):
            x, z = -wide + (n + .5) * 2 * wide / 21, side * deep
            tone, paint = .82 + .06 * ((n * 7 + side) % 6), "wood" if (n * 5 + side) % 7 == 0 else "old_wood"
            parts = ((floor, top(z)),)
            if side > 0 and -1.25 < x < -.25:           # over the door
                parts = ((floor + 1.92, top(z)),)
            elif side > 0 and .40 < x < 1.40:           # around the window
                parts = ((floor, floor + .85), (floor + 1.55, top(z)))
            for low, high in parts:
                shape.box((x, (low + high) / 2, z), (.180, high - low, .035), paint, (0, 0, .006 * (n % 3 - 1)), tone)
        for n in range(19):
            z = -deep + (n + .5) * 2 * deep / 19
            shape.box((side * wide, (floor + top(z)) / 2, z), (.035, top(z) - floor, .178), "wood" if n % 6 == 2 else "old_wood", tone=.82 + .06 * (n * 5 % 6))
    # sheet of iron nailed over a hole, on the right
    shape.sheet(wavy((wide + .03, .62, .9), (0, 0, -1.1), (0, .8, 0), (1, 0, 0), 7, .012), 28, 2, "rust")
    # curtain, then the frame of the door and of the window
    shape.sheet(lambda u, v: (-1.24 + .80 * u, floor + .06 + 1.86 * v, deep + .02 + .035 * math.sin(17 * u) * (1.2 - v)), 26, 4, "awning", 1.1)
    for x in (-1.29, -.21):
        shape.box((x, floor + .98, deep + .03), (.09, 1.98, .06), "wood", tone=1.05)
    shape.box((-.75, floor + 1.97, deep + .03), (1.17, .09, .07), "wood", tone=1.1)
    shape.box((.90, floor + 1.20, deep - .01), (1., .70, .01), "glass")
    for x in (.40, .90, 1.40):
        shape.box((x, floor + 1.20, deep + .02), (.08 if x != .90 else .04, .74, .05), "wood", tone=1.1)
    for y in (floor + .84, floor + 1.56):
        shape.box((.90, y, deep + .03), (1.12, .08, .09), "wood", tone=1.1)
    for n in range(2):          # steps
        shape.box((-.75, .06 + .11 * n, 2.22 - .20 * n), (1.05, .10, .26), "dark_wood", tone=1.1 + .1 * n)
    # bench and a pair of blankets which dry
    shape.box((.95, floor + .30, deep + .16), (1.2, .05, .26), "wood", tone=1.05)
    for x in (.50, 1.40):
        shape.box((x, floor + .13, deep + .16), (.06, .30, .22), "dark_wood")
    # roof: rafters, sheets, and stones against the wind
    for x in (-wide, 0, wide):
        shape.beam((x, back - .02, -deep - .3), (x, front + .10, deep + .35), .09, "dark_wood", 1.05)
    rise, low = front - back + .14, back + .06
    for n in range(4):
        x = -2.2 + 1.08 * n
        shape.sheet(wavy((x, low + .012 * (n % 2), -deep - .35), (0, rise, 2 * deep + .75), (1.16, 0, 0), (0, .985, -.17), 8, .016), 34, 2,
                    "rust" if n == 1 else "tin", (1., 1.05, .92, 1.04)[n])
    for n, (x, z) in enumerate(((-1.5, -1.2), (.2, -1.5), (1.6, -.9), (-.4, 1.2))):
        y = low + rise * (z + deep + .35) / (2 * deep + .75)
        shape.loft((x, y, z), ((-.05, .11, .09), (.04, .15, .12), (.12, .06, .05)), "stone", (n, .16, 0), 9, 1., rough=.2, seed=n)
    return shape


def better_storage():
    """What an improved storage area gets: an iron roof on six posts."""
    shape = Shape()
    for x in (-2.02, 2.02):
        for z in (-2.02, 0, 2.02):
            shape.box((x, 1.10 + .10 * z, z), (.13, 3.75 + .2 * z, .13), "dark_wood", tone=1.1 + .04 * (z > 0))
        shape.beam((x, 2.72, -2.35), (x, 3.32, 2.35), .11, "dark_wood", 1.05)
        shape.beam((x, 2.25, 1.35), (x, 3.12, 1.95), .07, "wood")
    for z in (-2.1, -.7, .7, 2.1):
        shape.box((0, 3.06 + .128 * z, z), (4.7, .08, .09), "dark_wood")
    for n in range(4):
        x = -2.45 + 1.21 * n
        shape.sheet(wavy((x, 2.80 + .012 * (n % 2), -2.5), (0, .64, 5.), (1.27, 0, 0), (0, .99, -.13), 9, .016), 36, 2, "rust" if n == 2 else "tin", (1., 1.05, .95, 1.03)[n])
    return shape


def better_sorting():
    """The same for a sorting area: a drum sieve turned by hand, at the end of the table."""
    shape = Shape()
    x, low, high = 2.15, .78, 1.02
    for z, y in ((.95, high), (2.05, low)):
        for side in (-1, 1):
            shape.beam((x + .42 * side, FEET, z), (x + .10 * side, y, z), .08, "dark_wood", 1.1)
        shape.box((x, y - .30, z), (.62, .07, .07), "wood")
    for ring in range(4):
        t = ring / 3
        shape.turned((x, high + (low - high) * t, 1.04 + .92 * t), ((.35, -.025), (.37, 0), (.35, .025)), "rust" if ring % 3 else "steel", (0, math.pi / 2 + .21, 0), 28, ends=False)
    for n in range(28):
        a = n * math.tau / 28
        shape.bar((x + .355 * math.sin(a), high + .355 * math.cos(a), 1.03), (x + .355 * math.sin(a), low + .355 * math.cos(a), 1.97), .007, "steel", 5)
    shape.bar((x, high + .02, .84), (x, low - .04, 2.30), .022, "steel", 10)
    shape.bar((x, low - .04, 2.28), (x + .24, low + .08, 2.28), .016, "steel", 8)
    shape.bar((x + .24, low + .08, 2.26), (x + .24, low + .08, 2.44), .022, "wood", 10, 1.1)
    shape.box((x, .30, 1.5), (.70, .03, .95), "tin", (0, .22, 0))
    return shape


def better_craft_shop():
    """The same for a workshop: a lathe with its wheel, an anvil, a lamp and two more walls."""
    shape = Shape()
    for side in (-1, 1):
        for n in range(11):
            shape.box((side * 2.80, .16 + .145 * n, -.75), (.028, .138, 2.0), "old_wood", (0, .002 * (n % 3 - 1), 0), .84 + .05 * (n * 5 % 6))
    # lathe, on the right
    for z in (.25, 1.15):
        for side in (-1, 1):
            shape.beam((2.15 + .24 * side, FEET, z), (2.15 + .10 * side, .86, z), .08, "wood", .95)
        shape.box((2.15, .28, z), (.36, .07, .05), "wood")
    for x in (2.03, 2.27):
        shape.box((x, .86, .70), (.10, .10, 1.25), "wood", tone=1.05)
    for z in (.28, 1.02):
        shape.box((2.15, 1.02, z), (.20, .26, .11), "dark_wood", tone=1.2)
    shape.turned((2.15, 1.06, .34), ((.035, 0), (.05, .12), (.03, .2), (.055, .36), (.035, .62)), "wood", (0, math.pi / 2, 0), 16, tone=1.25)
    shape.turned((2.15, .46, .13), ((.30, -.03), (.34, 0), (.30, .03)), "rust", (0, math.pi / 2, 0), 28, ends=False)
    for n in range(3):
        a = n * math.pi / 3
        shape.bar((2.15 - .3 * math.sin(a), .46 - .3 * math.cos(a), .13), (2.15 + .3 * math.sin(a), .46 + .3 * math.cos(a), .13), .014, "steel", 6)
    shape.bar((2.13, .78, .13), (2.13, 1.06, .20), .010, "leather", 6)
    shape.box((2.15, .10, .75), (.30, .03, .70), "old_wood", (0, .10, 0))
    # anvil on its block, on the left
    shape.turned((-1.85, 0, .20), ((.21, 0), (.20, .48)), "bark", sides=16, tone=1.1)
    shape.box((-1.85, .52, .20), (.22, .08, .15), "steel", tone=.75)
    shape.box((-1.85, .62, .20), (.36, .12, .13), "steel", tone=.85)
    shape.turned((-1.67, .63, .20), ((.055, 0), (.045, .10), (.01, .20)), "steel", (math.pi / 2, math.pi / 2, 0), 12, tone=.85)
    shape.bar((.15, 2.2, .9), (.15, 1.78, .9), .006, "rope", 5)
    return shape.turned((.15, 1.62, .9), ((.02, .17), (.13, .08), (.15, .05), (.05, .05), (.045, -.03), (.01, -.04)), "tin", sides=16)


def better_shelter():
    """The same for a shelter: a stove and its pipe, a porch over the door and a store of logs."""
    shape = Shape()
    for x in (-1.95, .30):
        shape.bar((x, FEET, 2.62), (x, 2.13, 2.62), .05, "wood", 10, .95)
        shape.beam((x, 2.48, 1.75), (x, 2.13, 2.75), .07, "dark_wood", 1.1)
    shape.box((-.82, 2.16, 2.62), (2.4, .08, .09), "dark_wood")
    for n in range(2):
        shape.sheet(wavy((-2.08 + 1.25 * n, 2.13, 2.88), (0, .40, -1.15), (1.30, 0, 0), (0, .94, .33), 9, .016), 36, 2, ("rust", "tin")[n], 1.02)
    shape.turned((1.15, 2.3, -.85), ((.085, 0), (.085, 1.35), (.095, 1.35), (.095, 1.40), (.085, 1.40), (.085, 1.5)), "steel", sides=16, tone=.75)
    shape.turned((1.15, 3.84, -.85), ((.17, 0), (.16, .02), (.02, .12)), "steel", sides=16, tone=.8)
    for n in range(13):         # logs against the wall
        row, column = divmod(n, 5)
        shape.bar((-2.10 - .01 * (n % 2), .10 + .15 * row, -1.35 + .155 * column + .07 * (row % 2)), (-2.62, .10 + .15 * row, -1.35 + .155 * column + .07 * (row % 2)), .072, "bark", 9, .95 + .05 * (n % 4), end=.07)
    return shape
