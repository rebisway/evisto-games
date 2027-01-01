"""The band above the view in the tutorial: what to do now, and the keys to press, drawn as on a keyboard."""

import math

from .i18n import LOCALE

HEIGHT = 112                 # of the band, for a width of 1600
CAP, STEP = 46, 51           # side of a key, and from one to the next
GOLD, INK, PALE, DONE = "#ffc84a", "#fff7e0", "#9bbab6", "#7cc46a"
ARROWS = {"up": 90, "right": 0, "down": -90, "left": 180}


def letters():
    """The keys to walk forward, left, back and right on the keyboard of this language."""
    return "zqsd" if LOCALE.get() == "fr" else "wasd"


def groups(step):
    """What does the step: groups of keys, or a button of the mouse. "+": together; "or": one or the other."""
    ahead = letters()[0]
    return ((("mouse", "move"), "or", ("cross", tuple(ARROWS))),
            (("cross", (letters()[0], letters()[3], letters()[2], letters()[1])),),
            (("key", ahead), "+", ("key", "space")),
            (("key", "f"), "or", ("mouse", "left")),
            (("key", "f"), "or", ("mouse", "left")),
            (("key", "g"), "or", ("mouse", "right")),
            (("key", ahead),),
            (("mouse", "move"),),
            (("key", "2"), "or", ("mouse", "wheel")),
            (("key", "g"), "or", ("mouse", "right")),
            (("key", "1"), ("key", "2")),
            (("key", ahead),),
            (("key", "m"),))[step]


def width(group):
    if isinstance(group, str):
        return 64
    kind, what = group
    return 3*STEP if kind == "cross" else 3*STEP if what == "space" else 56 if kind == "mouse" else CAP


def rectangle(ui, x, y, wide, high, fill, edge, thick=2):
    ui.polygon(((x, y), (x+wide, y), (x+wide, y+high), (x, y+high)), fill=fill, color=edge, width=thick)


def key(ui, x, y, name, wide=CAP):
    """A key seen from above, lit in turn; green and lower while it is held."""
    held = ui.key_down(name)
    beat = .5+.5*math.sin(5*ui.time())
    drop = 4 if held else 0
    rectangle(ui, x, y, wide, CAP, "#8a6420", "#8a6420")
    face = DONE if held else "#5e4a26" if beat > .5 else "#3b3423"
    rectangle(ui, x+3, y+7-drop, wide-6, CAP-10, face, INK if held else GOLD, 2+2*beat)
    cx, cy = x+wide/2, y+CAP/2+2-drop
    if name in ARROWS:
        a = math.radians(ARROWS[name])
        points = ((13, 0), (-8, 11), (-8, -11))
        ui.polygon([(cx+u*math.cos(a)-v*math.sin(a), cy+u*math.sin(a)+v*math.cos(a)) for u, v in points], fill=INK, color=INK)
    else:
        ui.label("Space" if name == "space" else name.upper(), (cx, cy), INK, 1.4)


def mouse(ui, x, y, what):
    """A mouse whose button to click is lit, or which moves."""
    beat = .5+.5*math.sin(5*ui.time())
    x += 5*math.sin(3*ui.time()) if what == "move" else 0
    lit = "#c8902c" if beat > .5 else "#7a5c24"
    rectangle(ui, x+4, y, 44, 64, "#22343d", GOLD if what == "move" else INK, 2+2*beat if what == "move" else 2)
    for side, left in (("left", x+4), ("right", x+26)):
        rectangle(ui, left, y+36, 22, 28, lit if what == side else "#2f4650", GOLD if what == side else INK, 3 if what == side else 2)
    rectangle(ui, x+23, y+42, 6, 14, GOLD if what == "wheel" and beat > .5 else INK, GOLD if what == "wheel" else INK, 3 if what == "wheel" else 1)


def draw(ui, step, text, count):
    """The band: the step on the left, its keys on the right."""
    ui.begin_canvas((0, 1600), (0, HEIGHT), height=HEIGHT/1600, equal=False, background="#16303a")
    ui.label(text, (24, 70), INK, 1.55, "right")
    for n in range(count):          # one mark for each step
        rectangle(ui, 32+44*n, 22, 36, 10, DONE if n < step else GOLD if n == step else "#2f4650", DONE if n < step else GOLD if n == step else "#46606b")
    parts = groups(step)
    x = 1570-sum(width(part)+16 for part in parts)
    for part in parts:
        if isinstance(part, str):
            ui.label(part, (x+32, HEIGHT/2), PALE, 1.4)
        elif part[0] == "mouse":
            mouse(ui, x, 24, part[1])
        elif part[0] == "cross":
            up, right, down, left = part[1]
            for name, column, row in ((up, 1, 1), (left, 0, 0), (down, 1, 0), (right, 2, 0)):
                key(ui, x+column*STEP, 5+row*STEP, name)
        else:
            key(ui, x, (HEIGHT-CAP)/2, part[1], width(part))
        x += width(part)+16
    ui.end_canvas()
