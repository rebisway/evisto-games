"""Models of the plants of the other climates, made as those of models_nature.py and about as large, for the shade and the room they take to stay true."""
import math
from random import Random

from .models_nature import (ACACIA, BARK, BLUE, BUSH, CYPRESS, GOLD, GRASS, LARCH, LEAVES, OAK, ORANGE, PALE_BARK, PINE, PINK, POPPY, PURPLE, RED_BARK, SILVER, STRAW, WHITE, WILLOW, YELLOW, Foliage, anywhere,
                            around, cross, daisy, flowers, grass, leafy, plus, spike, spread, unit)

SIDES = 9, 6, 5, 4, 3       # of a trunk, by fineness


def limbs(made, rng, fork, ends, radius, matter, fine, sag=0.):
    """Branches from a fork to the ends of the crown."""
    if fine > 2:
        return
    for end in ends:
        half = tuple((p + q) / 2 + rng.uniform(-.18, .18) for p, q in zip(fork, end))
        made.branch((fork, (half[0], half[1] + sag, half[2]), end), (radius, .6 * radius, .2 * radius), matter, max(3, SIDES[fine] - 3))


def blossom(made, rng, puffs, count, size, matter, fine):
    """Flowers over a crown."""
    share, bigger = LEAVES[fine]
    for n in range(max(10, int(count * share))):
        x, y, z, radius = rng.choice(puffs)
        out = anywhere(rng)
        at = x + 1.05 * radius * out[0], y + .9 * radius * out[1], z + 1.05 * radius * out[2]
        u = unit(cross(out, (.1, 1., .2)))
        small = size * bigger * rng.uniform(.7, 1.2)
        made.leaf(at, tuple(small * w for w in u), tuple(.8 * small * w for w in cross(out, u)), out, matter, rng.random(), .55 + .4 * max(0., out[1]))
        if n % 200 == 0:
            yield None


# --- mediterranean

def olive(look, fine):
    """A hollow twisted trunk, a silver crown."""
    made, rng = Foliage(), Random(211 + look)
    turn = rng.uniform(0, math.tau)
    for k in range(3):              # the trunk is several ones grown together
        a = turn + k * 2.1
        made.branch([(.20 * (1.25 - .2 * n) * math.cos(a + .75 * n), -.3 + .55 * n, .20 * (1.25 - .2 * n) * math.sin(a + .75 * n)) for n in range(5)], (.34, .25, .20, .19, .17), BARK, SIDES[fine])
    fork, puffs = (0., 1.75, 0.), []
    for n in range(20):
        a, out = n * 2.4, 2.9 * math.sqrt((n + .6) / 20)
        puffs.append((out * math.cos(a), 5.6 - .30 * out - 1.5 * rng.random() ** 2 * (out > 1.2) + .35 * math.sin(3 * n), out * math.sin(a), rng.uniform(.75, 1.12)))
    limbs(made, rng, fork, [p[:3] for p in puffs[::2]], .15, BARK, fine, .3)
    yield from leafy(made, rng, puffs, 36000, .075, SILVER, fine, thin=(.24, .30, .38, .5, .55)[fine])
    yield made.done()


def almond(look, fine):
    """A slender tree, in flower."""
    made, rng = Foliage(), Random(223 + look)
    lean = rng.uniform(-.08, .08)
    made.branch(((0., -.3, 0.), (.06, 1.2, 0.), (lean * 4, 3.0, .08)), (.20, .15, .12), BARK, SIDES[fine])
    fork, puffs = (lean * 4, 3., .08), []
    for n in range(22):
        a, up = n * 2.4, n / 21
        out = 2.1 * math.sin(math.pi * (.16 + .74 * up)) * rng.uniform(.6, 1.05)
        puffs.append((out * math.cos(a), 3.5 + 5.4 * up, out * math.sin(a), rng.uniform(.5, .78)))
    limbs(made, rng, fork, [p[:3] for p in puffs[::2]], .085, BARK, fine, .25)
    yield from leafy(made, rng, puffs, 15000, .062, BUSH, fine, thin=.34)
    yield from blossom(made, rng, puffs, 7500, .042, WHITE, fine)
    yield from blossom(made, rng, puffs, 2600, .040, PINK, fine)
    yield made.done()


def parasol(look, fine, seed, matter, bark, count, size, needles, flat, tall, fork_at):
    """A bare trunk which opens into a flat crown: the umbrella pine and the acacia."""
    made, rng = Foliage(), Random(seed + look)
    bend = rng.uniform(-.5, .5), rng.uniform(-.4, .4)
    trunk = [(bend[0] * math.sin(1.5 * t), -.3 + (fork_at + .3) * t, bend[1] * math.sin(1.3 * t)) for t in (0, .3, .65, 1.)]
    made.branch(trunk, (.30, .22, .19, .16), bark, SIDES[fine])
    fork, puffs = trunk[-1], []
    for n in range(26):
        a, out = n * 2.4, 3.0 * math.sqrt((n + .5) / 26)
        puffs.append((fork[0] + out * math.cos(a), tall - flat * out * out / 9 + .12 * math.sin(5 * n), fork[2] + out * math.sin(a), rng.uniform(.55, .78)))
    limbs(made, rng, fork, [(p[0] * .94, p[1] - .25, p[2] * .94) for p in puffs[3::2]], .11, bark, fine, .25)
    flatter = [(x, y / .55, z, r) for x, y, z, r in puffs]         # leafy() fills balls: they are pressed flat afterwards
    first = len(made.vertices)
    yield from leafy(made, rng, flatter, count, size, matter, fine, thin=(.12, .22, .34, .46, .55)[fine] if needles else .5, needles=needles)
    for n in range(first + 1, len(made.vertices), 8):
        made.vertices[n] *= .55
    yield made.done()


def umbrella_pine(look, fine):
    return parasol(look, fine, 229, PINE, RED_BARK, 42000, .11, True, 1.3, 9.2, 7.0)


def cypress(look, fine):
    """A dark column."""
    made, rng, puffs = Foliage(), Random(233 + look), []
    made.branch(((0., -.3, 0.), (0., 1., 0.), (0., 9., 0.)), (.17, .13, .02), BARK, SIDES[fine])
    for n in range(40):
        t = (n + .5) / 40
        wide = .74 * math.sin(math.pi * min(1., .16 + .84 * t)) ** .7 * (1 - .35 * t)
        a = n * 2.4
        puffs.append((.35 * wide * math.cos(a), .5 + 10.1 * t, .35 * wide * math.sin(a), max(.16, .82 * wide)))
    yield from leafy(made, rng, puffs, 30000, .060, CYPRESS, fine, thin=.34, droop=-.9)
    yield made.done()


def shrub(look, fine, seed, count, size, matter, tall=1., petals=None, loose=.85, thin=.55):
    """A low bush of many stems, with or without flowers."""
    made, rng, puffs = Foliage(), Random(seed + look), []
    for n in range(8):
        a, out = n * 2.4, rng.uniform(.2, loose)
        end = out * math.cos(a), tall * rng.uniform(.5, 1.05) - .25 * out, out * math.sin(a)
        if fine < 2:
            made.branch(((0., -.1, 0.), end), (.028, .01), BARK, 3)
        puffs.append((*end, rng.uniform(.34, .5)))
    yield from leafy(made, rng, puffs, count, size, matter, fine, thin=thin)
    for color, many, large in petals or ():
        yield from blossom(made, rng, puffs, many, large, color, fine)
    yield made.done()


def cistus(look, fine):
    return shrub(look, fine, 239, 7000, .042, SILVER, .95, ((PINK, 150, .052), (WHITE, 80, .050)), thin=.42)


# --- savanna

def baobab(look, fine):
    """A huge bare trunk, a few thick arms, a thin crown."""
    made, rng = Foliage(), Random(241 + look)
    sides = (14, 10, 8, 6, 5)[fine]
    made.branch(((0., -.4, 0.), (0., .3, 0.), (.04, 1.6, 0.), (.02, 3.2, .05), (0., 4.3, 0.), (0., 4.7, 0.)), (1.25, 1.02, .98, .92, .62, .25), PALE_BARK, sides)
    puffs = []
    for n in range(9):
        a, out = n * math.tau / 9 + rng.uniform(-.2, .2), rng.uniform(1.7, 3.1)
        root = .5 * math.cos(a), 3.9, .5 * math.sin(a)
        elbow, end = (.62 * out * math.cos(a), 5.0 + .3 * rng.random(), .62 * out * math.sin(a)), (out * math.cos(a), rng.uniform(5.7, 7.1), out * math.sin(a))
        made.branch((root, elbow, end), (.30, .17, .06), PALE_BARK, max(4, sides - 5))
        for k in range(3):
            b = a + .55 * (k - 1)
            tip = end[0] + .75 * math.cos(b), end[1] + .25 + .2 * k, end[2] + .75 * math.sin(b)
            if fine < 3:
                made.branch((end, tip), (.06, .015), PALE_BARK, 3)
            puffs.append((*tip, rng.uniform(.42, .66)))
    yield from leafy(made, rng, puffs, 17000, .085, ACACIA, fine, thin=.42)
    yield made.done()


def acacia(look, fine):
    return parasol(look, fine, 251, ACACIA, BARK, 36000, .062, False, .55, 8.3, 4.6)


def fever_tree(look, fine):
    """A tall acacia with a pale yellow bark and light tiers."""
    made, rng = Foliage(), Random(257 + look)
    lean = rng.uniform(-.07, .07)
    trunk = [(lean * h + .14 * math.sin(h * .8 + look), h, .12 * math.sin(h * .6)) for h in (-.3, 1.4, 3., 4.8, 6.6, 8.2)]
    made.branch(trunk, (.19, .15, .13, .11, .08, .03), PALE_BARK, SIDES[fine])
    puffs = []
    for n in range(22):
        h, a = 4.4 + 5.1 * n / 21, n * 2.4
        out = (2.25 - .9 * n / 21) * rng.uniform(.5, 1.05)
        end = lean * h + out * math.cos(a), h + .28 * out, out * math.sin(a)
        if fine < 2:
            made.branch(((lean * h, h - .5, 0.), end), (.05, .012), PALE_BARK, 3)
        puffs.append((*end, rng.uniform(.45, .68)))
    yield from leafy(made, rng, puffs, 21000, .055, ACACIA, fine, thin=.42)
    yield made.done()


def palm(look, fine):
    """A ringed trunk and a head of fans."""
    made, rng = Foliage(), Random(263 + look)
    tall, lean = 7.6 + .5 * look, rng.uniform(-.5, .5)
    trunk = [(lean * (h / tall) ** 2, h, 0.) for h in (-.3, .4, .5 * tall, .7 * tall, tall)]
    made.branch(trunk, (.30, .22, .17, .21, .15), PALE_BARK, SIDES[fine])
    top = trunk[-1]
    fans, fingers = (40, 34, 28, 22, 16)[fine], (17, 13, 9, 6, 4)[fine]
    for n in range(fans):
        a, rise = n * 2.4, 1.25 - 2.1 * (n / fans) ** 1.1          # the old ones hang
        out = math.cos(a) * math.cos(rise), math.sin(rise), math.sin(a) * math.cos(rise)
        root = plus(top, out, .15)
        hub = plus(root, out, rng.uniform(.95, 1.25))
        made.blade(root, (math.cos(a), 0., math.sin(a)), .01, .01, .012, 1, PALE_BARK, .5) if fine > 2 else made.branch((root, hub), (.022, .014), CYPRESS, 3)
        side = unit(cross(out, (.02, 1., .03)))
        face = cross(side, out)
        light, dry = int(15 * (.35 + .6 * (1 - n / fans))) + .35 + .6 * (1 - n / fans), n > .86 * fans
        for k in range(fingers):
            turn = 2.5 * (k / max(1, fingers - 1) - .5)
            way = tuple(math.cos(turn) * p + math.sin(turn) * q for p, q in zip(out, side))
            way = unit((way[0], way[1] - .22 * abs(turn), way[2]))
            long = .68 * (1 - .14 * abs(turn))
            wide = unit(cross(way, face))
            made.leaf(plus(hub, way, long), tuple(long * w for w in way), tuple((.06, .085, .14, .22, .34)[fine] * w for w in wide), face, STRAW if dry else ACACIA if n % 3 else CYPRESS,
                      .35 + .5 * rng.random(), .8 if dry else light, .03)
        yield None
    yield made.done()


def thorn(look, fine):
    return shrub(look, fine, 269, 5200, .040, ACACIA, 1.15, ((YELLOW, 90, .035),), .95, .36)


# --- mountain

def beech(look, fine):
    """A smooth grey trunk, a tall dense crown."""
    made, rng = Foliage(), Random(271 + look)
    made.branch(((0., -.3, 0.), (.02, .4, 0.), (0., 2., .03), (.05, 4., 0.), (0., 6.8, 0.)), (.46, .33, .28, .22, .08), PALE_BARK, SIDES[fine])
    puffs = []
    for n in range(32):
        up = 1 - 1.7 * (n + .5) / 32
        flat, a, reach = math.sqrt(1 - min(1., up * up)), n * 2.39996, rng.uniform(.5, .82)
        puffs.append((3.3 * reach * flat * math.cos(a), 6. + 4. * reach * up, 3.3 * reach * flat * math.sin(a), rng.uniform(.85, 1.25)))
    limbs(made, rng, (0., 3.4, 0.), [p[:3] for p in puffs[::3]], .14, PALE_BARK, fine, .2)
    yield from leafy(made, rng, puffs, 46000, .078, BUSH, fine, thin=.62)
    yield made.done()


def larch(look, fine):
    """A cone of thin hanging branches, of a light green."""
    made, rng, puffs = Foliage(), Random(277 + look), []
    made.branch(((0., -.3, 0.), (.04, 5., 0.), (0., 11., 0.)), (.24, .15, .015), RED_BARK, SIDES[fine])
    for n in range(54):
        t = n / 53
        h, a = 2. + 8.9 * t, n * 2.4
        out = (2.5 * (1 - t) ** .9 + .1) * rng.uniform(.55, 1.05)
        end = out * math.cos(a), h - .22 * out, out * math.sin(a)
        if fine < 2:
            made.branch(((0., h, 0.), ((end[0]) / 2, h + .05, end[2] / 2), end), (.03, .02, .006), RED_BARK, 3)
        for k in (.45, .95):
            puffs.append((end[0] * k, h - .22 * out * k - .1, end[2] * k, .30 + .24 * (1 - t)))
    yield from leafy(made, rng, puffs, 33000, .062, LARCH, fine, thin=(.20, .26, .36, .46, .55)[fine], droop=.5)
    yield made.done()


def juniper(look, fine):
    return shrub(look, fine, 281, 9000, .046, CYPRESS, 1.25, ((PURPLE, 70, .016),), .6, .22)


# --- riverside

def willow(look, fine):
    """A short trunk and long curtains which hang to the ground."""
    made, rng = Foliage(), Random(283 + look)
    made.branch(((0., -.3, 0.), (.05, .4, 0.), (.12, 1.6, .05), (.1, 2.7, 0.)), (.50, .36, .31, .24), BARK, SIDES[fine])
    fork, tops = (.1, 2.6, 0.), []
    for n in range(13):
        a, out = n * 2.4, 2.5 * math.sqrt((n + .4) / 13)
        tops.append((out * math.cos(a), 7.6 - .22 * out * out + .3 * math.sin(4 * n), out * math.sin(a)))
    limbs(made, rng, fork, tops, .15, BARK, fine, .7)
    curtains, many = (420, 230, 130, 60, 30)[fine], (20, 13, 8, 5, 3)[fine]
    for n in range(curtains):
        x, y, z = tops[n % len(tops)]
        a, out = rng.uniform(0, math.tau), rng.uniform(.2, 1.3)
        x, z = x + out * math.cos(a), z + out * math.sin(a)
        far = math.hypot(x, z)
        low = max(.5, y - rng.uniform(1.8, 5.2) * min(1., far / 2.2))
        way = x / (far or 1.), 0., z / (far or 1.)
        for k in range(many):
            t = (k + .5) / many
            h = y + .35 - (y + .35 - low) * t
            swell = .55 * math.sin(math.pi * min(1., 1.3 * t))
            turn = 2.4 * k + n
            side = .05 * math.cos(turn), 0., .05 * math.sin(turn)
            at = x + swell * way[0] + side[0], h, z + swell * way[2] + side[2]
            long = (.13, .17, .27, .46, .8)[fine]
            along = unit((.35 * way[0] + 4 * side[0], -1., .35 * way[2] + 4 * side[2]))
            wide = unit(cross(along, (way[0], .2, way[2])))
            sky, sun = .30 + .6 * min(1., far / 3.4) * (1 - .4 * t), .25 + .7 * max(0., min(1., .5 + .5 * (way[0] * .5 + way[2] * .4) + .3 * (1 - t)))
            made.leaf(at, tuple(long * w for w in along), tuple((.022, .034, .07, .16, .32)[fine] * w for w in wide), unit((way[0], .55, way[2])), WILLOW, .3 + .5 * rng.random(), int(15 * sky) + min(.98, sun), .01)
        if n % 12 == 0:
            yield None
    yield made.done()


def robinia(look, fine):
    """An open crown with white hanging flowers."""
    made, rng = Foliage(), Random(293 + look)
    trunk = [(.25 * math.sin(h * .5 + look), h, .18 * math.sin(h * .7)) for h in (-.3, 1.5, 3.2, 5., 6.6)]
    made.branch(trunk, (.28, .22, .19, .15, .09), BARK, SIDES[fine])
    puffs = []
    for n in range(24):
        h, a = 4.8 + 5. * n / 23, n * 2.4
        out = 2.5 * math.sin(math.pi * (.2 + .7 * n / 23)) * rng.uniform(.5, 1.05)
        puffs.append((trunk[3][0] + out * math.cos(a), h, out * math.sin(a), rng.uniform(.6, .92)))
    limbs(made, rng, trunk[3], [p[:3] for p in puffs[::2]], .09, BARK, fine, .2)
    yield from leafy(made, rng, puffs, 25000, .066, BUSH, fine, thin=.48, droop=.25)
    yield from blossom(made, rng, [(x, y - .25, z, r) for x, y, z, r in puffs], 2600, .050, WHITE, fine)
    yield made.done()


def poplar(look, fine):
    """A tall column of trembling leaves."""
    made, rng, puffs = Foliage(), Random(307 + look), []
    made.branch(((0., -.3, 0.), (0., 2., 0.), (.05, 10.4, 0.)), (.24, .17, .02), PALE_BARK, SIDES[fine])
    for n in range(44):
        t, a = (n + .5) / 44, n * 2.4
        wide = 1.15 * math.sin(math.pi * min(1., .2 + .8 * t)) ** .75
        end = .62 * wide * math.cos(a), 1.5 + 9.3 * t, .62 * wide * math.sin(a)
        if fine < 2:
            made.branch(((0., end[1] - .8, 0.), end), (.035, .01), PALE_BARK, 3)
        puffs.append((*end, max(.22, .55 * wide)))
    yield from leafy(made, rng, puffs, 32000, .058, OAK, fine, thin=.66, droop=-.5)
    yield made.done()


def elder(look, fine):
    """A bush with flat heads of small flowers."""
    return shrub(look, fine, 311, 8000, .050, BUSH, 1.3, ((WHITE, 420, .030),), .85, .5)


# --- steppe

def crowned(look, fine, seed, bark, trunk, low, high, wide, matter, count, size, thin=.6, droop=0., swell=.5, puffed=(.7, 1.05)):
    """A tree whose crown goes from `low` to `high`, the widest at `swell` of it."""
    made, rng = Foliage(), Random(seed + look)
    top = .78 * high
    made.branch(((0., -.3, 0.), (.02, .5, 0.), (.04, .5 * low + .8, .02), (0., top, 0.)), (1.5 * trunk, trunk, .85 * trunk, .15 * trunk), bark, SIDES[fine])
    puffs = []
    for n in range(34):
        t, a = (n + .5) / 34, n * 2.39996
        around_ = math.sin(math.pi * min(1., (t / swell) * .5 if t < swell else .5 + .5 * (t - swell) / (1 - swell))) ** .6
        out = wide * around_ * rng.uniform(.35, .85)
        puffs.append((out * math.cos(a), low + (high - low) * t, out * math.sin(a), rng.uniform(*puffed) * (.55 + .45 * around_)))
    limbs(made, rng, (0., max(1.2, low - .3), 0.), [p[:3] for p in puffs[::3]], .5 * trunk, bark, fine, .25)
    yield from leafy(made, rng, puffs, count, size, matter, fine, thin=thin, droop=droop)
    yield made, rng, puffs


def grown(steps, flowers_=()):
    """The same, with flowers, until it is finished."""
    for step in steps:
        if step is None:
            yield None
            continue
        made, rng, puffs = step
        for matter, many, size, fine in flowers_:
            yield from blossom(made, rng, puffs, many, size, matter, fine)
        yield made.done()


def lime(look, fine):
    """A tall heart-shaped crown."""
    return grown(crowned(look, fine, 337, BARK, .27, 2.3, 10.2, 3.5, OAK, 46000, .078, .74, .1, .36, (.95, 1.35)))


def apple(look, fine):
    """A low round crown, in flower."""
    return grown(crowned(look, fine, 347, BARK, .15, 2.1, 7.6, 2.4, BUSH, 17000, .060, .55, 0., .45, (.6, .9)), ((WHITE, 5200, .044, fine), (PINK, 3600, .042, fine)))


def aspen(look, fine):
    """A pale trunk and round leaves which tremble."""
    return grown(crowned(look, fine, 349, PALE_BARK, .17, 3.4, 11.4, 2.1, LARCH, 30000, .058, .80, .2, .42, (.6, .95)))


def hornbeam(look, fine):
    """Dense from the ground to its top."""
    return grown(crowned(look, fine, 353, PALE_BARK, .18, 1.0, 9.4, 1.9, BUSH, 36000, .064, .55, .1, .34, (.7, 1.05)))


def wild_rose(look, fine):
    return shrub(look, fine, 359, 6800, .038, BUSH, 1.2, ((PINK, 260, .040), (WHITE, 120, .036)), .95, .6)


# --- meadows, by clumps

def dry_grass(fine):
    return grass(fine, GOLD, (.16, .46))


def tall_grass(fine):
    return grass(fine, GOLD, (.35, .95))


def lavender(fine):
    """Round tufts covered with spikes."""
    made, rng = Foliage(), Random(317)
    for _ in range(3):
        x, z = spread(rng, .42)
        for n in range((34, 11)[fine]):
            way = around(rng)
            high, lean = rng.uniform(.34, .52), rng.uniform(.08, .30)
            made.blade((x + .25 * lean * way[0], -.03, z + .25 * lean * way[2]), way, high, lean, (.006, .022)[fine], (2, 1)[fine], GOLD if n % 5 == 0 else GRASS, rng.random())
            tip = x + 1.2 * lean * way[0], high - .03, z + 1.2 * lean * way[2]
            for k in range((5, 1)[fine]):
                a = 2.4 * k
                out = math.cos(a), .6, math.sin(a)
                small = (.016, .055)[fine]
                made.leaf((tip[0], tip[1] + .018 * k, tip[2]), tuple(small * v for v in out), (-.6 * small * out[2], 0., .6 * small * out[0]), unit((out[0], .9, out[2])), PURPLE, rng.random(), .6 + .08 * k)
    yield made.done()


def cup(made, rng, at, matter, fine):
    """Four large petals around a dark heart."""
    size = rng.uniform(.040, .055) * (1.4 if fine else 1)
    for k in range(2 if fine else 4):
        a = k * math.pi / 2 + .3
        along = unit((math.cos(a), .55, math.sin(a)))
        made.leaf(plus(at, along, .5 * size), tuple(.6 * size * v for v in along), (-.62 * size * math.sin(a), 0., .62 * size * math.cos(a)), (0., 1., 0.), matter, rng.random(), .92)
    if not fine:
        made.leaf(plus(at, (0., .006, 0.)), (.012, 0., 0.), (0., 0., .012), (0., 1., 0.), CYPRESS, .0, .5)


def poppies(fine):
    return flowers(fine, POPPY, 12, (.30, .58), cup)


def heather(fine):
    return flowers(fine, PURPLE, 26, (.18, .34), spike)


def arnica(fine):
    return flowers(fine, ORANGE, 12, (.30, .50), daisy)


def feather_grass(fine):
    """Long silver plumes, all bent the same way."""
    made, rng = Foliage(), Random(367)
    for _ in range((46, 14)[fine]):
        x, z = spread(rng, .62)
        made.blade((x, -.04, z), around(rng), rng.uniform(.16, .42), .12, (.008, .032)[fine], (2, 1)[fine], GRASS if rng.random() < .6 else GOLD, rng.random(), .08)
    for _ in range((30, 9)[fine]):
        x, z = spread(rng, .6)
        high = rng.uniform(.45, .72)
        made.blade((x, -.04, z), unit((.8 + rng.uniform(-.2, .2), 0., .6 + rng.uniform(-.2, .2))), high, .34, (.007, .026)[fine], (4, 2)[fine], STRAW if rng.random() < .80 else WHITE, .2 + .6 * rng.random(), .3)
    yield made.done()


def cornflowers(fine):
    return flowers(fine, BLUE, 16, (.34, .60), daisy)


def loosestrife(fine):
    return flowers(fine, PINK, 15, (.70, 1.15), spike)


def flame_lily(fine):
    return flowers(fine, POPPY, 8, (.40, .75), cup)


def aloe(fine):
    """Thick pointed leaves, and a spike of orange flowers."""
    made, rng = Foliage(), Random(331)
    for n in range((20, 9)[fine]):
        a = n * 2.4
        way = math.cos(a), 0., math.sin(a)
        made.blade((.03 * way[0], -.03, .03 * way[2]), way, .24 + .012 * n, .30 - .010 * n, (.026, .045)[fine], (4, 2)[fine], GRASS, rng.random(), .3)
    for x, z in ((.02, .0), (-.03, .03)):
        made.blade((x, -.03, z), (.6, 0., .8), .75, .05, .010, 2, GRASS, .3)
        spike(made, rng, (x + .03, .76, z + .04), ORANGE, fine)
    yield made.done()
