"""The bodies of the animals, as volumes which melt into each other, for make_animals.py. Metres; +z ahead, the feet at y = 0. Everything is the same on
both sides: only x >= 0 is described. A volume is (kind, blend, values): "cone" between two balls, "leaf" a flat ellipsoid, "cut" the same taken away."""
import math


def cone(a, ra, b, rb, blend=.02):
    return "cone", blend, (*a, ra, *b, rb)


def leaf(at, along, face, radii, blend=.006, kind="leaf"):
    """An ellipsoid: `along` is its longest way, `face` the way its flat side looks; radii along them, then across."""
    long = math.sqrt(sum(v * v for v in along))
    u = tuple(v / long for v in along)
    d = sum(p * q for p, q in zip(face, u))
    w = tuple(q - d * p for p, q in zip(u, face))
    long = math.sqrt(sum(v * v for v in w))
    w = tuple(v / long for v in w)
    s = u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]
    return kind, blend, (*at, *u, *w, *s, *radii)


def cut(at, along, face, radii, blend=.006):
    return leaf(at, along, face, radii, blend, "cut")


def moved(at, *by):
    return tuple(p + q for p, q in zip(at, by))


class Body:
    """`coat` is the skin; `parts` are [(matter, volumes)]: 1 horn, 2 eye, 3 dark and wet, 4 ivory, 5 beak and claws. `bones` are for the shader."""

    def __init__(self, span, bones, hair, fine):
        self.coat, self.parts = [], []
        self.span, self.bones, self.hair, self.fine = span, bones, hair, fine     # (first z, metres) of its picture; metres of a hair; metres of a cell

    def add(self, *volumes):
        self.coat += volumes

    def part(self, matter, *volumes):
        self.parts.append((matter, list(volumes)))

    def eye(self, at, radius):
        self.part(2, cone(at, radius, moved(at, .0005, 0, 0), radius, .001))


# --- deer, gazelle, goat

def hoofed(deep=1., leg=1., neck=1., thick=1., head=1., tail=.06, slim=1., whole=False):
    """A roe deer, then what the others change: depth of the trunk, length of the legs and of the neck, its thickness, length of the head. `whole`: a single hoof."""
    down = .24 * (leg - 1)              # the trunk goes up with the legs
    b = Body((-.62, 1.5), None, .016, .0125)

    def up(y):
        return y * leg if y < .43 else y + .43 * (leg - 1)
    t = deep
    b.add(cone((0, up(.605), .215), .122 * t, (0, up(.635), .02), .130 * t, .03), cone((0, up(.635), .02), .130 * t, (0, up(.665), -.215), .112 * t, .04),
          cone((0, up(.685), -.20), .112 * t, (0, up(.675), -.325), .088 * t, .04), cone((0, up(.745), .20), .050, (0, up(.738), -.27), .062, .05),
          cone((0, up(.60), .28), .085 * t, (0, up(.66), .30), .075 * t, .04))
    # shoulder, thigh
    b.add(cone((.058 * t, up(.705), .205), .060, (.072 * t, up(.545), .255), .046, .035), cone((.056 * t, up(.675), -.265), .088, (.072 * t, up(.505), -.225), .056, .04))
    # front leg
    f = .060 * t
    b.add(cone((.070 * t, up(.545), .25), .046, (f + .004, up(.435), .205), .035, .03), cone((f + .004, up(.435), .205), .031 * slim, (f, up(.262), .225), .0165 * slim, .018),
          cone((f, up(.268), .229), .0185 * slim, (f, up(.235), .227), .0150 * slim, .010), cone((f, up(.235), .225), .0135 * slim, (f, up(.085), .222), .0112 * slim, .008),
          cone((f, up(.085), .223), .0150 * slim, (f, up(.045), .240), .0125 * slim, .008))
    if whole:
        for x, z in ((f, .252), (.066 * t, -.294)):
            b.add(cone((x, .040, z - .010), .0175 * slim, (x, .012, z + .004), .0225 * slim, .006), cone((x, .010, z - .008), .0200 * slim, (x, .010, z + .008), .0215 * slim, .004))
    for side in () if whole else (-1, 1):           # cloven hooves
        b.add(cone((f + .0085 * side, .034, .243), .0110, (f + .0095 * side, .009, .262), .0085, .003), cone((f + .0085 * side, .012, .238), .0090, (f + .0095 * side, .009, .262), .0080, .003))
    # hind leg
    h = .066 * t
    b.add(cone((.072 * t, up(.505), -.225), .050, (h + .003, up(.385), -.318), .026 * slim, .03), cone((h + .003, up(.385), -.318), .0235 * slim, (h, up(.315), -.352), .0190 * slim, .014),
          cone((h, up(.345), -.362), .0130 * slim, (h, up(.43), -.318), .012 * slim, .012), cone((h, up(.315), -.350), .0165 * slim, (h, up(.085), -.322), .0120 * slim, .010),
          cone((h, up(.085), -.322), .0155 * slim, (h, up(.045), -.305), .0130 * slim, .008))
    for side in () if whole else (-1, 1):
        b.add(cone((h + .0085 * side, .034, -.302), .0115, (h + .0095 * side, .009, -.283), .0085, .003), cone((h + .0085 * side, .012, -.307), .0090, (h + .0095 * side, .009, -.283), .0080, .003))
    # neck and head; the head keeps its angle whatever the neck
    root, top = (0, up(.70), .27), (0, up(.70) + .245 * neck, .27 + .155 * neck)
    middle = (0, (root[1] + top[1]) / 2 + .004, (root[2] + top[2]) / 2 - .008)
    b.add(cone(root, .092 * thick, middle, .064 * thick, .04), cone(middle, .064 * thick, top, .047 * thick, .03), cone((0, up(.655), .305), .070 * thick, (0, middle[1] - .03, middle[2] + .03), .046 * thick, .04))
    y, z = top[1] + .020, top[2] + .020

    def at(x, v, w):
        """A point of the head: up and ahead from the top of the neck, its length being changed."""
        return x, y + v * (.4 + .6 * head), z + w * head
    b.add(cone(at(0, .012, .005), .049, at(0, .004, .065), .041, .02), cone(at(0, .004, .060), .038, at(0, -.040, .155), .0235, .02), cone(at(0, -.040, .150), .0235, at(0, -.050, .178), .0200, .012),
          cone(at(.020, -.018, .012), .027, at(.009, -.052, .115), .0165, .02), cone(at(.009, -.052, .110), .0165, at(.006, -.060, .160), .0130, .010),
          cone(at(.026, .020, .058), .0165, at(.022, .018, .078), .0130, .014), cone(at(.0, .038, .015), .030, at(0, .030, .055), .026, .02))
    b.add(cut(at(.041, .0125, .072), (0, -.15, 1), (1, .2, .2), (.0130, .0060, .0095), .006), cut(at(.0095, -.046, .1965), (1, .1, -.5), (.5, .3, 1), (.0062, .005, .0040), .004),
          cut(at(.008, -.0645, .182), (0, -.15, 1), (0, 1, .1), (.030, .0020, .020), .004))
    b.eye(at(.0325, .0125, .0715), .0112)
    b.ears = at(.032, .034, .000)
    b.head, b.top = at, (y, z)
    b.add(cone((0, up(.725), -.345), .030, (0, up(.69) - tail * .4, -.375 - .3 * tail), .020, .02), cone((0, up(.69) - tail * .4, -.375 - .3 * tail), .020, (0, up(.67) - tail, -.385 - .3 * tail), .009, .012))
    b.bones = {"front": (up(.58), .225), "hind": (up(.60), -.245), "knee": (up(.25), .226), "hock": (up(.335), -.350), "belly": up(.50), "neck": root[1:], "reach": .25 * neck, "tail": (up(.71), -.35)}
    return b


def ear(b, root, along, face, long, wide, thick=.0075):
    """A cupped ear from its root."""
    size = math.sqrt(sum(v * v for v in along))
    u = tuple(v / size for v in along)
    middle = moved(root, *(v * long * .92 for v in u))
    f = math.sqrt(sum(v * v for v in face))
    front = tuple(v / f for v in face)
    b.add(cone(root, wide * .42, moved(root, *(v * long * .5 for v in u)), wide * .52, .010), leaf(middle, u, front, (long, thick * 1.7, wide), .008),
          cut(moved(middle, *(v * thick * 1.9 for v in front)), u, front, (long * .84, thick * 1.55, wide * .70), .004))


def horn(b, points, radii, blend=.006, rings=0):
    """A horn through points, with swollen rings along it."""
    made = [cone(p, r, q, s, blend) for p, q, r, s in zip(points, points[1:], radii, radii[1:])]
    for n in range(rings):
        t = (n + .5) / rings * .72 * (len(points) - 1)
        k = int(t)
        at = tuple(p + (q - p) * (t - k) for p, q in zip(points[k], points[k + 1]))
        r = radii[k] + (radii[k + 1] - radii[k]) * (t - k)
        made.append(cone(moved(at, 0, -.0012, 0), r * 1.10, moved(at, 0, .0012, 0), r * 1.10, .003))
    b.part(1, *made)


def deer():
    b = hoofed()
    ear(b, b.ears, (.75, .80, -.12), (.35, -.10, 1.), .060, .030)
    at = b.head
    base = at(.017, .052, .012)
    horn(b, [base, moved(base, .012, .065, -.012), moved(base, .020, .125, -.004), moved(base, .020, .175, .010)], (.0125, .0090, .0070, .0022))
    horn(b, [moved(base, .013, .070, -.010), moved(base, .018, .105, .040)], (.0062, .0018))
    horn(b, [moved(base, .019, .120, -.006), moved(base, .026, .150, -.045)], (.0058, .0018))
    horn(b, [moved(base, .001, -.004, 0), moved(base, .001, .010, -.001)], (.0165, .0150))
    return b


def stag():
    b = hoofed(deep=1.08, leg=1.04, neck=1.02, thick=1.32, head=1.08, tail=.05)
    ear(b, b.ears, (.85, .66, -.20), (.25, -.10, 1.), .060, .029)
    base = b.head(.021, .050, .006)
    main = [base, moved(base, .050, .090, -.055), moved(base, .125, .205, -.090), moved(base, .165, .330, -.060), moved(base, .150, .430, .005)]
    horn(b, main, (.0165, .0130, .0118, .0095, .0025))
    for root, tip, r in ((moved(base, .012, .018, -.004), (.048, .075, .125), .0095), (main[1], (.110, .135, .060), .0085), (main[2], (.190, .255, .030), .0085), (main[3], (.235, .405, -.085), .0080), (main[3], (.215, .445, -.015), .0070)):
        end = moved(base, *tip)
        bend = tuple((p + q) / 2 + w for p, q, w in zip(root, end, (.008, -.012, .004)))
        horn(b, [root, bend, end], (r, .8 * r, .0022))
    horn(b, [moved(base, 0, -.006, 0), moved(base, .004, .008, -.003)], (.0215, .0195))
    return b


def gazelle():
    b = hoofed(deep=.90, leg=1.10, neck=1.12, thick=.80, head=.98, tail=.10, slim=.90)
    ear(b, b.ears, (.82, .74, -.25), (.30, -.10, 1.), .066, .024)
    base = b.head(.016, .050, .010)
    horn(b, [base, moved(base, .016, .070, -.040), moved(base, .042, .145, -.060), moved(base, .050, .215, -.045), moved(base, .034, .275, -.010)], (.0135, .0125, .0105, .0080, .0022), rings=15)
    return b


def goat():
    b = hoofed(deep=1.06, leg=.86, neck=.78, thick=1.15, head=.98, tail=.05, slim=1.18)
    ear(b, b.ears, (1., .12, -.10), (.15, -.35, 1.), .050, .021)
    base = b.head(.018, .050, .006)
    horn(b, [base, moved(base, .014, .085, -.030), moved(base, .034, .135, -.095), moved(base, .058, .140, -.175), moved(base, .080, .100, -.245), moved(base, .092, .045, -.285)], (.0215, .0195, .0165, .0130, .0090, .0030), rings=13)
    x, y, z = b.head(0, -.070, .125)
    b.add(cone((0, y, z), .014, (0, y - .060, z - .006), .011, .012), cone((0, y - .060, z - .006), .011, (0, y - .105, z - .018), .003, .010))
    b.hair = .024
    return b


def horse():
    """A small wild horse: a large head, a mane which stands, a long tail."""
    b = hoofed(deep=1.16, leg=1.02, neck=1.16, thick=1.34, head=1.50, tail=.05, slim=1.42, whole=True)
    ear(b, moved(b.ears, -.006, .006, -.004), (.28, 1., -.08), (.45, .05, 1.), .034, .0135, .0050)
    x, y, z = b.head(0, -.032, .125)
    b.add(cone((0, y, z), .034, (0, y - .020, z + .075), .0300, .03), cone((.012, y - .018, z + .085), .0175, (.008, y - .034, z + .100), .0130, .012))
    root, up = b.bones["tail"], .43 * .02
    tail(b, [(0, root[0] + .010, root[1] - .030), (0, root[0] - .060, root[1] - .075), (0, root[0] - .220, root[1] - .092), (0, root[0] - .380, root[1] - .080), (0, root[0] - .460, root[1] - .072)], (.022, .032, .040, .030, .006), .016)
    ny, nz = b.bones["neck"]
    (ty, tz), steps = b.top, 9
    b.part(6, *(leaf((0, ny + .088 + (ty - ny - .052) * k / steps, nz - .050 + (tz - nz + .010) * k / steps), (0, .85, .55), (1, 0, 0), (.058, .0105 - .004 * k / steps, .046), .016) for k in range(steps + 1)),
           leaf((0, ty + .040, tz + .036), (0, -.5, 1), (1, 0, 0), (.040, .010, .018), .012))
    b.mane = lambda x, y, z: .5 if y > ny + .035 and nz - .04 < z < b.top[1] + .030 and abs(x) < .022 and y > ny + .25 * (z - nz) else 0.
    return b


# --- fox, lynx, jackal, genet, wolf

def hunter(long=1., leg=1., stout=1., neck=1., muzzle=1., paw=1.):
    """A fox without its ears nor its tail, then what the others change."""
    b = Body((-.72, 1.15), None, .016, .0078)

    def up(y):
        return y * leg if y < .19 else y + .19 * (leg - 1)
    s, w = stout, long
    b.add(cone((0, up(.300), .125 * w), .066 * s, (0, up(.318), .0), .062 * s, .03), cone((0, up(.318), .0), .062 * s, (0, up(.330), -.125 * w), .056 * s, .03), cone((0, up(.330), -.11 * w), .058 * s, (0, up(.325), -.175 * w), .046 * s, .03),
          cone((0, up(.362), .11 * w), .030 * s, (0, up(.372), -.13 * w), .034 * s, .03), cone((0, up(.285), .165 * w), .044 * s, (0, up(.315), .175 * w), .044 * s, .025))
    b.add(cone((.034 * s, up(.345), .118 * w), .034 * s, (.043 * s, up(.255), .145 * w), .026 * s, .02), cone((.034 * s, up(.330), -.130 * w), .047 * s, (.045 * s, up(.235), -.105 * w), .032 * s, .025))
    f, h, fz, hz = .042 * s, .044 * s, .125 * w, -.165 * w
    b.add(cone((.043 * s, up(.255), .145 * w), .025 * s, (f, up(.190), fz), .0185 * paw, .016), cone((f, up(.190), fz), .0165 * paw, (f, up(.085), fz + .004), .0115 * paw, .010), cone((f, up(.085), fz + .004), .0118 * paw, (f, up(.030), fz + .006), .0112 * paw, .008))
    b.add(cone((.045 * s, up(.235), -.105 * w), .030 * s, (h, up(.165), hz + .020), .0170 * paw, .016), cone((h, up(.165), hz + .020), .0145 * paw, (h, up(.115), hz - .012), .0110 * paw, .010),
          cone((h, up(.118), hz - .018), .0095 * paw, (h, up(.165), hz + .006), .007 * paw, .008), cone((h, up(.115), hz - .012), .0108 * paw, (h, up(.030), hz + .002), .0108 * paw, .008))
    for x, z in ((f, fz + .012), (h, hz + .010)):           # four toes and their pad
        b.add(cone((x, .013, z - .006), .0125 * paw, (x, .012, z + .010), .0135 * paw, .008))
        for n in range(4):
            a = x + (n - 1.5) * .0068 * paw
            b.add(cone((a, .013, z + .012), .0068 * paw, (a, .0075, z + .026 - .003 * abs(n - 1.5)), .0062 * paw, .003))
            b.part(5, cone((a, .0095, z + .031 - .003 * abs(n - 1.5)), .0021, (a, .0055, z + .038 - .003 * abs(n - 1.5)), .0007, .001))
    root, top = (0, up(.335), .165 * w), (0, up(.335) + .100 * neck, .165 * w + .070 * neck)
    b.add(cone(root, .050 * s, top, .039 * s, .025), cone((0, up(.300), .185 * w), .040 * s, (0, top[1] - .025, top[2] + .010), .030 * s, .02))
    y, z = top[1] + .010, top[2] + .022

    def at(x, v, u):
        return x, y + v, z + (u if u < .035 else .035 + (u - .035) * muzzle)
    b.add(cone(at(0, .004, -.004), .0395, at(0, -.002, .030), .0330, .016), cone(at(0, -.006, .034), .0225, at(0, -.019, .088), .0110, .014), cone(at(.022, -.011, .010), .0195, at(.012, -.017, .038), .0130, .014),
          cone(at(.007, -.024, .036), .0100, at(.0040, -.029, .080), .0060, .008), cone(at(0, .024, .014), .0140, at(0, .004, .046), .0120, .016), cone(at(.0160, .011, .033), .0080, at(.012, .008, .046), .0062, .008))
    b.add(cut(at(.0235, .0045, .0385), (-.35, -.25, 1), (1, .2, .4), (.0085, .0040, .0052), .003), cut(at(.005, -.0262, .075), (0, -.12, 1), (0, 1, .1), (.028, .0011, .014), .002))
    b.eye(at(.0190, .0045, .0385), .0068)
    b.part(3, cone(at(.0022, -.0165, .0955), .0056, at(.0015, -.0205, .0950), .0040, .003))
    b.head, b.up = at, up
    b.bones = {"front": (up(.290), .130 * w), "hind": (up(.285), -.125 * w), "knee": (up(.085), fz + .004), "hock": (up(.118), hz - .012), "belly": up(.232), "neck": root[1:], "reach": .11 * neck, "tail": (up(.345), -.19 * w)}
    return b


def tail(b, points, radii, blend=.014):
    b.add(*(cone(p, r, q, s, blend) for p, q, r, s in zip(points, points[1:], radii, radii[1:])))


def fox():
    b = hunter()
    at = b.head
    ear(b, at(.0215, .028, -.006), (.28, 1., -.10), (.35, .05, 1.), .034, .019, .005)
    tail(b, [(0, .345, -.185), (0, .300, -.265), (0, .235, -.360), (0, .190, -.455), (0, .175, -.540), (0, .178, -.590)], (.022, .034, .044, .042, .026, .004))
    return b


def jackal():
    b = hunter(long=1.02, leg=1.14, stout=.96, neck=1.05, muzzle=1.02)
    ear(b, b.head(.0215, .028, -.006), (.34, 1., -.08), (.38, .05, 1.), .041, .021, .005)
    u = b.up
    tail(b, [(0, u(.345), -.190), (0, u(.285), -.240), (0, u(.200), -.285), (0, u(.120), -.315), (0, u(.085), -.330)], (.020, .027, .029, .020, .004))
    return b


def lynx():
    b = hunter(long=1.16, leg=1.26, stout=1.24, neck=.80, muzzle=.62, paw=1.42)
    at, u = b.head, b.up
    ear(b, at(.0240, .026, -.008), (.30, 1., -.10), (.35, .05, 1.), .027, .018, .005)
    x, y, z = at(.0240, .026, -.008)
    b.part(3, cone((x + .0155, y + .050, z - .005), .0030, (x + .0230, y + .082, z - .010), .0008, .002))       # the brushes of its ears
    b.add(cone(at(.034, -.018, .004), .020, at(.040, -.046, .002), .009, .014))         # whiskers of the cheeks
    tail(b, [(0, u(.350), -.215), (0, u(.345), -.265), (0, u(.325), -.315)], (.026, .025, .019))
    b.hair = .019
    return b


def wolf():
    b = hunter(long=1.06, leg=1.20, stout=1.20, neck=.92, muzzle=1.16, paw=1.32)
    ear(b, b.head(.0225, .028, -.008), (.30, 1., -.10), (.35, .05, 1.), .028, .0175, .0052)
    u = b.up
    b.add(cone((0, u(.305), .170), .062, (0, u(.390), .205), .046, .03))         # the fur of its neck
    tail(b, [(0, u(.350), -.200), (0, u(.300), -.260), (0, u(.220), -.315), (0, u(.140), -.345), (0, u(.100), -.355)], (.022, .032, .036, .026, .004))
    b.hair = .021
    return b


def genet():
    b = hunter(long=1.10, leg=.66, stout=.72, neck=.92, muzzle=.86, paw=.80)
    at, u = b.head, b.up
    ear(b, at(.0220, .026, -.006), (.50, 1., -.10), (.35, .05, 1.), .022, .016, .0045)
    points = [(0, u(.345), -.195)] + [(0, u(.345) - .115 * math.sin(1.25 * t) + .035 * t * t, -.195 - .46 * t) for t in (.2, .4, .6, .8, 1.)]
    tail(b, points, (.020, .0265, .0270, .0250, .0200, .0060), .010)
    b.hair = .012
    return b


# --- rabbit, hare, coypu

def hopper(long=1., leg=1., stout=1., head=1.):
    """A rabbit at rest on its four feet, without its ears nor its tail."""
    b = Body((-.50, .86), None, .011, .0052)
    s, w, u = stout, long, leg
    b.add(cone((0, .098 * u, -.075 * w), .078 * s, (0, .098 * u, .015 * w), .066 * s, .03), cone((0, .098 * u, .015 * w), .064 * s, (0, .095 * u, .088 * w), .049 * s, .025), cone((0, .125 * u, -.095 * w), .055 * s, (0, .130 * u, .02), .046 * s, .03))
    b.add(cone((.040 * s, .095 * u, -.085 * w), .050 * s, (.052 * s, .060 * u, -.045 * w), .034 * s, .02), cone((.052 * s, .050 * u, -.045 * w), .024, (.050 * s, .026, -.105 * w), .0155, .012),
          cone((.050 * s, .017, -.105 * w), .0140, (.050 * s, .0125, -.030 * w), .0115, .008), cone((.050 * s, .0125, -.035 * w), .0115, (.050 * s, .009, -.008 * w), .0085, .006))
    b.add(cone((.030 * s, .090 * u, .075 * w), .030 * s, (.030, .050 * u, .088 * w), .0155, .014), cone((.030, .050 * u, .088 * w), .0125, (.028, .018, .100 * w), .0092, .008), cone((.028, .0095, .098 * w), .0086, (.028, .0080, .118 * w), .0078, .005))
    root = (0, .125 * u, .085 * w)
    y, z = .165 * u, .118 * w + .006

    def at(x, v, q):
        return x * (.5 + .5 * head), y + v * head, z + q * head
    b.add(cone(root, .042 * s, at(0, -.004, -.008), .035 * head, .02), cone(at(0, .004, .0), .0345 * head, at(0, -.003, .030), .0290 * head, .014), cone(at(0, -.003, .030), .0265 * head, at(0, -.014, .060), .0165 * head, .012),
          cone(at(.014, -.016, .014), .0190 * head, at(.007, -.020, .048), .0125 * head, .010), cone(at(.021, .010, .020), .0085 * head, at(.019, .008, .032), .0070 * head, .008))
    b.add(cut(at(.0300, .0055, .0270), (-.2, 0, 1), (1, .1, .1), (.0095 * head, .0045, .0075 * head), .003), cut(at(0, -.0215, .0730), (0, 1, .1), (1, 0, 0), (.0070, .0010, .0060), .0015))
    b.eye(at(.0238, .0055, .0270), .0082 * head)
    b.part(3, cone(at(.0016, -.0095, .0740), .0036, at(0, -.0130, .0745), .0022, .002))
    b.head = at
    b.bones = {"front": (.085 * u, .080 * w), "hind": (.090 * u, -.070 * w), "knee": (.050 * u, .088 * w), "hock": (.030 * u, -.100 * w), "belly": .046 * u, "neck": root[1:], "reach": .05, "tail": (.11, -.15 * w)}
    return b


def rabbit():
    b = hopper()
    ear(b, b.head(.0125, .026, -.008), (.18, 1., -.48), (.55, .25, 1.), .040, .0125, .0038)
    b.add(cone((0, .112, -.150), .020, (0, .125, -.168), .019, .010))
    return b


def hare():
    b = hopper(long=1.14, leg=1.26, stout=.92, head=1.04)
    ear(b, b.head(.0125, .026, -.008), (.16, 1., -.36), (.55, .25, 1.), .056, .0140, .0038)
    b.add(cone((0, .135, -.166), .017, (0, .145, -.192), .016, .010))
    return b


def coypu():
    b = hopper(long=1.20, leg=.94, stout=1.14, head=1.28)
    x = b.head(.026, .020, -.004)
    b.add(leaf(moved(x, .004, .006, 0), (.4, 1, -.1), (.6, .1, 1.), (.011, .0035, .0095), .005))
    tail(b, [(0, .066, -.175), (0, .030, -.250), (0, .014, -.340), (0, .009, -.450)], (.020, .0125, .0090, .0030), .008)
    b.part(4, cone(b.head(.0028, -.0235, .0735), .0030, b.head(.0026, -.0320, .0720), .0024, .001))
    b.hair = .015
    return b


def marmot():
    """Broad and low, with small ears and a short bushy tail."""
    b = hopper(long=1.10, leg=.90, stout=1.22, head=1.16)
    b.add(leaf(moved(b.head(.026, .018, -.006), .003, .004, 0), (.5, 1, -.1), (.6, .1, 1.), (.0095, .0035, .0090), .005))
    tail(b, [(0, .075, -.165), (0, .055, -.215), (0, .040, -.275), (0, .034, -.315)], (.022, .024, .020, .004), .010)
    b.hair = .015
    return b


# --- warthog

def warthog():
    b = Body((-.52, 1.1), None, .014, .0095)
    b.add(cone((0, .300, .120), .112, (0, .305, -.03), .116, .04), cone((0, .305, -.03), .116, (0, .305, -.190), .094, .04), cone((0, .380, .135), .050, (0, .372, -.150), .055, .05))
    b.add(cone((.055, .340, .125), .066, (.072, .235, .140), .046, .03), cone((.055, .315, -.165), .078, (.070, .210, -.140), .050, .03))
    for z, knee in ((.135, .008), (-.175, -.018)):
        b.add(cone((.070, .225, z + .02), .040, (.064, .135, z + knee), .0230, .02), cone((.064, .135, z + knee), .0200, (.063, .060, z), .0150, .010), cone((.063, .060, z), .0170, (.063, .036, z + .010), .0160, .008))
        for side in (-1, 1):
            b.add(cone((.063 + .0085 * side, .026, z + .012), .0120, (.063 + .0095 * side, .009, z + .028), .0090, .003))
    b.add(cone((0, .330, .185), .098, (0, .325, .270), .078, .035))
    b.add(cone((0, .335, .290), .074, (0, .290, .370), .052, .025), cone((0, .290, .370), .050, (0, .235, .460), .040, .02), cone((0, .235, .455), .0395, (0, .226, .476), .0385, .006), cone((.030, .262, .300), .046, (.020, .222, .420), .028, .02),
          cone((.052, .300, .345), .0160, (.066, .292, .350), .0090, .012), cone((.040, .250, .412), .0130, (.052, .246, .416), .0070, .010), cone((.034, .352, .322), .0160, (.032, .345, .345), .0130, .012))
    b.add(cut((.0125, .228, .517), (1, 0, 0), (0, .2, 1), (.0060, .0080, .0085), .003), cut((.046, .345, .342), (-.2, -.2, 1), (1, .2, .1), (.0100, .005, .0070), .003))
    b.eye((.0395, .345, .3415), .0082)
    ear(b, (.050, .378, .268), (.80, .80, -.45), (.45, -.05, 1.), .040, .022, .005)
    horn_ = [(.040, .235, .428), (.074, .232, .446), (.094, .258, .452), (.092, .300, .450), (.074, .330, .446)]
    b.part(4, *(cone(p, r, q, s, .004) for p, q, r, s in zip(horn_, horn_[1:], (.0105, .0100, .0085, .0060), (.0100, .0085, .0060, .0018))))
    b.part(4, cone((.038, .222, .415), .0070, (.060, .240, .425), .0022, .002))
    b.add(cone((0, .350, -.270), .012, (0, .300, -.300), .0070, .012), cone((0, .300, -.300), .0068, (0, .185, -.308), .0055, .006), cone((0, .185, -.308), .0060, (0, .140, -.306), .0110, .006), cone((0, .140, -.306), .0110, (0, .095, -.304), .0025, .006))
    b.bones = {"front": (.275, .135), "hind": (.270, -.165), "knee": (.135, .143), "hock": (.135, -.193), "belly": .200, "neck": (.335, .215), "reach": .10, "tail": (.345, -.285)}
    b.hair, b.mane = .009, lambda x, y, z: 1. if y > .36 and -.2 < z < .3 else 0.
    return b


# --- birds: at rest, then flying

def bird(flies, beak=1., thin=1., plump=1., crest=False, long_tail=1., legs=1., curve=0.):
    """A thrush, then what the others change. Flying, its legs are hidden and its wings open along x."""
    b = Body((-.26, .40), None, .0075, .0026)
    tilt = 0. if flies else .018          # the chest is higher at rest
    y = .080
    b.add(cone((0, y + tilt, .030), .0360 * plump, (0, y, -.012), .0345 * plump, .015), cone((0, y, -.012), .0335 * plump, (0, y - .5 * tilt, -.058), .0185 * plump, .015), cone((0, y - .5 * tilt, -.055), .0185 * plump, (0, y - .8 * tilt, -.088), .0085, .010))
    hy, hz = y + 2.2 * tilt + .010, .066
    b.add(cone((0, y + 1.3 * tilt, .045), .0270 * plump, (0, hy, hz), .0225, .014), cone((0, hy + .002, hz), .0228, (0, hy, hz + .011), .0190, .008))
    b.add(cut((.0210, hy + .004, hz + .010), (-.3, 0, 1), (1, .1, .1), (.0060, .0030, .0052), .002))
    b.eye((.0172, hy + .004, hz + .0100), .0048)
    tip = hz + .027 + .022 * beak
    b.part(5, cone((0, hy + .0015, hz + .020), .0062 * thin, (0, hy + .0005 - .35 * curve, (hz + .020 + tip) / 2), .0040 * thin, .002), cone((0, hy + .0005 - .35 * curve, (hz + .020 + tip) / 2), .0040 * thin, (0, hy - .0025 - curve, tip), .0009, .002))
    long = .072 * long_tail
    b.add(leaf((0, y - .9 * tilt - .002, -.085 - .55 * long), (0, -.10 - 2 * tilt, -1), (0, 1, 0), (long, .0032, .0165 if not flies else .0240), .006))
    if crest:
        for n in range(6):
            a = -.95 + .36 * n if flies is False else -1.9 + .12 * n
            b.add(leaf((0, hy + .016 + .019 * math.cos(a), hz - .002 + .024 * math.sin(a)), (0, math.cos(a), math.sin(a)), (1, 0, 0), (.0250, .0016, .0044), .003))
    if flies:
        for n in range(3):              # arm, then the hand with its long feathers
            pass
        b.add(leaf((.060, y + .020, .010), (1, .05, .05), (0, 1, 0), (.052, .0050, .0330), .008), leaf((.122, y + .022, .000), (1, .02, -.20), (0, 1, 0), (.052, .0032, .0270), .006), leaf((.158, y + .022, -.014), (1, 0, -.55), (0, 1, 0), (.046, .0022, .0140), .004))
        for n in range(6):              # the ends of the flight feathers, apart from each other
            a = -.35 - .22 * n
            b.add(leaf((.172 - .013 * n, y + .0215, -.020 - .006 * n), (1, 0, 1.6 * a), (0, 1, 0), (.036, .0014, .0052), .002))
        b.bones = {"front": (y + .020, .010), "hind": (y, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (hy, .05), "reach": .03, "tail": (y, -.09)}
    else:
        b.add(leaf((.0320 * plump, y + .008, -.016), (-.10, -.22, -1), (1, .12, 0), (.0600, .0058, .0245), .006), leaf((.0250 * plump, y - .002, -.062), (-.18, -.20, -1), (1, .25, 0), (.0420, .0034, .0110), .004))
        for z in (.002,):
            b.part(5, cone((.0125, y - .024, z), .0042, (.0135, .030 * legs, z - .008), .0021, .003), cone((.0135, .030 * legs, z - .008), .0019, (.0140, .0040, z + .004), .0016, .001),
                   *(cone((.0140, .0036, z + .004), .0015, (.0140 + .0095 * math.sin(a), .0018, z + .004 + .0190 * math.cos(a)), .0009, .001) for a in (-.45, 0., .45, math.pi)))
        b.bones = {"front": (0, 0), "hind": (0, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (hy - .012, .050), "reach": .03, "tail": (y, -.09)}
    return b


BIRDS = {"thrush": {}, "jay": {"beak": 1.05, "thin": 1.25, "plump": 1.06, "long_tail": 1.20}, "kingfisher": {"beak": 2.3, "thin": 1.15, "plump": 1.02, "long_tail": .50, "legs": .7},
         "weaver": {"beak": .72, "thin": 1.45, "plump": 1.04, "long_tail": .72}, "hoopoe": {"beak": 2.5, "thin": .80, "plump": .92, "crest": True, "long_tail": 1.1, "curve": .007}}


def stork(flies):
    """High on its legs; flying, the neck ahead and the legs behind."""
    b, y = Body((-.26, .52), None, .0075, .0030), .205
    b.add(cone((0, y + .004, .030), .0330, (0, y, -.020), .0335, .015), cone((0, y, -.020), .0325, (0, y - .004, -.072), .0170, .015))
    neck = [(0, y + .010, .052), (0, y + .012, .095), (0, y + .014, .135)] if flies else [(0, y + .014, .050), (0, y + .052, .072), (0, y + .098, .070), (0, y + .128, .076)]
    b.add(*(cone(p, .0225 - .0045 * n, q, .0180 - .0035 * n, .014) for n, (p, q) in enumerate(zip(neck, neck[1:]))))
    hy, hz = neck[-1][1] + .004, neck[-1][2] + .006
    b.add(cone((0, hy, hz), .0155, (0, hy - .001, hz + .012), .0125, .008))
    b.eye((.0120, hy + .003, hz + .0085), .0030)
    b.part(5, cone((0, hy - .001, hz + .018), .0066, (0, hy - .006, hz + .062), .0038, .002), cone((0, hy - .006, hz + .062), .0038, (0, hy - .013, hz + .112), .0008, .002))
    b.add(leaf((0, y - .004, -.095), (0, -.10, -1), (0, 1, 0), (.030, .0042, .0190), .006))
    if flies:
        b.add(leaf((.062, y + .016, .012), (1, .05, .05), (0, 1, 0), (.058, .0052, .0370), .008), leaf((.130, y + .018, .004), (1, .02, -.10), (0, 1, 0), (.058, .0034, .0330), .006), leaf((.172, y + .018, -.004), (1, 0, -.25), (0, 1, 0), (.040, .0024, .0230), .005))
        for n in range(7):              # the fingers of the wing
            a = -.10 - .17 * n
            b.add(leaf((.204 - .008 * n, y + .0175, .012 - .0090 * n), (1, 0, 1.3 * a), (0, 1, 0), (.036, .0015, .0046), .002))
        b.part(5, *(cone((.008, y - .010, -.075), .0036, (.008, y - .012, -.165), .0026, .002) for _ in (0,)), cone((.008, y - .012, -.165), .0026, (.008, y - .014, -.225), .0020, .002))
        b.bones = {"front": (y + .016, .012), "hind": (y, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (hy, .05), "reach": .06, "tail": (y, -.09)}
    else:
        b.add(leaf((.0300, y + .006, -.022), (-.10, -.16, -1), (1, .12, 0), (.0680, .0060, .0270), .006), leaf((.0200, y - .006, -.082), (-.14, -.20, -1), (1, .25, 0), (.0340, .0040, .0130), .004))
        b.part(5, cone((.0130, y - .026, -.006), .0050, (.0135, .105, -.012), .0030, .003), cone((.0135, .105, -.012), .0036, (.0140, .100, -.011), .0036, .002), cone((.0140, .100, -.011), .0028, (.0145, .005, -.004), .0023, .002),
               *(cone((.0145, .0045, -.004), .0022, (.0145 + .012 * math.sin(a), .0022, -.004 + .026 * math.cos(a)), .0011, .001) for a in (-.45, 0., .45, math.pi)))
        b.bones = {"front": (0, 0), "hind": (0, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (y + .030, .055), "reach": .05, "tail": (y, -.09)}
    return b


# --- frog and fish

def frog():
    b = Body((-.12, .22), None, 0., .0026)
    b.add(cone((0, .030, -.022), .0200, (0, .036, .012), .0235, .012), cone((0, .036, .012), .0220, (0, .038, .036), .0150, .012), cone((.008, .037, .034), .0130, (.004, .034, .048), .0085, .010), cone((.0145, .054, .024), .0078, (.0140, .053, .028), .0072, .006))
    b.add(cone((.018, .026, -.030), .0115, (.046, .030, .002), .0088, .006), cone((.046, .030, .002), .0080, (.040, .010, -.036), .0050, .005), cone((.040, .006, -.036), .0045, (.052, .005, -.002), .0035, .003),
          cone((.019, .026, .020), .0075, (.034, .016, .018), .0052, .005), cone((.034, .016, .018), .0048, (.031, .004, .030), .0036, .004))
    for n in range(3):
        b.add(cone((.052, .0035, -.002), .0026, (.052 + .012 * (n - .6), .0022, .018), .0015, .003), cone((.031, .0030, .030), .0024, (.031 + .008 * (n - 1), .0020, .043), .0014, .003))
    b.add(cut((.008, .0300, .052), (.6, 0, 1), (0, 1, 0), (.024, .0009, .010), .002))
    b.eye((.0172, .0555, .0275), .0062)
    b.bones = {"front": (0, 0), "hind": (0, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (1., 1.), "reach": .1, "tail": (0, -1.)}
    return b


def fish():
    b = Body((-.22, .42), None, 0., .0042)
    tail(b, [(0, .060, .135), (0, .060, .095), (0, .060, .030), (0, .060, -.050), (0, .060, -.115)], (.010, .0220, .0290, .0235, .0095), .012)
    b.add(cone((0, .074, .070), .014, (0, .080, -.030), .012, .02), cone((0, .046, .060), .014, (0, .044, -.030), .010, .02))
    b.add(leaf((0, .060, -.158), (0, .9, -.5), (1, 0, 0), (.040, .0018, .0150), .004), leaf((0, .060, -.158), (0, -.9, -.5), (1, 0, 0), (.040, .0018, .0150), .004), leaf((0, .100, -.008), (0, .5, -1), (1, 0, 0), (.032, .0018, .0150), .004),
          leaf((0, .088, -.085), (0, .6, -1), (1, 0, 0), (.012, .0018, .0060), .004), leaf((.027, .044, .060), (.8, -.35, -1), (.5, 1, 0), (.026, .0016, .0090), .003), leaf((.008, .030, -.020), (.4, -.8, -1), (1, .3, 0), (.020, .0016, .0080), .003), leaf((0, .034, -.070), (0, -.8, -1), (1, 0, 0), (.020, .0016, .0090), .003))
    b.add(cut((0, .0545, .140), (0, -.1, 1), (0, 1, 0), (.020, .0010, .012), .002))
    b.eye((.0150, .067, .110), .0062)
    b.bones = {"front": (0, 0), "hind": (0, 0), "knee": (0, 0), "hock": (0, 0), "belly": -1., "neck": (1., 1.), "reach": .1, "tail": (.06, .02)}
    return b


ALL = {"deer": deer, "stag": stag, "gazelle": gazelle, "goat": goat, "fox": fox, "lynx": lynx, "jackal": jackal, "genet": genet, "rabbit": rabbit, "hare": hare, "coypu": coypu, "warthog": warthog,
       **{name: lambda name=name: bird(False, **BIRDS[name]) for name in BIRDS}, **{name + "_fly": lambda name=name: bird(True, **BIRDS[name]) for name in BIRDS},
       "frog": frog, "trout": fish, "tilapia": fish, "carp": fish,
       # the numbers of the shader follow this order: what is new comes last
       "horse": horse, "wolf": wolf, "marmot": marmot, "stork": lambda: stork(False), "stork_fly": lambda: stork(True)}
