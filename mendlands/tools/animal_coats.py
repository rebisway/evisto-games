"""The coats of the animals, painted for make_animals.py: two pictures of each, seen from its side and from above. Colours are red, green, blue from 0 to 255."""
import math

from PIL import Image

import animal_shapes as shapes

SIDE, COLUMNS = 384, 5              # pixels of a picture from the side, as wide as high; that from above is half as high. Columns of the sheet


def grid(i, j, seed):
    n = (i * 374761393 + j * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = (n ^ n >> 13) * 1274126177 & 0xFFFFFFFF
    return ((n ^ n >> 16) & 0xFFFF) / 65535


def noise(x, y, seed=0):
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (grid(i, j, seed) * (1 - u) + grid(i + 1, j, seed) * u) * (1 - v) + (grid(i, j + 1, seed) * (1 - u) + grid(i + 1, j + 1, seed) * u) * v


def cloud(x, y, seed=0):
    return .55 * noise(x, y, seed) + .29 * noise(2.1 * x, 2.1 * y, seed + 1) + .16 * noise(4.3 * x, 4.3 * y, seed + 2)


def step(a, b, x):
    t = min(1., max(0., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t


def spots(x, y, size, seed, large=.36, rough=.25):
    """How much a point is in one of the spots which are spread over cells."""
    i, j, best = math.floor(x / size), math.floor(y / size), 0.
    for a in (i - 1, i, i + 1):
        for b in (j - 1, j, j + 1):
            cx, cy = (a + .5 + .5 * (grid(a, b, seed) - .5)) * size, (b + .5 + .5 * (grid(a, b, seed + 7) - .5)) * size
            r = large * size * (.7 + .6 * grid(a, b, seed + 3))
            d = math.hypot(x - cx, y - cy) + rough * size * (noise(5 * x / size, 5 * y / size, seed + 9) - .5)
            best = max(best, step(r, .72 * r, d))
    return best


class Place:
    """A point of a coat. `high` goes from the belly, 0, to the back, 1; `top` tells that it is seen from above, `x` being then its distance to the middle."""

    def __init__(self, bones, span, x, y, z, top):
        self.x, self.y, self.z, self.top = x, y, z, top
        self.belly, self.neck = bones["belly"], bones["neck"]
        self.back = bones["tail"][0] + .03 * (bones["belly"] > .1)
        self.high = (y - self.belly) / max(.01, self.back - self.belly)
        self.a, self.b = z, (x if top else y)           # for the patterns


def hoofed(p, back, flank, under, legs, rump, face, nose, chin):
    """The coat of a deer: lighter and lighter from the back to the belly."""
    wave = .16 * (cloud(9 * p.z, 9 * p.b, 3) - .5)
    color = mix(under, flank, step(-.08, .30, p.high + wave))
    color = mix(color, back, step(.45, 1.02, p.high + wave))
    if p.y < p.belly:
        color = mix(legs, color, step(.80, 1.02, p.y / p.belly))
        color = mix(color, under, .35 * step(.1, .0, abs(p.z % .5 - .25)))
    if rump:
        away = math.hypot((p.z + .405) / .075, (p.y - p.back + .085) / .115)
        color = mix(color, rump, step(1.15, .85, away + .25 * wave) * (not p.top))
    ahead = p.z - p.neck[1]
    if ahead > .10 and p.y > p.neck[0]:
        color = mix(color, face, .7 * step(.17, .30, ahead))
        tip = p.nose
        color = mix(color, chin, step(-.012, -.030, p.y - tip[0]) * step(tip[1] - .09, tip[1] - .03, p.z))
        color = mix(color, nose, step(tip[1] - .020, tip[1] - .008, p.z))
        d = math.hypot(p.z - p.eye[1], p.y - p.eye[0])
        color = mix(color, mix(nose, face, .3), step(.030, .016, d))
    if p.y < .050:
        color = mix((44, 36, 31), color, step(.036, .046, p.y))
    return color


def deer(p):
    color = hoofed(p, (124, 76, 43), (162, 103, 60), (203, 168, 128), (158, 108, 68), (238, 230, 216), (132, 104, 82), (26, 22, 21), (232, 224, 210))
    return mix(color, (74, 50, 36), .35 * step(.012, .0, p.x) * p.top)


def stag(p):
    color = hoofed(p, (92, 56, 34), (128, 80, 48), (146, 112, 82), (88, 62, 46), (216, 186, 140), (104, 78, 60), (24, 20, 19), (176, 156, 134))
    mane = step(.02, .12, p.z - p.neck[1] + .05) * step(.34, .20, p.z - p.neck[1]) * step(.95, .55, p.high)
    return mix(color, mix((70, 50, 38), (112, 86, 64), cloud(60 * p.z, 9 * p.b, 5)), .8 * mane)


def gazelle(p):
    color = hoofed(p, (184, 130, 76), (212, 162, 104), (248, 242, 230), (216, 172, 120), (250, 246, 238), (196, 142, 92), (30, 24, 22), (246, 240, 228))
    if not p.top and p.y > p.belly * .84:
        ends = step(-.37, -.29, p.z) * step(p.neck[1] + .05, p.neck[1] - .05, p.z)
        plain = color
        line = .30 + .10 * math.sin(4.2 * p.z + .8) + .05 * (cloud(14 * p.z, 2, 4) - .5)
        color = mix((250, 245, 234), color, step(line - .15, line - .11, p.high))
        color = mix(color, (62, 40, 28), .94 * step(line - .15, line - .10, p.high) * step(line + .11, line + .05, p.high))
        color = mix(plain, color, ends * step(p.belly * .84, p.belly * .98, p.y))
    ahead = p.z - p.neck[1]
    if ahead > .17 and p.y > p.neck[0]:             # a dark line from the eye to the nose, a pale one above
        slope = p.eye[0] - .50 * (p.z - p.eye[1])
        ahead_ = step(p.eye[1] - .01, p.eye[1] + .01, p.z)
        color = mix(color, (70, 44, 30), .85 * ahead_ * step(.014, .006, abs(p.y - slope + .006)))
        color = mix(color, (250, 242, 226), .85 * ahead_ * step(.014, .006, abs(p.y - slope - .016)))
        color = mix(color, (30, 24, 22), step(p.nose[1] - .020, p.nose[1] - .008, p.z))
    return color


def goat(p):
    color = hoofed(p, (126, 98, 70), (158, 130, 98), (206, 190, 164), (176, 156, 128), None, (122, 96, 74), (34, 28, 26), (92, 68, 52))
    color = mix(color, (48, 34, 27), .92 * step(.030, .014, p.x + .008 * noise(40 * p.z, 1)) * p.top)
    if not p.top:
        shoulder = step(.060, .008, abs(p.z - .17 - .05 * (p.high - .5)) + .03 * (cloud(30 * p.z, 30 * p.y, 7) - .5)) * step(.15, .75, p.high)
        color = mix(color, (62, 44, 33), .6 * shoulder)
        color = mix(color, (54, 40, 32), .85 * step(.03, -.05, p.high) * step(.02, .0, abs(p.y - p.belly) - .05) * step(-.2, .0, p.z))
        if p.y < p.belly * .82 and p.y > .05:
            color = mix(color, (50, 38, 31), .8 * step(.25, .5, cloud(2, 18 * p.y, 8)) * step(.14, .30, p.z))
        if p.y < p.nose[0] - .035 and p.z > p.nose[1] - .12:
            color = (58, 42, 33)
    return color


def hunter(p, back, flank, under, legs, face, cheek):
    wave = .22 * (cloud(22 * p.z, 22 * p.b, 3) - .5)
    color = mix(under, flank, step(.02, .34, p.high + wave))
    color = mix(color, back, step(.55, 1.05, p.high + wave))
    if p.y < p.belly:
        color = mix(legs, color, step(.55, .95, p.y / p.belly + .5 * wave))
    ahead = p.z - p.neck[1]
    if ahead > .03 and p.y > p.neck[0] - .01:
        color = mix(color, face, step(.05, .09, ahead))
        low = p.eye[0] - .012 - .22 * (p.z - p.eye[1])
        color = mix(color, cheek, step(.003, -.007, p.y - low + .006 * wave) * step(.06, .09, ahead))
        color = mix(color, cheek, .0)
        color = mix(color, (42, 30, 25), .8 * step(.0085, .0045, math.hypot((p.z - p.eye[1] - .006) * .55, p.y - p.eye[0] + .002)))
        color = mix(color, (24, 20, 20), step(p.nose[1] - .010, p.nose[1] - .004, p.z))
    elif not p.top and p.y > p.belly * .9:            # the throat
        color = mix(color, cheek, .9 * step(.35, .05, p.high + wave) * step(-.10, -.01, ahead) * step(p.belly * .9, p.belly * 1.08, p.y))
    return color


def fox(p):
    color = hunter(p, (164, 76, 32), (204, 110, 48), (226, 214, 198), (30, 24, 23), (206, 112, 50), (246, 240, 230))
    if p.y < p.belly:
        color = mix((28, 22, 22), color, step(.42, .70, p.y / p.belly + .15 * cloud(40 * p.z, 40 * p.y)))
    if p.z < -.20:
        color = mix(mix((176, 88, 40), (96, 58, 38), .7 * cloud(30 * p.z, 50 * p.b, 6)), color, step(-.25, -.20, p.z))
        color = mix((248, 242, 232), color, step(-.515, -.480, p.z + .03 * (noise(90 * p.b, 30 * p.z) - .5)))
    if p.y > p.eye[0] + .050:
        color = mix(color, (44, 32, 28), .85 * step(.050, .075, p.y - p.eye[0]))
    return color


def jackal(p):
    color = hunter(p, (116, 92, 68), (196, 146, 92), (228, 204, 168), (194, 138, 84), (190, 134, 82), (240, 228, 206))
    saddle = step(.48, .66, p.high + .30 * (cloud(40 * p.z, 26 * p.b, 9) - .5)) * step(.20, .12, p.z) * step(-.27, -.20, p.z)
    hairs = noise(34 * p.z, 420 * p.b, 12)
    color = mix(color, mix((38, 33, 32), (196, 188, 176), step(.60, .85, hairs)), .92 * saddle)
    if p.z < -.20 and p.y < p.belly * .55:
        color = mix((30, 26, 26), color, step(.085, .17, p.y))
    return color


def lynx(p):
    color = hunter(p, (146, 116, 84), (186, 156, 118), (238, 230, 216), (194, 166, 130), (180, 148, 112), (246, 240, 230))
    if p.y > .06:
        dark = spots(p.a, p.b, .040, 21, .30) * (1 - .8 * step(.32, .02, p.high)) * step(.24, .17, p.z - p.neck[1] + .1)
        color = mix(color, (62, 44, 34), .85 * dark)
    if p.z < -.285:
        color = (30, 25, 24)
    ahead = p.z - p.neck[1]
    if ahead > .06:
        color = mix(color, (70, 52, 42), .65 * step(.50, .72, noise(260 * (p.y + .3 * p.z), 14 * p.z, 5)) * step(.01, .03, abs(p.y - p.eye[0])))
    return color


def genet(p):
    color = hunter(p, (150, 132, 104), (190, 174, 144), (222, 212, 192), (150, 130, 104), (164, 146, 118), (244, 238, 226))
    if p.z > -.205:
        if p.top:
            dark = max(step(.0075, .0045, p.x), spots(p.z, p.x + .006, .030, 23, .33))
        else:
            row = (p.high + .05) / .24
            k = math.floor(row)
            c = (p.z / .030 + .5 * k) % 1
            dark = step(.34, .24, math.hypot(c - .5, .62 * (row - k - .5))) * step(.0, .15, p.high) * step(.18, .12, p.z - .02)
        color = mix(color, (48, 38, 32), .9 * dark * step(p.belly * .45, p.belly * .7, p.y))
    else:
        ring = .5 + .5 * math.sin((p.z + .205) * 132)
        color = mix((206, 192, 166), (42, 34, 30), step(.38, .60, ring + .10 * step(-.45, -.62, p.z)))
    ahead = p.z - p.neck[1]
    if ahead > .09:
        color = mix(color, (52, 42, 36), .8 * step(.030, .018, math.hypot((p.z - p.nose[1] + .030) * .8, p.y - p.nose[0] - .010)))
        color = mix(color, (250, 246, 238), .9 * step(.0075, .004, math.hypot(p.z - p.eye[1] - .002, p.y - p.eye[0] + .013)))
        color = mix(color, (24, 20, 20), step(p.nose[1] - .009, p.nose[1] - .004, p.z))
    return color


def hopper(p, back, flank, under, nape, ticks):
    """Each hair has bands: the coat is speckled."""
    wave = .2 * (cloud(40 * p.z, 40 * p.b, 3) - .5)
    color = mix(under, flank, step(-.12, .20, p.high + wave))
    color = mix(color, back, step(.45, 1.1, p.high + wave))
    speck = noise(300 * p.z, 620 * p.b, 15) * .6 + noise(150 * p.z, 260 * p.b, 16) * .4
    color = mix(color, ticks, .62 * step(.52, .74, speck) * step(.0, .3, p.high + (p.z > p.neck[1])))
    ahead = p.z - p.neck[1]
    color = mix(color, nape, .8 * step(.040, .010, math.hypot(ahead + .004, p.y - p.neck[0] - .035)))
    if ahead > .02:
        d = math.hypot((p.z - p.eye[1]) * .9, p.y - p.eye[0])
        color = mix(color, mix(under, flank, .25), .75 * step(.018, .012, d) * step(.006, .011, d))
        color = mix(color, under, .8 * step(-.014, -.024, p.y - p.eye[0]) * step(.01, .03, p.z - p.eye[1]))
    return color


def rabbit(p):
    color = hopper(p, (112, 92, 70), (146, 124, 98), (226, 218, 206), (164, 108, 64), (52, 42, 35))
    if p.z < -.145:
        color = mix((246, 243, 237), (92, 76, 60), step(.122, .136, p.y))
    return color


def hare(p):
    color = hopper(p, (134, 98, 62), (182, 140, 92), (240, 232, 218), (178, 116, 66), (58, 44, 34))
    if p.z < -.155:
        color = mix((246, 243, 237), (34, 28, 26), step(.145, .156, p.y))
    if p.y > p.eye[0] + .100:
        color = mix(color, (26, 22, 22), step(.104, .112, p.y - p.eye[0]))
    return color


def coypu(p):
    wave = cloud(26 * p.z, 26 * p.b, 3)
    color = mix((120, 84, 52), (78, 50, 32), step(.1, .9, p.high + .3 * (wave - .5)))
    color = mix(color, (166, 122, 74), .35 * step(.50, .85, noise(90 * p.z, 760 * p.b, 15)))
    if p.z < -.20 and p.y < .075:
        color = mix((92, 76, 66), (70, 58, 52), step(.4, .6, noise(260 * p.z, 2, 4)))
    if p.z > p.nose[1] - .030:
        color = mix(color, (226, 218, 206), .9 * step(p.nose[1] - .030, p.nose[1] - .014, p.z) * step(p.eye[0] + .004, p.eye[0] - .010, p.y))
    if p.y < .020:
        color = (96, 78, 68)
    return color


def warthog(p):
    wave = cloud(16 * p.z, 16 * p.b, 3)
    color = mix((122, 110, 99), (92, 82, 75), step(.1, 1., p.high + .5 * (wave - .5)))
    crack = abs(noise(70 * p.z, 110 * p.b, 8) - .5) + .5 * abs(noise(160 * p.z, 200 * p.b, 9) - .5)
    color = mix(color, (64, 55, 50), .55 * step(.10, .02, crack))
    color = mix(color, (150, 118, 90), .35 * step(.52, .72, cloud(8 * p.z, 8 * p.b, 14)))       # dried mud
    if p.z > .46:
        color = mix(color, (92, 66, 60), .8)
    if p.y < .034:
        color = (40, 34, 31)
    return color


def feathers(p, size, seed):
    """Small scales laid backwards: how much of an edge, and the tone of each."""
    row = p.b / size
    k = math.floor(row)
    c = p.z / (1.5 * size) + .5 * (k % 2)
    edge = abs((c % 1) - .5) * 2, row - k
    return step(.62, 1., math.hypot(edge[0], .8 * (1 - edge[1]))), grid(math.floor(c), k, seed)


def quills(p, flies):
    """The long feathers of a wing: (the line between two of them, the tone of each). Flying, they go out along x and back along z."""
    lane = (p.z * 1.0 + .10 * p.x) / .0062 if flies and p.x < .10 else (p.x + .9 * p.z) / .0092 if flies else (p.y + .30 * p.z) / .0052
    return step(.80, .98, abs((lane % 1) - .5) * 2), grid(math.floor(lane), 4, 3)


def plumed(p, flies, back, breast, head, wing, rump, size=.0062, edge=.16):
    """A bird, without its own marks; whether the point is on the wing."""
    low = step(.082, .066, p.y + .35 * (p.z if not flies else 0)) if not p.top else 0.
    color = mix(back, breast, low)
    line, tone = feathers(p, size, 6)
    color = mix(color, tuple(.62 * v for v in color), edge * line + .10 * tone)
    on = (p.top and p.x > .030) if flies else (not p.top and -.110 < p.z < .038 and .058 + .25 * (-p.z - .02) * (p.z < -.02) - .30 * p.z * 0 < p.y + .28 * p.z < .100 and p.z < .030)
    if on:
        line, tone = quills(p, flies)
        color = tuple((.86 + .22 * tone) * v for v in wing)
        color = mix(color, tuple(.45 * v for v in color), .65 * line)
    if p.z < -.085:
        color = rump
        color = mix(color, tuple(.5 * v for v in color), .6 * step(.8, .98, abs(((p.x if p.top else p.y) / .0048) % 1 - .5) * 2))
    if p.z > .045 and p.y > .088:
        color = mix(color, head, step(.045, .056, p.z))
    return color, on


def thrush(p, flies):
    color, on = plumed(p, flies, (124, 98, 68), (242, 230, 204), (116, 90, 62), (112, 84, 56), (116, 90, 62))
    if not on and not p.top and p.y + .35 * p.z < .084 and p.z > -.07:
        color = mix(color, (66, 46, 34), .9 * spots(p.z, p.y, .0095, 31, .30))
    return color


def jay(p, flies):
    color, on = plumed(p, flies, (184, 138, 116), (204, 164, 144), (190, 146, 124), (52, 44, 46), (30, 26, 28))
    if on:
        out = p.x if flies else -p.z
        if (flies and p.z > .004 and .055 < p.x < .120) or (not flies and -.035 < p.z < .012 and p.y < .088):       # the blue patch, barred
            bar = step(.35, .55, abs((out / .0034) % 1 - .5) * 2)
            color = mix((196, 224, 246), mix((38, 108, 206), (16, 24, 54), step(.5, .8, bar)), .25 + .75 * bar)
        elif (flies and .05 < p.x < .11 and p.z < -.010) or (not flies and -.085 < p.z < -.050 and p.y > .072):
            color = (240, 238, 234)
    elif -.088 < p.z < -.060:
        color = (244, 240, 234)
    if p.z > .050:
        color = mix(color, (28, 24, 26), .95 * step(.0085, .0050, math.hypot((p.z - .084) * .55, p.y - p.eye[0] + .013)))
        if p.top or p.y > p.eye[0] + .010:
            color = mix(color, (40, 32, 32), .6 * step(.55, .75, noise(30 * p.z, 900 * p.b, 3)))
    return color


def kingfisher(p, flies):
    color, on = plumed(p, flies, (22, 130, 206), (222, 116, 40), (20, 92, 150), (12, 84, 130), (18, 104, 190))
    if on:
        color = mix(color, (90, 190, 226), .9 * spots(p.z, p.b, .0070, 33, .20))
    elif p.top and p.x < .012 and p.z < .04:
        color = mix(color, (70, 196, 244), .85 * step(.012, .005, p.x))
    if p.z > .050 and not (p.top and p.x < .008):
        color = mix(color, (226, 118, 42), step(.008, .005, abs(p.y - p.eye[0] + .001)) * step(.100, .088, p.z) * step(.056, .064, p.z))
        color = mix(color, (246, 242, 234), step(.0085, .005, math.hypot(p.z - .056, p.y - p.eye[0] + .003)))
        color = mix(color, (246, 240, 228), step(-.010, -.014, p.y - p.eye[0]))
        if p.y > p.eye[0] + .009 or p.top:
            color = mix(color, (110, 200, 232), .8 * spots(p.z, p.b, .0055, 35, .22))
    return color


def weaver(p, flies):
    color, on = plumed(p, flies, (206, 176, 44), (246, 210, 46), (246, 202, 40), (112, 102, 44), (128, 118, 50))
    if on:
        line, _ = quills(p, flies)
        color = mix(color, (244, 222, 96), .75 * line)
    if p.z > .058:
        mask = step(.0235, .0200, math.hypot((p.z - .094), (p.y - p.eye[0] + .006)))
        color = mix(color, (22, 18, 18), mask * (not p.top) + .0)
    return color


def hoopoe(p, flies):
    color, on = plumed(p, flies, (212, 150, 100), (232, 184, 142), (222, 148, 88), (30, 26, 27), (30, 26, 28))
    if on or (not flies and p.top and p.z < .02):
        out = (p.x - .8 * p.z) if flies else (-p.z + .25 * p.y)
        color = mix((244, 240, 232), (28, 24, 26), step(.40, .52, abs((out / .0250) % 1 - .5) * 2))
    if -.135 < p.z < -.118:
        color = (246, 242, 236)
    if p.y > p.eye[0] + .036:
        color = mix((246, 226, 196), (24, 20, 22), step(.043, .047, math.hypot(p.y - p.eye[0], (p.z - .066) * .9)))
    return color


def frog(p):
    color = mix((224, 220, 176), (92, 142, 46), step(.024, .034, p.y + .006 * (noise(90 * p.z, 90 * p.b) - .5)))
    color = mix(color, (52, 74, 30), .85 * spots(p.a, p.b, .0135, 41, .30) * step(.026, .036, p.y))
    if p.top:
        color = mix(color, (196, 200, 92), .85 * step(.0026, .0012, p.x))
    elif p.z > .012 and abs(p.y - .046 - .1 * (p.z - .03)) < .004:
        color = mix(color, (60, 44, 28), .7)
    return color


def scales(p, size):
    row = p.b / size
    k = math.floor(row)
    c = p.z / size + .5 * (k % 2)
    return step(.70, 1., math.hypot(((c % 1) - .5) * 2, (row - k - .5) * 1.6) * .9), grid(math.floor(c), k, 5)


def swimmer(p, back, flank, under, size, edge):
    color = mix(under, mix(flank, back, step(.062, .086, p.y)), step(.036, .054, p.y))
    if p.top:
        color = back
    line, tone = scales(p, size)
    if -.118 < p.z < .070:
        color = mix(color, tuple(.55 * v for v in color), edge * line)
        color = tuple((.92 + .16 * tone) * v for v in color)
    if p.z > .078 and abs(math.hypot(p.z - .084, p.y - .060) - .022) < .0022 and p.z < .084:
        color = tuple(.6 * v for v in color)
    if p.z < -.120 or p.y > .090 or p.y < .030:
        color = mix(tuple(.85 * v for v in flank), tuple(.5 * v for v in flank), step(.5, .8, noise(40 * p.z, 420 * p.y)))
    return color


def trout(p):
    color = swimmer(p, (84, 82, 48), (170, 146, 84), (238, 226, 190), .0034, .18)
    color = mix(color, (40, 32, 26), .9 * spots(p.z, p.b, .0135, 51, .22) * step(.050, .060, p.y))
    return mix(color, (204, 62, 38), .9 * spots(p.z + .005, p.b + .003, .0200, 52, .15) * step(.046, .052, p.y) * step(.076, .070, p.y))


def tilapia(p):
    color = swimmer(p, (92, 98, 94), (158, 162, 152), (220, 214, 200), .0062, .42)
    return mix(color, (58, 60, 62), .5 * step(.35, .75, .5 + .5 * math.sin(150 * p.z)) * step(.044, .056, p.y) * (p.z < .07))


def carp(p):
    return swimmer(p, (104, 78, 36), (196, 148, 66), (238, 212, 156), .0078, .60)


def horse(p):
    """Dun, with a dark stripe along the back, dark legs and a pale muzzle."""
    wave = .14 * (cloud(9 * p.z, 9 * p.b, 3) - .5)
    color = mix((214, 184, 142), (186, 142, 92), step(-.10, .35, p.high + wave))
    color = mix(color, (168, 124, 78), step(.5, 1.05, p.high + wave))
    if p.top:
        color = mix(color, (58, 40, 30), .92 * step(.020, .010, p.x + .006 * noise(40 * p.z, 1)) * step(p.neck[1] + .30, p.neck[1] + .2, p.z))
    if p.y < p.belly:
        color = mix((56, 42, 34), mix((178, 136, 90), color, step(.92, 1.08, p.y / p.belly)), step(.48, .86, p.y / p.belly + .10 * (noise(30 * p.z, 30 * p.y) - .5)))
        if .30 < p.y / p.belly < .8:        # a few bars, as on the oldest horses
            color = mix(color, (70, 52, 40), .45 * step(.3, .6, math.sin(150 * p.y)))
    ahead = p.z - p.neck[1]
    if ahead > .12 and p.y > p.neck[0]:
        color = mix(color, (226, 206, 176), .9 * step(p.nose[1] - .085, p.nose[1] - .035, p.z))
        color = mix(color, (92, 74, 64), .8 * step(p.nose[1] - .022, p.nose[1] - .006, p.z))
        d = math.hypot(p.z - p.eye[1], p.y - p.eye[0])
        color = mix(color, (84, 62, 46), .6 * step(.030, .016, d))
    hangs = step(-.425, -.450, p.z - .10 * step(p.back - .04, p.back - .16, p.y)) if p.y < p.back + .02 and p.y > p.belly * .5 or p.z < -.44 else 0.
    color = mix(color, mix((38, 28, 24), (70, 52, 42), noise(300 * p.z, 9 * p.y)), hangs * (p.z < -.36))
    if p.y < .050:
        color = mix((46, 39, 34), color, step(.038, .048, p.y))
    return color


def wolf(p):
    color = hunter(p, (74, 68, 62), (146, 130, 110), (222, 212, 196), (176, 152, 122), (142, 126, 106), (236, 230, 218))
    hairs = .5 * noise(70 * p.z, 560 * p.b, 12) + .5 * cloud(24 * p.z, 34 * p.b, 13)
    color = mix(color, mix((46, 42, 40), (196, 186, 170), step(.35, .75, hairs)), .34 * step(.45, .9, p.high) * step(p.belly * .9, p.belly * 1.1, p.y))
    if p.z < -.20 and p.y < p.belly * .6:
        color = mix((32, 29, 28), color, step(.095, .17, p.y))
    return color


def marmot(p):
    color = hopper(p, (116, 92, 66), (160, 128, 88), (196, 150, 96), (126, 98, 70), (46, 37, 30))
    if p.z < -.235:
        color = mix((40, 32, 27), color, step(-.275, -.235, p.z))
    if p.z > p.nose[1] - .055:          # a dark crown, a pale muzzle
        color = mix((214, 198, 172), (60, 46, 38), step(p.eye[0] - .004, p.eye[0] + .010, p.y)) if not p.top else (66, 50, 41)
        color = mix(color, (28, 24, 23), step(p.nose[1] - .008, p.nose[1] - .002, p.z))
    return color


def stork(p, flies):
    """White, the long feathers black."""
    line, tone = feathers(p, .0085, 6)
    color = mix((246, 243, 236), (204, 200, 192), .35 * line + .12 * tone)
    dark = (p.x > .050 and p.z < .012 - .25 * max(0., .11 - p.x)) or p.x > .168 if flies and p.top else (not flies and p.z < -.052 and .150 < p.y < .215)
    if dark:
        line, tone = quills(p, flies)
        color = mix((34, 32, 36), (12, 12, 14), .7 * line + .2 * tone)
    if p.z > .07 and math.hypot(p.z - p.eye[1], p.y - p.eye[0]) < .0062:
        color = (30, 27, 28)
    return color


PAINTERS = {"horse": horse, "wolf": wolf, "marmot": marmot, "stork": stork,"deer": deer, "stag": stag, "gazelle": gazelle, "goat": goat, "fox": fox, "lynx": lynx, "jackal": jackal, "genet": genet, "rabbit": rabbit, "hare": hare, "coypu": coypu, "warthog": warthog,
            "frog": frog, "trout": trout, "tilapia": tilapia, "carp": carp, "thrush": thrush, "jay": jay, "kingfisher": kingfisher, "weaver": weaver, "hoopoe": hoopoe}


def painted(name):
    """(name, bytes) of both pictures of an animal, one under the other."""
    body, kind = shapes.ALL[name](), name.removesuffix("_fly")
    first, long = body.span
    eye = next(volumes[0][2] for matter, volumes in body.parts if matter == 2)
    noses = [volumes[0][2] for matter, volumes in body.parts if matter == 3]
    tips = [v[4:7] for _, volumes in [(0, body.coat)] for shape, _, v in volumes if shape == "cone" and v[5] > body.bones["belly"]]
    nose = noses[0][:3] if noses else max(tips, key=lambda at: at[2])
    data = bytearray()
    for row in range(SIDE + SIDE // 2):
        top = row >= SIDE
        for column in range(SIDE):
            z = first + long * (column + .5) / SIDE
            if top:
                x = long * .5 * (row - SIDE + .5) / (SIDE // 2)
                y = body.bones["tail"][0] + .02 if z < body.bones["neck"][1] else eye[1] + .012
            else:
                x, y = .0, long * (1 - (row + .5) / SIDE)
            p = Place(body.bones, body.span, x, y, z, top)
            p.eye, p.nose = (eye[1], eye[2]), (nose[1], nose[2])
            color = PAINTERS[kind](p, name != kind) if kind in (*shapes.BIRDS, "stork") else PAINTERS[kind](p)
            data += bytes(min(255, max(0, round(v))) for v in color)
    return name, bytes(data)


def sheet(pool, path):
    names = tuple(shapes.ALL)
    made = Image.new("RGB", (COLUMNS * SIDE, -(-len(names) // COLUMNS) * (SIDE + SIDE // 2)))
    for name, data in pool.map(painted, names):
        n = names.index(name)
        made.paste(Image.frombytes("RGB", (SIDE, SIDE + SIDE // 2), data), (n % COLUMNS * SIDE, n // COLUMNS * (SIDE + SIDE // 2)))
    made.save(path, quality=93)
