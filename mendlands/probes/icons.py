"""Paints the buttons of toolbar.py from the models of the game: each on black, then on white, for tools/make_icons.py."""
import math

from mendlands import models_lake, models_machine_yard as yard, models_market, models_camp, models_energy, models_garden, models_nature, models_pen, models_people, models_waste, models_water, models_yard, models_works, models_landfill, models_scars, models_vale
from mendlands.animals_mesh import unpacked
from mendlands.flora import CLIMATES
from mendlands.nature_view import TREES as GROWERS
from mendlands.agents import MOST
from mendlands.game import Game, register
from mendlands.nature_view import PLANT
from mendlands.models_body import HIP, body
from mendlands.people import LOOKS
from mendlands.render import COATS, NOISE
from mendlands.shader_animals import color as coloured, parameters
from mendlands.shader_wind import WIND
from mendlands.shapes import THING, Shape
from mendlands.toolbar import COLUMNS, ICONS, PAINTED
from mendlands.walker import VISITOR

register(ui)
game = Game()
game.quality.watch = lambda *_: None
WIDE = .0482
seen, white, meshes = 0, False, {}


def slab(points, deep, paint, tone=1.):
    """A flat outline, its corners counterclockwise seen from the front, given some thickness."""
    shape = Shape()
    front, back = [(x, y, deep / 2) for x, y in points], [(x, y, -deep / 2) for x, y in points]
    middle = sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)
    for n in range(len(points)):
        m = (n + 1) % len(points)
        shape.face(((*middle, deep / 2), front[n], front[m]), paint, tone)
        shape.face(((*middle, -deep / 2), back[m], back[n]), paint, tone)
        shape.face((front[n], back[n], back[m], front[m]), paint, tone * .85)
    return shape


def join(*shapes):
    """Several models as one: (shape, place, scale, function which turns a point)."""
    found = Shape()
    for shape, at, scale, turn in shapes:
        v = shape.vertices
        for n in range(0, len(v), 8):
            x, y, z = turn(v[n:n + 3])
            found.vertices.extend((at[0] + scale * x, at[1] + scale * y, at[2] + scale * z, *turn(v[n + 3:n + 6]), *v[n + 6:n + 8]))
    return found


def straight(p):
    return tuple(p)


def rolled(angle):
    s, c = math.sin(angle), math.cos(angle)
    return lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def upright(angle):
    """A tool, made along z, stood up with its head at the top, then rolled."""
    roll = rolled(angle)
    return lambda p: roll((p[0], p[2], -p[1]))


def pause():
    return join(*((slab(((-.13, -.5), (.13, -.5), (.13, .5), (-.13, .5)), .22, "yellow_paint"), (x, 0, 0), 1, straight) for x in (-.27, .27)))


def planks():
    """Three planks, one above the other."""
    return join(*((slab(((-.55, -.11), (.55, -.11), (.55, .11), (-.55, .11)), .20, "yellow_paint"), (0, y, 0), 1, straight) for y in (-.38, 0, .38)))


def play():
    return slab(((.4, .52), (-.55, 0), (.4, -.52)), .22, "olive", 1.3)


def speed():
    arrow = slab(((.3, .45), (-.38, 0), (.3, -.45)), .22, "olive", 1.3)
    return join((arrow, (-.32, 0, 0), 1, straight), (arrow, (.32, 0, 0), 1, straight))


def day():
    """A sun over a hill."""
    shape = Shape().turned((0, .05, 0), ((.01, -.09), (.36, -.07), (.40, 0), (.36, .07), (.01, .09)), "yellow", (0, math.pi / 2, 0), 32, tone=1.35)
    for n in range(12):
        a = n * math.tau / 12
        shape.beam((.50 * math.sin(a), .05 + .50 * math.cos(a), 0), (.72 * math.sin(a), .05 + .72 * math.cos(a), 0), .09, "yellow", 1.3)
    return shape


def quality():
    """A framed landscape."""
    shape = Shape()
    shape.box((0, 0, -.04), (1.24, .94, .04), "sky", tone=1.35)
    shape.face(((-.6, -.45, 0), (.6, -.45, 0), (.6, -.10, 0), (.1, -.22, 0), (-.25, .02, 0), (-.6, -.12, 0)), "olive", 1.2)
    shape.face(((-.1, -.21, -.008), (.62, -.21, -.008), (.30, .30, -.008)), "stone", 1.35)
    shape.turned((-.32, .24, -.01), ((.12, .0), (.01, .01)), "yellow", (0, math.pi / 2, 0), 20, tone=1.3)
    for side in (-1, 1):
        shape.box((side * .66, 0, .02), (.11, 1.09, .13), "wood", tone=1.1)
        shape.box((0, side * .49, .02), (1.43, .11, .13), "wood", tone=1.2)
    return shape


def boot():
    shape = Shape()
    shape.loft((0, 0, 0), ((.05, .15, .20, 0, .0), (.25, .145, .17, 0, -.02), (.5, .15, .165, 0, -.03), (.74, .17, .18, 0, -.03)), "leather", sides=20, tone=1.35)
    shape.loft((0, 0, .15), ((.03, .16, .36), (.12, .165, .36), (.22, .14, .28, 0, -.05), (.30, .10, .16, 0, -.10)), "leather", sides=20, tone=1.35)
    shape.loft((0, -.05, .13), ((0, .175, .39), (.09, .175, .39)), "sole", sides=20, tone=1.2)
    shape.loft((0, .70, -.03), ((0, .185, .195), (.08, .185, .195)), "burlap", sides=20)
    for n in range(4):
        shape.bar((-.09, .28 + .10 * n, .20 - .04 * n), (.09, .31 + .10 * n, .19 - .04 * n), .017, "shirt", 6)
    return shape


def eye():
    shape = Shape().loft((0, 0, 0), ((-.32, .04, .04), (-.24, .34, .16), (0, .60, .24), (.24, .34, .16), (.32, .04, .04)), "shirt", sides=32, tone=1.3)
    shape.turned((0, 0, .19), ((.23, 0), (.21, .06), (.01, .08)), "blue", (0, math.pi / 2, 0), 28, tone=1.3)
    return shape.turned((0, 0, .26), ((.11, 0), (.09, .03), (.01, .035)), "eye", (0, math.pi / 2, 0), 24)


def person(number):
    """Measured from the hips."""
    return join((body(LOOKS[number]), (0, -HIP, 0), 1, straight))


def back():
    """Somebody seen from behind."""
    return join((person(VISITOR), (0, 0, 0), 1, lambda p: (-p[0], p[1], -p[2])))


def bird():
    shape = Shape().loft((0, 0, 0), ((-.42, .10, .02), (-.30, .06, .05), (-.05, .15, .13), (.20, .13, .12), (.34, .08, .08)), "shirt", (0, 1.35, 0), 20, 1.35)
    shape.loft((0, .09, .38), ((-.12, .05, .05), (0, .115, .115), (.12, .05, .05)), "shirt", sides=18, tone=1.35)
    shape.turned((0, .07, .47), ((.05, 0), (.01, .16)), "yellow", (0, math.pi / 2, 0), 12, tone=1.3)
    for side in (-1, 1):
        wing = ((side * .08, .06, .24), (side * .45, .34, .22), (side * .88, .46, -.10), (side * .45, .26, -.20), (side * .08, .04, -.20))
        for face, up in ((wing, 0), (wing[::-1], .012)):
            shape.face([(x, y + side * (up - .006), z) for x, y, z in face], "sky", 1.35)
    return shape


def arrow_round(paint, turns=.80):
    """An arrow which goes round."""
    shape, last = Shape(), 26
    points = [(.5 * math.sin(n / last * turns * math.tau), .5 * math.cos(n / last * turns * math.tau), 0) for n in range(last + 1)]
    for a, b in zip(points, points[1:]):
        shape.bar(a, b, .10, paint, 12, 1.2)
    a = turns * math.tau
    end, way = points[-1], (math.cos(a), -math.sin(a))
    side = -way[1], way[0]
    head = [(end[0] + .27 * side[0], end[1] + .27 * side[1]), (end[0] - .27 * side[0], end[1] - .27 * side[1]), (end[0] + .40 * way[0], end[1] + .40 * way[1])]
    return join((shape, (0, 0, 0), 1, straight), (slab(head, .20, paint, 1.2), (0, 0, 0), 1, straight))


def collect():
    return join((models_waste.sack(), (0, 0, .1), 1, straight), (models_people.tongs(), (-.12, .48, -.25), 1.3, upright(.5)))


def sprout():
    shape = Shape()
    shape.loft((0, 0, 0), ((0, .40, .38), (.05, .37, .35), (.13, .24, .22), (.18, .05, .05)), "bark", sides=24, rough=.10, seed=3, tone=1.2)
    shape.bar((0, .12, 0), (.02, .55, 0), .022, "olive", 10, 1.2)
    for side, high in ((-1, .50), (1, .58)):
        leaf = [(0, high, 0), (side * .14, high + .20, .07), (side * .36, high + .28, .03), (side * .30, high + .08, .06)]
        shape.face(leaf if side < 0 else leaf[::-1], "olive", 1.35)
    return shape


def mallet():
    """A hammer with a larger head than that of the inhabitants, to be known when it is small."""
    shape = Shape().bar((0, -.55, 0), (0, .45, 0), .055, "wood", 14, 1.2)
    shape.box((0, .45, 0), (.30, .22, .22), "tin", tone=1.1)
    shape.box((-.24, .45, 0), (.22, .27, .27), "tin", tone=1.2)
    return shape.box((.27, .45, 0), (.30, .13, .15), "tin", (0, 0, .1), .95)


def saw():
    teeth = [(.12 + .05 * (n % 2), -.30 + .06 * n) for n in range(15)]
    blade = slab([(-.13, .56), (-.05, -.32), *teeth, (.0, .58)], .03, "tin", 1.3)
    return join((blade, (0, 0, 0), 1, straight), (slab(((-.10, -.62), (.14, -.62), (.17, -.28), (-.08, -.28)), .12, "can", 1.2), (0, 0, 0), 1, straight))


def hung(shape):
    return join((shape, (0, 0, 0), 1, upright(-.6)))


def rake():
    """Shorter than that of the inhabitants, as the spade, to be known when they are small."""
    shape = Shape().bar((0, -.75, 0), (0, .45, 0), .045, "wood", 12, 1.2)
    shape.box((0, .47, 0), (.85, .09, .09), "tin", tone=1.2)
    for n in range(7):
        shape.bar((-.38 + .127 * n, .47, .02), (-.38 + .127 * n, .72, .05), .028, "tin", 8, 1.2, end=.012)
    return join((shape, (0, 0, 0), 1, rolled(-.6)))


def spade():
    shape = Shape().bar((0, -.70, 0), (0, .20, 0), .045, "wood", 12, 1.2)
    shape.bar((-.16, -.72, 0), (.16, -.72, 0), .045, "wood", 12, 1.2)
    blade = slab(((-.22, .15), (.22, .15), (.21, .52), (0, .72), (-.21, .52)), .05, "tin", 1.3)
    return join((shape, (0, 0, 0), 1, rolled(2.5)), (blade, (0, 0, 0), 1, rolled(2.5)))


def pickaxe():
    shape = Shape().bar((0, -.72, 0), (0, .55, 0), .05, "wood", 12, 1.2)
    shape.box((0, .48, 0), (.18, .20, .16), "steel", tone=1.1)
    for side in (-1, 1):
        shape.bar((side * .06, .50, 0), (side * .42, .42, 0), .065, "steel", 10, 1.2, end=.05)
        shape.bar((side * .42, .42, 0), (side * .68, .24, 0), .05, "steel", 10, 1.2, end=.01)
    return join((shape, (0, 0, 0), 1, rolled(-.5)))


def tools():
    return join((mallet(), (0, 0, .14), 1, rolled(.75)), (saw(), (0, 0, -.10), 1.05, rolled(-.75)))


def elbow():
    """Two pipes and their bend."""
    shape = Shape().bar((-.75, -.25, 0), (.10, -.25, 0), .13, "blue", 18, 1.2)
    shape.bar((.30, -.05, 0), (.30, .70, 0), .13, "blue", 18, 1.2)
    shape.bar((.08, -.25, 0), (.30, -.05, 0), .15, "tin", 18, 1.2)
    shape.bar((.0, -.25, 0), (.14, -.25, 0), .17, "tin", 18, 1.3)
    return shape.bar((.30, -.12, 0), (.30, .04, 0), .17, "tin", 18, 1.3)


def cross():
    bar = slab(((-.13, -.62), (.13, -.62), (.13, .62), (-.13, .62)), .2, "can", 1.2)
    return join((bar, (0, 0, 0), 1, rolled(math.pi / 4)), (bar, (0, 0, .01), 1, rolled(-math.pi / 4)))


def basin():
    shape = Shape()
    shape.turned((0, 0, 0), ((.01, -.10), (.55, -.05), (.68, .12), (.82, .22), (.98, .16), (1.15, -.02)), "carton", sides=40, tone=1.1, rough=.04)
    shape.turned((0, .03, 0), ((.01, .004), (.66, 0)), "blue", sides=40, tone=1.35)
    for n in range(9):
        a = n * 2.4
        shape.loft((.9 * math.sin(a), .20, .9 * math.cos(a)), ((-.05, .02, .02), (0, .07, .06), (.05, .02, .02)), "stone", sides=8, tone=1.2, rough=.2, seed=n)
    return shape


def boards():
    shape = Shape()
    for n, (x, y, turn) in enumerate(((-.17, 0, .03), (.10, 0, -.02), (.36, 0, .01), (-.04, .08, .12), (.24, .08, .06), (.09, .16, -.10))):
        shape.box((x, y, 0), (.24, .06, 1.5), "wood", (turn, 0, 0), 1.05 + .06 * (n % 3))
    return shape


def flag():
    """A flag on its pole, planted in a little mound."""
    shape = Shape()
    shape.bar((.42, -.55, 0), (.42, .68, 0), .045, "wood", 12, 1.2)
    shape.turned((.42, -.62, 0), ((.34, 0), (.27, .08), (.12, .16), (.01, .18)), "olive", sides=20, tone=1.2)
    shape.sheet(lambda u, v: (.40 - 1.02 * u, .64 - .56 * v - .05 * math.sin(5 * u), .10 * math.sin(6 * u)), 24, 8, "can", 1.3)
    return shape


def book():
    """An open book."""
    shape = Shape()
    shape.box((0, -.05, -.05), (1.36, .98, .05), "leather", tone=1.35)
    for side in (-1, 1):
        shape.sheet(lambda u, v, side=side: (side * (.02 + .60 * (u if side > 0 else 1 - u)), -.47 + .86 * v, .03 + .13 * math.sin(math.pi * min(1., .12 + .88 * (u if side > 0 else 1 - u)))), 14, 2, "shirt", 1.35)
        for n in range(5):
            shape.box((side * .32, .26 - .13 * n, .172), (.38 - .10 * (n == 4), .028, .01), "soot")
    return shape.box((.44, -.36, .13), (.09, .46, .02), "can", tone=1.2)


def raised():
    """An arrow upwards over a course of bricks."""
    shape = slab(((-.17, -.22), (.17, -.22), (.17, .18), (.42, .18), (0, .66), (-.42, .18), (-.17, .18)), .22, "olive", 1.35)
    for x in (-.34, .34):
        shape.box((x, -.40, 0), (.62, .20, .24), "wood", tone=1.15)
    return shape


def patch():
    """A corner of a raised bed, with one of each vegetable."""
    shape = Shape().box((0, .02, 0), (1.5, .30, 1.0), "soil", tone=1.2)
    for z in (-.53, .53):
        shape.box((0, .04, z), (1.62, .40, .07), "wood", tone=1.1)
    for x in (-.78, .78):
        shape.box((x, .04, 0), (.07, .40, 1.0), "wood")
    plants = ((models_garden.cabbage, -.45, .22, 1.5), (models_garden.cabbage, .12, .24, 1.4), (models_garden.carrots, .55, .2, 1.4), (models_garden.beans, -.5, -.3, .95), (models_garden.beans, .0, -.3, 1.), (models_garden.beans, .5, -.3, .95))
    return join((shape, (0, 0, 0), 1, straight), *((make(), (x, .16, z), scale, straight) for make, x, z, scale in plants))


def road():
    """A gravelled road between two white stakes, which goes away."""
    shape = Shape().box((0, 0, 0), (1.5, .10, 1.5), "olive", tone=1.15)
    shape.sheet(lambda u, v: ((.36 - .10 * v) * (2 * u - 1) + .22 * math.sin(3 * v) - .1, .062, .74 - 1.48 * v), 8, 16, "gravel", 1.2)
    for x, z in ((-.52, .45), (.55, .35), (-.30, -.45), (.60, -.5)):
        shape.box((x, .28, z), (.09, .50, .09), "shirt", tone=1.3)
        shape.box((x, .44, z), (.095, .09, .095), "can", tone=1.2)
    return shape


def stained():
    """A piece of ground with its stain of oil and its flag."""
    shape = Shape().box((0, 0, 0), (1.4, .16, 1.2), "gravel", tone=.95)
    shape.turned((.05, .078, .05), ((.44, 0), (.42, .02), (.01, .025)), "oil", sides=22, rough=.18)
    return join((shape, (0, 0, 0), 1, straight), (models_market.flag_bad(), (-.35, .1, -.25), 1.1, straight))


def meals():
    """A pot of soup and its ladle."""
    shape = Shape()
    shape.turned((0, 0, 0), ((.30, 0), (.40, .06), (.42, .34), (.45, .36), (.41, .37), (.38, .30)), "steel", sides=32, tone=.95)
    shape.turned((0, .30, 0), ((.385, 0), (.01, .012)), "carrot", sides=28, tone=1.1)
    for n in range(8):
        shape.loft((.22 * math.sin(n * 2.4) * (.5 + n % 2 * .7), .30, .22 * math.cos(n * 2.4) * (.5 + n % 2 * .7)), ((0, .05, .05), (.035, .03, .03)), "cabbage" if n % 2 else "butter", sides=9, tone=1.2)
    for side in (-1, 1):
        shape.bar((side * .42, .27, -.09), (side * .55, .27, 0), .022, "soot", 8)
        shape.bar((side * .55, .27, 0), (side * .42, .27, .09), .022, "soot", 8)
    return shape.bar((.12, .30, -.05), (.42, .74, -.22), .020, "wood", 9, 1.2)


def clipboard():
    """A list on its board, the first line ticked."""
    shape = Shape().box((0, 0, 0), (1.0, 1.36, .07), "wood", tone=1.1)
    shape.box((0, -.05, .05), (.84, 1.14, .02), "shirt", tone=1.35)
    shape.box((0, .62, .07), (.44, .16, .10), "tin", tone=1.1)
    for n in range(4):
        shape.box((.12, .32 - .24 * n, .066), (.48, .07, .01), "soot" if n else "can", tone=1.2)
        shape.box((-.28, .32 - .24 * n, .066), (.13, .13, .012), "olive" if n else "can", tone=1.25)
    return shape


def arrow(up):
    head = [(0, .60), (-.52, .02), (-.20, .02), (-.20, -.52), (.20, -.52), (.20, .02), (.52, .02)]
    return slab(head if up else [(-x, -y) for x, y in head], .22, "olive" if up else "sky", 1.3)


def album():
    """Two photographs, a green one over a grey one."""
    shape = Shape()
    for x, y, turn, sky, ground, deep in ((-.20, .14, .16, "stone", "carton", 0), (.18, -.12, -.12, "sky", "olive", .06)):
        back = Shape().box((0, 0, 0), (1.02, .84, .03), "shirt", tone=1.35)
        back.box((0, .12, .02), (.88, .46, .012), sky, tone=1.3)
        back.box((0, -.17, .022), (.88, .20, .012), ground, tone=1.15)
        shape = join((shape, (0, 0, 0), 1, straight), (back, (x, y, deep), 1, rolled(turn)))
    return shape


def pool():
    """A round pool with its boulders and its reeds, under a spring."""
    shape = Shape().turned((0, 0, 0), ((.01, -.02), (.98, -.02), (1.02, .06), (1.12, .10), (1.25, -.05)), "olive", sides=40, tone=1.1, rough=.03)
    shape.turned((0, .055, 0), ((.98, 0), (.01, .004)), "blue", sides=40, tone=1.35)
    for n in range(7):
        a, size = 2.2 + n * .42, .20 + .07 * (n * 5 % 3)
        shape.loft((1.06 * math.sin(a), 0, 1.06 * math.cos(a)), ((0, size, .9 * size), (.8 * size, .9 * size, .8 * size), (1.4 * size, .3 * size, .3 * size)), "stone", sides=10, tone=1.2, rough=.15, seed=n)
    for n in range(16):
        a, high = -1.2 + .11 * n, .45 + .3 * (n * 7 % 5) / 5
        shape.bar((.95 * math.sin(a), 0, .95 * math.cos(a)), (1.05 * math.sin(a), high, 1.05 * math.cos(a)), .022, "leaf" if n % 2 else "olive", 5, 1.25, end=.006)
    return shape


def horn(on):
    """A loudspeaker, with its waves or a cross."""
    shape = Shape().box((-.42, 0, 0), (.26, .36, .30), "wood", tone=1.2)
    shape.loft((-.30, 0, 0), ((0, .16, .16), (.42, .46, .40), (.46, .46, .40)), "yellow_paint", (0, 0, -math.pi / 2), 24, 1.25)
    if on:
        for n in range(2):
            points = [((.34 + .20 * n) * math.cos(a) + .08, (.34 + .20 * n) * math.sin(a), 0) for a in (-.75 + .25 * k for k in range(7))]
            for a, b in zip(points, points[1:]):
                shape.bar(a, b, .045, "sky", 9, 1.3)
        return shape
    return join((shape, (0, 0, 0), 1, straight), (cross(), (.48, 0, 0), .45, straight))


def kit():
    """An open tool box with a gear and a spanner."""
    shape = Shape().box((0, 0, 0), (1.3, .46, .70), "can", tone=1.15)
    shape.box((0, .235, 0), (1.18, .03, .58), "soot")
    shape.bar((-.45, .24, -.28), (-.45, .62, -.10), .035, "steel", 8)
    shape.bar((.45, .24, -.28), (.45, .62, -.10), .035, "steel", 8)
    shape.bar((-.45, .62, -.10), (.45, .62, -.10), .045, "wood", 10, 1.2)
    shape.turned((-.28, .40, .05), ((.08, -.05), (.24, -.05), (.24, .05), (.08, .05)), "tin", (0, math.pi / 2, 0), 20, tone=1.25, ends=False)
    for n in range(8):
        a = n * math.tau / 8
        shape.box((-.28 + .27 * math.cos(a), .40 + .27 * math.sin(a), .05), (.09, .09, .10), "tin", (0, 0, a), 1.2)
    return shape.bar((.10, .24, .12), (.42, .74, .12), .05, "steel", 8, 1.2)


def lens():
    """A magnifying glass."""
    shape = Shape().turned((-.12, .18, 0), ((.42, -.05), (.50, -.05), (.50, .05), (.42, .05)), "steel", (0, math.pi / 2, 0), 32, tone=1.2, ends=False)
    shape.turned((-.12, .18, -.02), ((.42, 0), (.01, .012)), "sky", (0, math.pi / 2, 0), 32, tone=1.35)
    return shape.bar((.22, -.18, 0), (.66, -.64, 0), .085, "wood", 14, 1.2)


def letter():
    """Two old sheets, one with a wax seal."""
    shape = Shape()
    for x, y, turn, deep in ((-.12, .08, .22, 0), (.10, -.05, -.10, .05)):
        sheet = Shape().box((0, 0, 0), (.86, 1.16, .02), "butter" if deep else "shirt", tone=1.1)
        for n in range(6):
            sheet.box((-.05 * (n % 2), .40 - .14 * n, .014), (.62 - .10 * (n % 2), .035, .006), "leather")
        shape = join((shape, (0, 0, 0), 1, straight), (sheet, (x, y, deep), 1, rolled(turn)))
    return shape.turned((.30, -.46, .075), ((.12, 0), (.11, .03), (.01, .035)), "can", (0, math.pi / 2, 0), 18, tone=1.2)


def mound():
    shape = Shape().turned((0, 0, 0), ((1.05, 0), (.72, .28), (.38, .55), (.12, .66), (.01, .68)), "carton", sides=30, tone=1.05, rough=.06)
    for n in range(24):
        a, away, size = n * 2.4, .22 + .75 * (n / 24), .07 + .05 * (n % 3)
        shape.loft((away * math.sin(a), .64 * (1 - away / 1.05) + .02, away * math.cos(a)), ((0, size, size), (size, .9 * size, .9 * size), (1.5 * size, .3 * size, .3 * size)), "stone", sides=8, tone=1.1, rough=.2, seed=n)
    return join((shape, (0, 0, 0), 1, straight), (arrow(True), (0, 1.15, 0), .55, straight))


def loader():
    parts = [(yard.loader_body(), (0, 0, 0), 1, straight), (yard.loader_arms(), (0, *yard.ARM), 1, straight), (yard.loader_scoop(), (0, yard.ARM[0] + yard.SCOOP[0], yard.ARM[1] + yard.SCOOP[1]), 1, straight)]
    parts += [(yard.loader_wheel(), (x, yard.WHEEL, z), 1, straight) for x in (-yard.SIDE, yard.SIDE) for z in yard.AXLES]
    return join(*parts)


def question():
    """A question mark on a round plate."""
    shape = Shape().turned((0, 0, -.06), ((.01, -.05), (.80, -.05), (.84, 0), (.80, .05), (.01, .05)), "sky", (0, math.pi / 2, 0), 40, tone=1.05)
    points = [(-.27 * math.cos(a), .20 + .27 * math.sin(a), .06) for a in (math.pi * (.95 - .155 * k) for k in range(10))] + [(.0, -.10, .06), (0, -.24, .06)]
    for a, b in zip(points, points[1:]):
        shape.bar(a, b, .075, "shirt", 12, 1.35)
    return shape.loft((0, -.47, .06), ((-.085, .02, .02), (-.05, .075, .075), (0, .095, .095), (.05, .075, .075), (.085, .02, .02)), "shirt", sides=16, tone=1.35)


def battery():
    """A battery with its two poles and a flash."""
    shape = Shape().box((0, 0, 0), (1.2, .86, .52), "green_paint", tone=1.2)
    shape.box((0, .45, 0), (1.26, .08, .58), "soot", tone=1.3)
    for x, paint in ((-.36, "can"), (.36, "tin")):
        shape.turned((x, .48, 0), ((.11, 0), (.11, .13), (.07, .16)), paint, sides=16, tone=1.2)
    flash = slab(((.10, .36), (-.24, -.06), (-.02, -.06), (-.12, -.38), (.24, .08), (.02, .08)), .06, "yellow", 1.4)
    return join((shape, (0, 0, 0), 1, straight), (flash, (0, -.02, .29), 1, straight))


def hurdle():
    """A piece of fence with a bundle of hay."""
    shape = Shape()
    for x in (-.62, 0, .62):
        shape.bar((x, -.5, 0), (x, .58, 0), .075, "bark", 12, 1.3)
    for y in (-.22, .10, .40):
        shape.box((0, y, .08), (1.6, .13, .06), "wood", (0, 0, .02), 1.2)
    return join((shape, (0, 0, 0), 1, straight), (models_pen.hay(), (.30, -.55, .45), 1.1, straight))


def acorns():
    """A basket of acorns."""
    shape = Shape().turned((0, 0, 0), ((.40, 0), (.56, .10), (.62, .42), (.66, .46), (.60, .48), (.55, .36)), "straw", sides=32, tone=.95)
    for n in range(26):
        a = n * math.tau / 26
        shape.bar((.43 * math.sin(a), .02, .43 * math.cos(a)), (.64 * math.sin(a), .44, .64 * math.cos(a)), .022, "wood", 6, 1.1)
    for n in range(17):
        a, away = n * 2.4, .46 * math.sqrt(n / 17)
        x, z, y = away * math.sin(a), away * math.cos(a), .48 - .25 * away
        shape.loft((x, y, z), ((-.10, .02, .02), (-.05, .075, .075), (.06, .08, .08), (.09, .03, .03)), "carton", (n, .5, .3), 12, 1.1)
        shape.loft((x, y, z), ((.05, .095, .095), (.10, .08, .08), (.13, .02, .02)), "bark", (n, .5, .3), 12, 1.25)
    points = [(.62 * math.cos(math.pi * k / 14), .44 + .52 * math.sin(math.pi * k / 14), 0) for k in range(15)]
    for a, b in zip(points, points[1:]):
        shape.bar(a, b, .035, "wood", 9, 1.2)
    return shape


def crag():
    """Bare rocks with a blue flag."""
    shape = Shape()
    for x, z, wide, high, seed in ((-.35, 0, .42, .75, 3), (.25, .15, .48, .50, 5), (.05, -.30, .50, 1.05, 8), (.62, -.15, .28, .38, 9)):
        shape.loft((x, 0, z), ((0, wide, .9 * wide), (.5 * high, .8 * wide, .75 * wide), (.9 * high, .5 * wide, .45 * wide), (high, .2 * wide, .2 * wide)), "stone", (seed, 0, 0), 9, 1.2, .8, .16, seed=seed)
    shape.bar((.05, .95, -.30), (.05, 1.75, -.30), .03, "steel", 8, 1.2)
    return shape.sheet(lambda u, v: (.08 + .55 * u, 1.72 - .36 * v - .04 * u, -.30 + .05 * math.sin(6 * u)), 12, 5, "sky", 1.35)


def tray():
    """A tray of young plants, and a flower pot."""
    shape = Shape().box((0, .10, 0), (1.5, .26, .9), "wood", tone=1.1)
    shape.box((0, .225, 0), (1.38, .03, .78), "soil", tone=1.2)
    return join((shape, (0, 0, 0), 1, straight), *((sprout(), (x, .14, z), .62, straight) for x in (-.48, 0, .48) for z in (-.2, .2)))


def bank():
    """A steep bank held by two rows of bundles."""
    shape = Shape()
    shape.sheet(lambda u, v: (1.5 * u - .75, .06 + .85 * (3 * v * v - 2 * v ** 3), .6 - 1.3 * v), 8, 16, "mud", 1.15)
    shape.sheet(lambda u, v: (1.5 * u - .75, .915 + .01 * math.sin(20 * u), -.7 - .35 * v), 8, 4, "olive", 1.3)
    for z, y in ((.15, .30), (-.28, .70)):
        for n in range(5):
            shape.bar((-.74, y + .05 * (n // 2), z + .05 * (n % 2)), (.74, y + .05 * (n // 2) + .01, z + .05 * (n % 2)), .035, "bark" if n % 2 else "wood", 8, 1.2)
        for x in (-.5, 0, .5):
            shape.bar((x, y - .15, z + .12), (x, y + .26, z + .12), .035, "old_wood", 8, 1.3)
    return shape


def tapis():
    """A piece of conveyor with what it carries."""
    return join((models_works.belt_piece(), (0, 0, 0), .5, straight), (models_waste.sheets(), (0, .50, -.55), .42, straight), (models_waste.planks(), (0, .50, .2), .40, straight), (models_yard.gravel(), (0, .50, .75), .6, straight))


def landfill():
    """A mountain of waste."""
    shape = Shape().loft((0, 0, 0), ((0, .95, .75), (.35, .74, .58), (.75, .40, .32), (1.0, .10, .08)), "mud", sides=18, rough=.10, seed=6, tone=.9)
    return join((shape, (0, 0, 0), 1, straight), *((make(), at, size, straight) for make, at, size in ((models_waste.sack, (-.45, .30, .42), .55), (models_waste.cartons, (.35, .26, .46), .5), (models_waste.sack, (.10, .62, .28), .5), (models_landfill.junk, (-.05, .05, .68), .42), (models_waste.sheets, (.55, .55, .1), .3))))


def ditch():
    """A ditch lined with gravel, and the black thread which runs in it."""
    shape = Shape().sheet(lambda u, v: (1.5 * u - .75, .42 - .40 * math.exp(-((u - .5) / .17) ** 2) + .02 * math.sin(9 * v), .8 - 1.6 * v), 20, 12, "mud", 1.2)
    shape.sheet(lambda u, v: (.44 * u - .22 + .06 * math.sin(5 * v), .09 + .06 * (2 * u - 1) ** 2, .8 - 1.6 * v), 8, 14, "gravel", 1.1)
    return shape.sheet(lambda u, v: (.16 * u - .08 + .06 * math.sin(5 * v), .135, .8 - 1.6 * v), 4, 14, "oil", 1.)


def sluice_button():
    """An old gate, and the water which runs under it."""
    shape = Shape().sheet(lambda u, v: (1.5 * u - .75, .10 + .02 * math.sin(14 * u + 9 * v), .9 - 1.4 * v), 16, 14, "sky", 1.3)
    return join((shape, (0, 0, 0), 1, straight), (models_vale.sluice(), (0, .05, 0), .72, straight))


def ploughed():
    """A corner of a field: ridges, and a row of young cereal."""
    shape = Shape().sheet(lambda u, v: (1.5 * u - .75, .12 + .055 * math.cos(math.tau * 4 * v), .75 - 1.5 * v), 8, 40, "soil", 1.35)
    return join((shape, (0, 0, 0), 1, straight), *((models_vale.cereal_young(), (x, .14, z), 1.25, straight) for x in (-.5, -.17, .17, .5) for z in (-.38, 0, .38)))


def mill_button():
    x, y, z = models_vale.AXLE
    return join((models_vale.mill(), (0, 0, 0), 1, straight), (models_vale.mill_wheel(), (x, y, z), 1, straight))


# the meshes of the animals, by the name of their button
ANIMALS = {"animals": "rabbit", "rabbits": "rabbit", "birds": "thrush", "deer": "deer", "fish": "trout", **{name: name for name in ("jay", "stag", "hare", "kingfisher", "coypu", "weaver", "warthog", "gazelle", "hoopoe", "goat", "horse", "marmot", "stork")}}
HEADS = "deer", "stag", "gazelle", "goat", "horse"
def zone_button():
    """A corner of a closed zone: two posts, a cord and a flag."""
    shape = Shape().sheet(lambda u, v: (1.7 * u - .85, .05 + .02 * math.sin(9 * u + 5 * v), .8 - 1.6 * v), 12, 12, "mud", 1.25)
    return join((shape, (0, 0, 0), 1, straight), (models_scars.zone_mapped(), (-.62, .05, .15), .34, straight), (models_scars.zone_mapped(), (.62, .05, .15), .34, lambda p: (p[2], p[1], -p[0])))


def trail_button():
    """A bench beside a path of gravel."""
    shape = Shape().sheet(lambda u, v: (1.7 * u - .85, .05 + .02 * math.sin(9 * u + 5 * v), .8 - 1.6 * v), 12, 12, "olive", 1.2)
    shape.sheet(lambda u, v: (.55 * u - .1 + .22 * math.sin(3 * v), .09, .8 - 1.6 * v), 6, 14, "gravel", 1.25)
    return join((shape, (0, 0, 0), 1, straight), (models_scars.bench(), (-.42, .05, .0), .46, lambda p: (p[2], p[1], -p[0])))


PAINT = {"zones": zone_button, "trail": trail_button, "washer": models_scars.washer, "grain": models_vale.grain, "flour": models_vale.flour, "bread": models_vale.bread, "mill": mill_button, "bakery": models_vale.bakery, "field": ploughed, "seed_bank": models_vale.seed_bank,
         "river": sluice_button, "stands": models_vale.cereal_gold, "lentils": models_vale.lentils, "pickaxe": pickaxe, "compost": models_landfill.compost, "composter": models_landfill.composter, "vault": models_landfill.vault, "lookout": models_landfill.lookout, "mountain": landfill, "ditches": ditch, "battery": models_works.battery, "wheel": models_works.wheel, "belt": tapis, "nursery": tray, "slopes": bank, "reserve": crag, "valve": lambda: models_yard.valve(math.pi / 3), "gather": acorns, "energy": battery, "solar": models_energy.solar, "pen": hurdle, "commands": question, "kit": kit, "search": lens, "papers": letter, "mound": mound, "garage": yard.garage, "loader": loader, "tank": yard.big_tank, "sound": lambda: horn(True), "sound_off": lambda: horn(False), "lake": pool, "filter_bed": models_lake.filter_bed, "priorities": clipboard, "up": lambda: arrow(True), "down": lambda: arrow(False), "journal": album, "market": models_market.market, "road": road, "soil": stained, "soiled_earth": models_market.soiled_earth, "meals": meals, "garden": patch, "vegetables": models_garden.vegetables, "pause": pause, "play": play, "speed": speed, "day": day, "quality": quality, "view_above": boot, "view_eyes": eye, "view_behind": back, "view_fly": bird,
         "who": lambda: person(VISITOR), "menu": planks, "collect": collect, "plant": sprout, "build": tools, "craft_shop": models_yard.craft_shop,
         "take_apart": lambda: join((mallet(), (0, 0, 0), 1, rolled(.6))), "give_up": cross, "turn_place": lambda: arrow_round("sky", .72),
         "storage": models_yard.storage, "sorting": models_yard.sorting, "basin": basin, "board": boards, "wheelbarrow": models_yard.wheelbarrow,
         "scrap_wood": models_waste.planks, "scrap_metal": models_waste.iron, "scrap_rubber": models_yard.tyres, "mixed_waste": models_waste.sack,
         "organic_waste": models_yard.organic, "scrap_glass": models_yard.glass_crate, "scrap_plastic": models_yard.plastic, "inert_residue": models_yard.residue,
         "tongs": lambda: hung(models_people.tongs()), "rake": rake, "hammer": lambda: join((mallet(), (0, 0, 0), 1, rolled(-.6))),
         "saw": lambda: join((saw(), (0, 0, 0), 1, rolled(-.6))), "spade": spade, "store": models_camp.depot, "pipe": elbow, "sand": models_yard.sand, "charcoal": models_yard.charcoal, "filter": models_camp.filter_drum, "rain_sheet": models_water.rain_sheet, "water_tower": models_water.water_tower, "missions": flag, "shelter": models_yard.shelter, "knowledge": book, "improve": raised,
         "pump": lambda: join((models_yard.pump(), (0, 0, 0), 1, straight), (models_yard.pump_handle(), (0, models_yard.PIVOT, 0), 1, straight)), "gravel": models_yard.gravel,
         "bucket": lambda: models_people.bucket(True), **{f"person{n}": lambda n=n: person(n) for n in range(MOST)}}
TREES = "birch", "bush", "pine", "spruce", "oak", *(name for climate in CLIMATES.values() for name in climate.values())
# where the eye is, from the front: turn and height in degrees
VIEWS = {**dict.fromkeys(("pause", "play", "speed", "day", "quality", "menu", "turn_place", "give_up", "build", "take_apart", "knowledge", "improve", "priorities", "up", "down", "journal", "sound", "sound_off", "search", "papers", "commands"), (-14, 10)),
         **dict.fromkeys(("view_behind", "who", *(f"person{n}" for n in range(MOST)), "view_eyes"), (-18, 4)), **dict.fromkeys(TREES, (-20, 8)), **dict.fromkeys(("stag", "gazelle", "goat", "horse"), (-42, 16)), **dict.fromkeys(("jay", "kingfisher", "weaver", "hoopoe", "hare", "coypu", "warthog", "marmot", "stork"), (52, 14)),
         "pump": (-62, 14), "view_above": (-60, 14), "view_fly": (-35, 28), "basin": (-20, 40), "road": (-14, 38), "soil": (-24, 40), "meals": (-20, 32), "animals": (-42, 16), "fish": (14, 12), "mound": (-10, 18), "loader": (-52, 16), "lake": (-20, 36), "board": (-40, 32), "bucket": (-20, 32), "wheelbarrow": (-50, 22)}


def model(ui, name):
    """(mesh, colour, middle, radius)"""
    if name not in meshes:
        if name in ANIMALS:
            *_, (vertices, indices) = unpacked(ANIMALS[name], 0)
            handle, color = ui.mesh_upload(vertices, indices), coloured(0.)
        elif name in TREES:
            for made in GROWERS[name](0, 1):
                if made:
                    vertices, indices = made
            handle, color = ui.mesh_upload(vertices, indices), PLANT
        else:
            vertices, color = PAINT[name]().vertices, THING
            handle = ui.mesh_upload(vertices)
        axes = [vertices[n::8] for n in range(3)]
        if name.startswith(("person", "who", "view_behind")):       # only the bust
            axes[1] = [v for v in axes[1] if v > .28]
        if name in HEADS:           # only the head
            kept = [n for n, (y, z) in enumerate(zip(axes[1], axes[2])) if z > .28 and y > .62 or y > .98]
            axes = [[axis[n] for n in kept] for axis in axes]
        low, high = [min(axis) for axis in axes], [max(axis) for axis in axes]
        middle = [(a + b) / 2 for a, b in zip(low, high)]
        meshes[name] = handle, color, middle, max(high[1] - low[1], math.hypot(high[0] - low[0], .6 * (high[2] - low[2])) * .92) / 2
        if name in ANIMALS and name not in HEADS:        # seen from its side: it is as wide as it is long
            meshes[name] = handle, color, middle, max(high[1] - low[1], .84 * (high[2] - low[2]) + .5 * (high[0] - low[0])) / 2
    return meshes[name]


def draw(ui):
    global seen, white
    seen += 1
    white = white or ui.key("m")
    if seen < 120:
        game.draw(ui)
        return
    background = "#FFFFFF" if white else "#000000"
    for n, name in enumerate(ICONS[PAINTED:]):
        handle, color, middle, radius = model(ui, name)
        turn, tilt = (math.radians(a) for a in VIEWS.get(name, (-32, 24)))
        away = 1.2 * radius / math.tan(math.radians(9))
        eye = [middle[0] + away * math.sin(turn) * math.cos(tilt), middle[1] + away * math.sin(tilt), middle[2] + away * math.cos(turn) * math.cos(tilt)]
        ui.scene3d([{"mesh": handle, "color": color, "params": parameters(ANIMALS[name]) if name in ANIMALS else (1, 0, 0, 0)}], eye=eye, target=middle, fov=18, near=.1, far=400, width=WIDE / (1 - n % COLUMNS * (WIDE + .006)), height=59,
                   background=background, shader=game.renderer.shader, images=(NOISE, NOISE, COATS), vertex=WIND, samples=8)
        if n % COLUMNS < COLUMNS - 1 and n < len(ICONS) - PAINTED - 1:
            ui.same_line()
    ui.capture_keys(keys=["m"])
