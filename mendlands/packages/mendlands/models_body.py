"""The inhabitants, each a single mesh standing with the arms down, looking towards +z. The shader bends it at its joints, see shader_people.py:
every triangle carries the number of its bone, in the tens of 32 of its second uv."""
from array import array
import math

from .models_people import straw_hat, yellow_hat
from .shapes import Shape

# metres: height of the hips, from the hips to the neck and to the shoulders, half width of the hips and of the shoulders, bones
HIP, NECK, SHOULDER = .92, .60, .445
HIPS, SHOULDERS = .088, .190
THIGH, UPPER_ARM = .44, .30
JOINT = .02                 # metres from the hips down to the joint of the legs
TORSO, HEAD, LEGS, SHINS, ARMS, FOREARMS = 0, 1, 2, 4, 6, 8      # bones; the last four: the left one, then the right one
APART = 32                  # between two bones in the uv
LARGER = 1.13               # of the head, for the faces to be read from afar


class Body:
    """Gathers the parts with their bones."""

    def __init__(self):
        self.vertices = array("f")

    def add(self, shape, bone, below=None, then=None):
        """The triangles of a shape. Those whose middle is under the height `below` belong to the bone `then`."""
        v = shape.vertices
        for n in range(0, len(v), 24):
            number = then if below is not None and (v[n + 1] + v[n + 9] + v[n + 17]) / 3 < below else bone
            for k in (n, n + 8, n + 16):
                self.vertices.extend(v[k:k + 7])
                self.vertices.append(v[k + 7] + APART * number)


def body(look, hat=True, headless=False):
    """Somebody, from (jacket, trousers, skin, hair, its style, hat), see people.LOOKS."""
    jacket, trousers, skin, hair, style, cap = look
    made = Body()
    made.add(torso(jacket, trousers, skin), TORSO)
    for k, side in enumerate((-1, 1)):
        made.add(leg(trousers, side), LEGS + k, HIP - JOINT - THIGH, SHINS + k)
        made.add(arm(jacket, skin, side), ARMS + k, HIP + SHOULDER - UPPER_ARM, FOREARMS + k)
    if not headless:
        made.add(head(skin, hair, style, cap if hat else None), HEAD)
    return made


def torso(jacket, trousers, skin):
    """Trousers and belt, an open jacket on a shirt, the neck."""
    shape, y = Shape(), HIP
    shape.loft((0, y, 0), ((-.150, .060, .070), (-.125, .120, .100), (-.08, .158, .118), (-.02, .170, .126), (.04, .162, .120)), trousers, sides=24, square=.88)
    shape.loft((0, y + .015, 0), ((0, .165, .123), (.035, .164, .122)), "leather", sides=24, square=.88)
    shape.box((0, y + .032, .124), (.05, .035, .012), "steel")
    shape.loft((0, y, 0), ((-.045, .176, .131), (-.03, .180, .134), (.04, .172, .128), (.14, .162, .118), (.26, .180, .127, 0, .003), (.36, .198, .130, 0, .003), (.42, .206, .122),
                           (.460, .200, .110, 0, -.003), (.490, .172, .096, 0, -.005), (.515, .128, .080, 0, -.006), (.535, .086, .068, 0, -.006), (.550, .064, .060, 0, -.005)),
               jacket, sides=30, square=.90, pleats=.006)
    shape.loft((0, y, .013), ((.05, .030, .117), (.10, .036, .111), (.26, .046, .123), (.37, .053, .125), (.45, .052, .108), (.50, .057, .083), (.555, .054, .058)), "shirt", sides=18)
    for side in (-1, 1):
        for up, z in ((.08, .121), (.20, .121), (.32, .129)):
            shape.box((side * (.024 + .05 * up), y + up, z), (.013, .125, .011), jacket, (0, .05 if up > .1 else -.06, side * -.03), .82)
        shape.box((side * .060, y + .515, .062), (.088, .052, .017), jacket, (side * .5, -.75, side * .5), 1.12)
        shape.box((side * .110, y + .33, .125), (.078, .086, .012), jacket, (side * .25, -.04, 0), 1.1)
        shape.box((side * .108, y + .366, .132), (.083, .023, .010), jacket, (side * .25, -.04, 0), .86)
        shape.turned((side * .100, y + .360, .139), ((.007, 0), (.004, .004)), "leather", (0, math.pi / 2, 0), 8)
        shape.box((side * .116, y + .07, .119), (.092, .10, .012), jacket, (side * .25, .06, 0), 1.08)
    return shape.loft((0, y + .49, -.004), ((0, .060, .060), (.05, .053, .056), (.09, .050, .055, 0, .003), (.135, .050, .055, 0, .008)), skin, sides=18)


def leg(trousers, side):
    """In one piece from the groin to the ankle, then the boot."""
    shape, x = Shape(), side * HIPS
    shape.loft((x, 0, 0), ((.115, .054, .060, 0, -.006), (.128, .063, .068, 0, -.008), (.17, .066, .071, 0, -.009), (.28, .064, .070, 0, -.010), (.38, .063, .070, 0, -.005), (.44, .066, .073, 0, .001), (.48, .068, .074, 0, .002),
                           (.54, .069, .075, 0, .001), (.64, .076, .084), (.76, .085, .096), (.86, .088, .104), (.93, .080, .100), (.965, .055, .075)), trousers, sides=22, pleats=.012, seed=3 + side)
    foot = HIP - JOINT - THIGH
    shape.loft((x, foot, 0), ((-.42, .048, .060, 0, .0), (-.37, .052, .060, 0, -.004), (-.31, .058, .062, 0, -.006), (-.285, .060, .064, 0, -.006), (-.275, .054, .058, 0, -.006)), "leather", sides=20)
    shape.loft((x, foot - .402, .058), ((-.130, .034, .022), (-.105, .049, .042), (-.02, .046, .050), (.05, .048, .046), (.11, .054, .042), (.155, .044, .032, 0, .006), (.172, .020, .015, 0, .010)), "leather", (0, math.pi / 2, 0), 20, 1.08, square=.86)
    shape.loft((x, foot - .450, .058), ((-.130, .040, .013), (-.105, .052, .015), (.03, .049, .014), (.11, .057, .015), (.158, .046, .013), (.176, .024, .011)), "sole", (0, math.pi / 2, 0), 20, square=.86)
    for n in range(4):
        shape.box((x, foot - .332 - .021 * n, .056 + .010 * n), (.050, .006, .008), "rope", (.16 * (n % 2 * 2 - 1), 0, 0))
    return shape


def arm(jacket, skin, side):
    """The sleeve in one piece, rolled up on the forearm, then the hand."""
    shape, x, y = Shape(), side * SHOULDERS, HIP + SHOULDER
    shape.loft((x, y, 0), ((-.425, .042, .044), (-.420, .049, .051), (-.392, .050, .052), (-.380, .046, .048), (-.335, .046, .048), (-.300, .047, .050), (-.265, .048, .050), (-.18, .049, .054), (-.08, .052, .060), (-.01, .053, .066, -side * .003),
                           (.022, .047, .062, -side * .009), (.042, .036, .050, -side * .018), (.054, .020, .030, -side * .026), (.058, .006, .010, -side * .030)), jacket, sides=22, pleats=.010, seed=7 + side)
    y -= UPPER_ARM
    shape.loft((x, y, 0), ((-.270, .021, .027), (-.235, .023, .029), (-.17, .031, .034), (-.10, .037, .039)), skin, sides=18)
    shape.loft((x, y - .255, .003), ((-.088, .013, .034), (-.062, .017, .043), (-.025, .018, .040), (.004, .019, .028)), skin, sides=16)
    for n in range(4):
        z = -.025 + .0185 * n
        low = -.368 + .004 * abs(n - 1.5)
        shape.bar((x, y - .333, z), (x - side * .008, y + low, z), .0095, skin, 9)
        shape.bar((x - side * .008, y + low, z), (x - side * .031, y + low - .014, z), .009, skin, 9, end=.007)
    return shape.bar((x, y - .268, .021), (x - side * .012, y - .322, .050), .0125, skin, 9, end=.009)


def head(skin, hair, style, hat):
    """A round face with full cheeks, dark eyes and a slight smile. The size of the drawing is that of the bones, then it grows a little."""
    shape = Shape()
    shape.loft((0, 0, .010), ((-.004, .022, .024, 0, .022), (.006, .044, .046, 0, .021), (.028, .063, .066, 0, .015), (.060, .077, .080, 0, .008), (.095, .083, .088, 0, .003), (.130, .084, .091, 0, .0),
                              (.165, .081, .090, 0, -.003), (.198, .069, .078, 0, -.007), (.224, .046, .053, 0, -.010), (.238, .018, .022, 0, -.011), (.241, .003, .004, 0, -.011)), skin, sides=30)
    shape.loft((0, .083, .097), ((-.014, .008, .006), (-.007, .0150, .0130), (.003, .0155, .0135), (.014, .0105, .010, 0, -.002), (.034, .007, .006, 0, -.007)), skin, sides=14, tone=1.05)
    # the mouth: a line which goes up at both ends
    smile = [(.0062 * k, .0475 + .00042 * k * k, .0960 - .00062 * k * k) for k in range(-4, 5)]
    for a, b in zip(smile, smile[1:]):
        shape.bar(a, b, .0026, "lips", 6, .85)
    for side in (-1, 1):
        shape.loft((side * .041, .070, .0560), ((-.030, .010, .010), (-.016, .026, .0235), (.002, .030, .0265), (.018, .020, .0190), (.028, .008, .008)), skin, sides=18, tone=1.05)
        shape.loft((side * .0325, .110, .0905), ((-.0135, .003, .003), (-.009, .0082, .0058), (0, .0105, .0068), (.009, .0085, .0058), (.0135, .003, .003)), "eye", (side * .30, 0, 0), 14)
        shape.loft((side * .0325 + .0032, .1145, .0968), ((-.0024, .0010, .001), (0, .0025, .0016), (.0024, .0010, .001)), "shirt", (side * .30, 0, 0), 7, 1.35)
        # upper lid, then the brow, higher outside: a kind look
        shape.loft((side * .0325, .1215, .0880), ((-.004, .0125, .0090), (.002, .0135, .0085), (.008, .010, .005)), skin, (side * .30, 0, 0), 12, .93)
        brow = [(side * (.018 + .0092 * k), .1365 + .0042 * math.sin(.9 * k + .35), .0970 - .0016 * k * k) for k in range(4)]
        for k, (a, b) in enumerate(zip(brow, brow[1:])):
            shape.bar(a, b, .0040 - .0005 * k, hair, 7, end=.0036 - .0006 * k)
        shape.loft((side * .083, .092, .002), ((-.024, .005, .010), (-.012, .009, .016), (.006, .012, .019), (.020, .009, .015), (.026, .004, .007)), skin, (side * .25, 0, 0), 12, .96)
    shape.loft((0, 0, -.010), ((.050, .058, .046, 0, -.040), (.085, .084, .066, 0, -.031), (.120, .0915, .080, 0, -.022), (.150, .0925, .094, 0, -.011), (.178, .091, .1035, 0, -.004),
                               (.208, .079, .095, 0, -.004), (.236, .053, .065, 0, -.007), (.252, .022, .028, 0, -.009), (.256, .004, .005, 0, -.010)), hair, sides=28, rough=.012, pleats=.022)
    if not hat:                     # a fringe on one side
        for n in range(7):
            x = -.058 + .0185 * n
            shape.loft((x, .176, .076 - 3.2 * x * x), ((-.024 + .004 * (n * 3 % 4), .005, .004, .006, .008), (-.008, .012, .009, .003, .006), (.012, .015, .012), (.030, .012, .012, -.002, -.012)), hair, (0, 0, .10), 9, 1. + .05 * (n % 3))
    if style == "tail":
        shape.loft((0, .150, -.115), ((-.22, .008, .008, 0, -.040), (-.16, .026, .023, 0, -.052), (-.07, .034, .031, 0, -.044), (.0, .024, .024, 0, -.012), (.022, .010, .012)), hair, sides=16, pleats=.09)
        shape.turned((0, .148, -.122), ((.025, 0), (.028, .008), (.025, .017)), "can", sides=14)
    elif style == "bun":
        shape.turned((0, .150, -.122), ((.010, -.038), (.036, -.022), (.046, 0), (.038, .024), (.012, .040)), hair, (0, .5, 0), 18, pleats=.07)
    elif style == "beard":
        shape.loft((0, 0, .012), ((-.024, .022, .022, 0, .030), (-.012, .044, .044, 0, .024), (.008, .062, .062, 0, .018), (.034, .0745, .0735, 0, .0095), (.058, .0815, .0735, 0, .003), (.078, .0845, .064, 0, -.006), (.092, .082, .052, 0, -.012)), hair, sides=26, rough=.02, pleats=.02)
        for side in (-1, 1):        # moustache
            shape.bar((side * .003, .0615, .1035), (side * .030, .0545, .0925), .0068, hair, 9, end=.0030)
        for a, b in zip(smile[2:6], smile[3:7]):
            shape.bar((a[0], a[1] - .002, a[2] + .003), (b[0], b[1] - .002, b[2] + .003), .0030, "lips", 6, .9)
    if hat == "straw":
        straw_hat(shape)
    elif hat == "yellow":
        yellow_hat(shape)
    found = Shape()
    v = shape.vertices
    for n in range(0, len(v), 8):
        found.vertices.extend((LARGER * v[n], HIP + NECK + LARGER * v[n + 1], LARGER * v[n + 2], *v[n + 3:n + 8]))
    return found
