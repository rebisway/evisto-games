"""Models of what the inhabitants wear and carry: hats, sack and tools. For the people themselves, see models_body.py."""
import math

from .shapes import Shape


def straw_hat(shape):
    shape.loft((0, .165, -.008), ((-.012, .195, .205), (.0, .200, .212), (.008, .150, .160), (.014, .105, .117), (.022, .098, .111), (.085, .083, .095), (.108, .057, .064), (.112, .005, .006)), "straw", sides=30)
    shape.loft((0, .182, -.008), ((0, .1035, .1155), (.022, .1005, .113)), "leather", sides=30)


def yellow_hat(shape):
    shape.loft((0, .165, -.004), ((-.010, .112, .154, 0, .018), (.0, .114, .156, 0, .018), (.008, .102, .118), (.05, .099, .115), (.085, .078, .092), (.106, .041, .049), (.112, .005, .006)), "yellow", sides=28)
    for x in (-.028, 0, .028):
        shape.loft((x, .172, -.004), ((.03, .006, .111), (.075, .006, .092), (.112, .006, .04)), "yellow", sides=10, tone=1.1)


def pack():
    """Full sack on the back, with its strap."""
    shape = Shape().loft((0, .05, -.25), ((0, .10, .08), (.03, .18, .13), (.14, .21, .155), (.28, .185, .14), (.38, .09, .075), (.42, .045, .04), (.47, .085, .06)),
                         "burlap", sides=22, rough=.03, pleats=.05)
    shape.turned((0, .46, -.25), ((.048, 0), (.052, .008), (.048, .018)), "rope", sides=12)
    shape.bar((-.17, .46, -.02), (.06, .22, .142), .013, "rope", 6)
    return shape.bar((.06, .22, .142), (.17, .08, .06), .013, "rope", 6)


# Tools, around the hand which holds them, handle along z

def tongs():
    shape = Shape()
    for side in (-1, 1):
        shape.bar((side * .022, 0, -.13), (side * .012, 0, .04), .010, "can", 8)
        shape.bar((side * .012, 0, .04), (side * -.022, 0, .46), .007, "steel", 8)
        shape.bar((side * -.022, 0, .46), (side * -.004, 0, .60), .007, "steel", 8, end=.005)
    return shape.turned((0, -.012, .16), ((.012, 0), (.012, .024)), "steel", sides=10)


def rake():
    shape = Shape().bar((0, 0, -.6), (0, 0, 1.), .015, "wood", 10)
    shape.bar((0, 0, .93), (0, -.01, 1.03), .02, "steel", 10)
    shape.box((0, -.01, 1.03), (.44, .022, .02), "steel")
    for n in range(12):
        shape.bar((-.21 + .038 * n, -.015, 1.035), (-.21 + .038 * n, -.095, 1.02), .005, "steel", 6, end=.003)
    return shape


def spade():
    shape = Shape().bar((0, 0, -.55), (0, 0, .55), .016, "wood", 10)
    shape.bar((-.07, 0, -.56), (.07, 0, -.56), .014, "wood", 8)
    shape.bar((0, 0, .50), (0, -.01, .66), .021, "steel", 10)
    blade = ((-.09, -.004, .64), (.09, -.004, .64), (.085, -.012, .82), (0, -.018, .92), (-.085, -.012, .82))
    shape.face(blade, "tin")
    shape.face(tuple((x, y - .005, z) for x, y, z in reversed(blade)), "tin")
    return shape


def pickaxe():
    """Its head across the end of the handle, pointed on one side, flat on the other."""
    shape = Shape().bar((0, 0, -.45), (0, 0, .47), .019, "wood", 10)
    shape.box((0, 0, .44), (.05, .07, .07), "steel", tone=.9)
    shape.bar((.02, 0, .44), (.27, 0, .37), .021, "steel", 8, end=.005)
    return shape.box((-.14, 0, .41), (.26, .022, .055), "steel", (0, 0, 0), 1.)


def bucket(full=False):
    """Hung by its handle from the hand."""
    shape = Shape().turned((0, -.46, 0), ((.10, 0), (.14, .27), (.147, .275), (.135, .275), (.10, .03)), "tin", sides=20)
    for side in (-1, 1):
        shape.bar((side * .143, -.20, 0), (side * .09, -.06, 0), .005, "steel", 6)
    shape.bar((-.09, -.06, 0), (.09, -.06, 0), .009, "wood", 8)
    if full:
        shape.turned((0, -.24, 0), ((.13, 0), (.02, .004)), "blue", sides=20, tone=1.3)
    return shape


def hammer():
    shape = Shape().loft((0, 0, 0), ((-.12, .017, .014), (-.02, .015, .012), (.12, .012, .010), (.33, .013, .010)), "wood", (0, math.pi / 2, 0), 10)
    shape.box((0, 0, .32), (.028, .05, .032), "steel")
    shape.turned((0, -.085, .32), ((.017, 0), (.019, .012), (.012, .03), (.013, .065)), "steel", sides=12)
    return shape.box((0, .062, .325), (.024, .09, .012), "steel", (0, .25, 0))


def saw():
    shape = Shape()
    shape.loft((0, -.005, .0), ((-.06, .010, .018), (-.045, .013, .024), (.05, .013, .022), (.065, .010, .017)), "wood", sides=12)
    shape.box((0, .035, .05), (.022, .03, .09), "wood")
    shape.box((0, -.05, .05), (.022, .03, .09), "wood")
    shape.face(((.002, .045, .08), (.002, .030, .58), (.002, -.02, .58), (.002, -.07, .08)), "tin")
    shape.face(((-.002, -.07, .08), (-.002, -.02, .58), (-.002, .030, .58), (-.002, .045, .08)), "tin")
    for n in range(24):
        z = .09 + .02 * n
        y = -.07 + .05 * (z - .08) / .5
        shape.face(((.002, y, z), (.002, y - .009, z + .010), (.002, y + .002, z + .02)), "tin", 1.2)
    return shape
