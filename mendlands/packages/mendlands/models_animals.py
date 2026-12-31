"""Models of the wild animals, looking towards +z, their feet on the ground. What moves is apart: wings, legs, heads."""
import math

from .shapes import Shape

DEER_HIP, DEER_LEGS = .60, ((-.085, -.30), (.085, -.30), (-.08, .27), (.08, .27))       # height, then x and z of each leg
DEER_NECK = 0., .74, .36        # where the neck turns
WING = .035, .10                # x and height of the shoulder of a bird
FLUTTER = .004                  # the same of a butterfly


def lie(shape, at, rings, paint, tone=1., **more):
    """A body along z: `rings` are (place along it, half width, half height, rise)."""
    return shape.loft(at, [(along, wide, high, 0, -rise) for along, wide, high, rise in rings], paint, (0, math.pi / 2, 0), tone=tone, **more)


def rabbit():
    shape = Shape()
    lie(shape, (0, .10, 0), ((-.17, .02, .02, .0), (-.15, .065, .065, .0), (-.08, .085, .095, .015), (.02, .072, .080, .01), (.10, .052, .060, .02), (.14, .03, .035, .04)), "fur", 1., sides=16, rough=.025)
    lie(shape, (0, .175, .13), ((-.05, .022, .026, 0), (-.02, .042, .046, .005), (.03, .040, .042, 0), (.07, .024, .026, -.012), (.085, .010, .012, -.014)), "fur", 1.05, sides=14)
    for side in (-1, 1):
        shape.loft((side * .018, .205, .115), ((0, .008, .006), (.04, .017, .007), (.09, .015, .006), (.125, .004, .003)), "fur", (side * .25, -.35, -side * .12), 9, 1.12)
        shape.loft((side * .021, .212, .121), ((0, .003, .002), (.045, .009, .003), (.085, .004, .002)), "pink", (side * .25, -.35, -side * .12), 7)
        shape.loft((side * .037, .185, .150), ((-.008, .003, .003), (0, .008, .008), (.008, .003, .003)), "eye", (0, 0, math.pi / 2), 8)
        shape.loft((side * .062, .02, -.075), ((0, .022, .055), (.05, .030, .060), (.10, .020, .040)), "fur", sides=10, tone=.94)
        lie(shape, (side * .062, .014, -.07), ((-.03, .014, .013, 0), (.04, .016, .012, 0), (.08, .008, .008, 0)), "fur", .92, sides=8)
        shape.bar((side * .035, .09, .09), (side * .034, .008, .115), .015, "fur", 8, .95, end=.011)
    return shape.loft((0, .115, -.185), ((-.025, .010, .010), (0, .028, .026), (.028, .010, .010)), "white_fur", sides=10, rough=.08)


def deer():
    """The trunk of a roe deer, without its legs nor its neck."""
    shape = Shape()
    lie(shape, (0, .72, 0), ((-.46, .02, .03, .06), (-.42, .085, .10, .04), (-.30, .125, .15, .02), (-.08, .125, .155, -.01), (.14, .115, .16, -.01), (.30, .095, .145, .01), (.40, .05, .09, .04), (.43, .02, .03, .05)), "deer", 1., sides=20, rough=.012)
    shape.loft((0, .72, -.455), ((-.09, .035, .012), (0, .062, .022), (.08, .040, .015)), "white_fur", (0, .12, 0), 12)
    for side in (-1, 1):
        shape.loft((side * .070, .50, -.29), ((0, .040, .055), (.13, .055, .095), (.26, .045, .10)), "deer", sides=12, tone=.98)
        shape.loft((side * .068, .50, .27), ((0, .032, .042), (.13, .040, .062), (.24, .030, .06)), "deer", sides=12, tone=.98)
    return shape


def deer_leg():
    """A leg from the hip, which is its origin."""
    shape = Shape()
    shape.bar((0, .04, 0), (0, -.26, -.015), .036, "deer", 10, .95, end=.019)
    shape.bar((0, -.25, -.015), (0, -.55, .012), .017, "deer", 9, .85, end=.013)
    return shape.bar((0, -.54, .012), (0, -.60, .026), .019, "soot", 8, end=.024)


def deer_head():
    """The neck and the head from the shoulders, the head raised."""
    shape = Shape()
    shape.loft((0, -.06, -.03), ((0, .070, .100, 0, 0), (.14, .058, .076, 0, .06), (.30, .044, .055, 0, .13), (.42, .040, .048, 0, .17)), "deer", sides=16)
    lie(shape, (0, .385, .15), ((-.05, .03, .035, 0), (0, .050, .055, 0), (.08, .046, .048, -.012), (.17, .028, .030, -.03), (.215, .022, .022, -.036), (.23, .010, .010, -.036)), "deer", 1.05, sides=16)
    lie(shape, (0, .347, .355), ((0, .017, .014, 0), (.02, .015, .012, 0), (.028, .006, .005, 0)), "soot", sides=9)
    for side in (-1, 1):
        shape.loft((side * .038, .42, .13), ((0, .012, .008), (.06, .030, .010), (.12, .018, .007), (.155, .003, .003)), "deer", (side * .5, -.15, -side * .85), 10, .95)
        shape.loft((side * .044, .397, .205), ((-.010, .003, .003), (0, .011, .011), (.010, .003, .003)), "eye", (0, 0, math.pi / 2), 8)
        shape.bar((side * .020, .43, .15), (side * .045, .58, .13), .009, "wood", 7, .8, end=.007)
        shape.bar((side * .045, .58, .13), (side * .050, .67, .15), .007, "wood", 6, .95, end=.003)
        shape.bar((side * .042, .56, .13), (side * .052, .61, .19), .006, "wood", 6, .95, end=.003)
    return shape


FOX_HIP, FOX_LEGS = .27, ((-.055, -.17), (.055, -.17), (-.05, .15), (.05, .15))      # the same as those of the deer
FOX_NECK = 0., .33, .19


def fox():
    """Its trunk and its long tail."""
    shape = Shape()
    lie(shape, (0, .32, 0), ((-.25, .015, .02, .02), (-.22, .055, .06, .01), (-.12, .072, .080, 0), (.04, .066, .078, -.005), (.15, .062, .078, 0), (.21, .045, .055, .02), (.24, .02, .02, .03)), "fox", 1., sides=18, rough=.02)
    lie(shape, (0, .27, .06), ((-.16, .02, .012, 0), (-.05, .045, .022, 0), (.10, .045, .030, .01), (.16, .02, .02, .03)), "white_fur", sides=12)
    lie(shape, (0, .30, -.23), ((-.40, .008, .008, -.12), (-.35, .030, .030, -.115), (-.27, .050, .050, -.10)), "white_fur", sides=14, rough=.04)
    return lie(shape, (0, .30, -.23), ((-.29, .048, .048, -.105), (-.20, .058, .058, -.085), (-.09, .045, .045, -.04), (.02, .022, .024, .01)), "fox", .97, sides=14, rough=.04)


def fox_leg():
    """From the hip."""
    shape = Shape()
    shape.bar((0, .03, 0), (0, -.13, -.008), .024, "fox", 10, .95, end=.014)
    shape.bar((0, -.12, -.008), (0, -.25, .006), .0135, "soot", 9, 1.1, end=.011)
    return shape.bar((0, -.255, 0), (0, -.255, .032), .014, "soot", 8, 1.1)


def fox_head():
    """The neck and the head from the shoulders."""
    shape = Shape()
    shape.loft((0, -.03, -.03), ((0, .050, .060, 0, 0), (.08, .048, .052, 0, .05), (.15, .040, .042, 0, .09)), "fox", sides=14, rough=.02)
    lie(shape, (0, .125, .09), ((-.05, .025, .028, 0), (-.01, .052, .046, 0), (.04, .046, .038, -.006), (.09, .022, .020, -.018), (.14, .011, .011, -.024)), "fox", 1.05, sides=16)
    lie(shape, (0, .103, .11), ((-.05, .02, .012, 0), (.01, .038, .016, 0), (.07, .016, .010, -.004), (.115, .007, .006, -.006)), "white_fur", sides=12)
    shape.loft((0, .100, .232), ((-.008, .006, .006), (0, .010, .010), (.008, .006, .006)), "soot", sides=9)
    for side in (-1, 1):
        shape.loft((side * .034, .155, .075), ((0, .024, .010), (.035, .017, .008), (.078, .003, .003)), "fox", (0, -.10, -side * .18), 9, .95)
        shape.loft((side * .034, .160, .083), ((0, .015, .004), (.030, .010, .004), (.055, .002, .002)), "soot", (0, -.10, -side * .18), 7)
        shape.loft((side * .036, .137, .135), ((-.007, .003, .003), (0, .007, .007), (.007, .003, .003)), "eye", (0, 0, math.pi / 2), 8)
    return shape


def bird():
    """A thrush without its wings."""
    shape = Shape()
    lie(shape, (0, .085, 0), ((-.10, .010, .008, .0), (-.075, .022, .020, .0), (-.02, .040, .042, .0), (.03, .042, .044, .006), (.065, .030, .032, .022), (.085, .014, .014, .030)), "feather", 1., sides=16)
    lie(shape, (0, .073, .02), ((-.05, .015, .014, 0), (0, .034, .034, 0), (.035, .026, .030, .006), (.05, .008, .008, .01)), "breast", 1., sides=14)
    lie(shape, (0, .128, .082), ((-.030, .012, .012, -.008), (-.008, .027, .027, 0), (.018, .023, .023, 0), (.034, .008, .008, -.003)), "feather", .95, sides=14)
    lie(shape, (0, .124, .112), ((0, .007, .006, 0), (.030, .0015, .0015, -.003)), "carrot", sides=7)
    for side in (-1, 1):
        shape.loft((side * .022, .134, .096), ((-.003, .001, .001), (0, .005, .005), (.003, .001, .001)), "eye", (0, 0, math.pi / 2), 7)
    return shape.sheet(lambda u, v: ((u - .5) * (.030 + .035 * v), .088 - .012 * v, -.09 - .085 * v), 4, 3, "feather", .8, .003)


def bird_legs():
    shape = Shape()
    for side in (-1, 1):
        shape.bar((side * .016, .05, .0), (side * .018, .004, .008), .003, "carrot", 5, .8)
        for turn in (-.5, 0, .5):
            shape.bar((side * .018, .004, .008), (side * .018 + .022 * math.sin(turn), .002, .008 + .022 * math.cos(turn)), .002, "carrot", 4, .8)
    return shape


def folded_wings():
    shape = Shape()
    for side in (-1, 1):
        lie(shape, (side * .037, .098, .0), ((-.115, .003, .006, -.008), (-.06, .008, .022, 0), (.0, .011, .031, .0), (.045, .007, .018, .004), (.06, .003, .005, .006)), "feather", .8, sides=10)
    return shape


def wing(side, long, deep, paint, tone, tip=.35):
    """A wing from its shoulder, along x; `tip` is how far back it goes."""
    def surface(u, v):
        wide = deep * (1 - .55 * v * v) * min(1., 1.4 - v)
        return side * long * v, .012 * math.sin(math.pi * v), (.45 - u) * wide - tip * deep * v * v
    return Shape().sheet(surface, 6, 8, paint, tone, .003)


def bird_left():
    return wing(-1, .19, .085, "feather", .85)


def bird_right():
    return wing(1, .19, .085, "feather", .85)


def butterfly():
    shape = Shape()
    lie(shape, (0, 0, 0), ((-.018, .001, .001, 0), (-.004, .0028, .0028, 0), (.008, .0034, .0034, 0), (.016, .001, .001, 0)), "soot", sides=7)
    for side in (-1, 1):
        shape.bar((0, .001, .014), (side * .008, .007, .028), .0005, "soot", 4)
    return shape


def flutter(side, paint):
    """Both wings of a side, with their dark edge."""
    shape = Shape()
    for z, long, deep, turn in ((.007, .040, .030, .35), (-.006, .030, .030, -.45)):
        for size, color, lift in ((1., "soot", 0.), (.84, paint, .0006)):
            def surface(u, v, size=size, lift=lift):
                a, away = math.tau * u, size * math.sqrt(v)
                x, y = .5 * long * (1 + away * math.cos(a)), .5 * deep * away * math.sin(a) * (.55 + .45 * (1 + away * math.cos(a)) / 2)
                return side * (x * math.cos(turn) + FLUTTER * .2), lift, z + y + x * math.sin(turn)
            shape.sheet(surface, 14, 3, color, 1.15, .0004, 1.)
    return shape


def yellow_left():
    return flutter(-1, "butter")


def yellow_right():
    return flutter(1, "butter")


def orange_left():
    return flutter(-1, "carrot")


def orange_right():
    return flutter(1, "carrot")


def white_left():
    return flutter(-1, "white_fur")


def white_right():
    return flutter(1, "white_fur")


def frog():
    shape = Shape()
    lie(shape, (0, .032, 0), ((-.052, .008, .008, -.012), (-.035, .028, .020, -.004), (0, .036, .026, .006), (.030, .031, .022, .014), (.052, .018, .012, .014), (.060, .005, .004, .012)), "frog", 1., sides=14, rough=.02)
    lie(shape, (0, .022, .004), ((-.03, .012, .010, 0), (.0, .028, .017, 0), (.035, .020, .012, .008), (.045, .005, .004, .01)), "butter", .9, sides=12)
    for side in (-1, 1):
        shape.loft((side * .019, .058, .030), ((-.008, .004, .004), (0, .009, .009), (.008, .004, .004)), "frog", sides=9, tone=1.15)
        shape.loft((side * .024, .060, .033), ((-.004, .002, .002), (0, .0055, .0055), (.004, .002, .002)), "eye", (0, 0, math.pi / 2), 8)
        shape.bar((side * .025, .030, -.030), (side * .052, .026, .004), .012, "frog", 9, .95, end=.008)
        shape.bar((side * .052, .026, .004), (side * .046, .007, -.032), .007, "frog", 8, .9, end=.005)
        shape.bar((side * .046, .005, -.032), (side * .064, .004, .002), .004, "frog", 6, 1.05, end=.007)
        shape.bar((side * .026, .024, .026), (side * .038, .005, .038), .006, "frog", 7, .95, end=.006)
    return shape
