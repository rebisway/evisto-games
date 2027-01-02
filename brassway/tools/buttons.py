"""The bitmaps of the interface: brass plates, square and round buttons, and their icons."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from noise import fbm

OVERSAMPLE = 4
GOLD, DEEP = (226, 184, 96), (112, 78, 34)
LEATHER, LIT = (58, 38, 26), (112, 70, 32)
CREAM = (255, 240, 206, 255)
# Order of the icons in their sheet; game/art.py reads the same
ICONS = ("continue", "new", "help", "quit", "resume", "save", "load", "title", "back",
         "place", "next", "turn", "remove", "undo", "more", "less", "close", "brake",
         "settings", "effects", "music", "mouse", "invert")
CELL = 96


def shaded(size, colour, seed, grain=0.22):
    """A surface lit from above, with some grain."""
    wide, high = size
    light = np.linspace(1.22, 0.74, high)[:, None]
    noise = 1 - grain / 2 + grain * fbm((high, wide), (max(2, high // 24), max(2, wide // 24)), seed)
    picture = np.array(colour, float)[None, None, :] * (light * noise)[..., None]
    return Image.fromarray(picture.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


def mask(size, inset, radius):
    shape = Image.new("L", size, 0)
    ImageDraw.Draw(shape).rounded_rectangle((inset, inset, size[0] - 1 - inset, size[1] - 1 - inset), radius, fill=255)
    return shape


def plate(wide, high, radius, lit, rivets=()):
    """A bevelled brass frame around a leather face; `lit` for the button under the pointer."""
    k = OVERSAMPLE
    size = wide * k, high * k
    radius *= k
    picture = Image.new("RGBA", size, 0)
    gold = tuple(min(255, int(c * 1.15)) for c in GOLD) if lit else GOLD
    for inset, colour, seed in ((0, DEEP, 3), (2, gold, 4), (6, DEEP, 5), (8, LIT if lit else LEATHER, 6)):
        layer = shaded(size, colour, seed, 0.34 if seed == 6 else 0.18)
        picture.paste(layer, (0, 0), mask(size, inset * k, max(2, radius - inset * k)))
    draw = ImageDraw.Draw(picture)
    for x, y in rivets:
        x, y = x * k, y * k
        draw.ellipse((x - 5 * k, y - 4 * k, x + 5 * k, y + 6 * k), fill=(30, 18, 8, 190))      # its shadow
        draw.ellipse((x - 5 * k, y - 5 * k, x + 5 * k, y + 5 * k), fill=DEEP + (255,))
        draw.ellipse((x - 4 * k, y - 4 * k, x + 3 * k, y + 3 * k), fill=gold + (255,))
        draw.ellipse((x - 2.5 * k, y - 3 * k, x, y - 0.5 * k), fill=(255, 238, 190, 255))
    return picture.resize((wide, high), Image.LANCZOS)


def keycap(size=96):
    """A round typewriter key, on which the letter is written by the game."""
    k = OVERSAMPLE
    full = size * k
    picture = Image.new("RGBA", (full, full), 0)
    for inset, colour in ((0, DEEP), (3, GOLD), (10, DEEP), (13, (36, 28, 22))):
        shape = Image.new("L", (full, full), 0)
        ImageDraw.Draw(shape).ellipse((inset * k, inset * k, full - inset * k, full - inset * k), fill=255)
        picture.paste(shaded((full, full), colour, 11), (0, 0), shape)
    return picture.resize((size, size), Image.LANCZOS)


def strip(cell=96):
    """The message banner in three cells: left end, middle to be stretched, right end."""
    whole = plate(cell * 4, cell, 14, False, ((20, cell // 2), (cell * 4 - 20, cell // 2)))
    picture = Image.new("RGBA", (cell * 3, cell), 0)
    for column, left in enumerate((0, cell * 3 // 2, cell * 3)):
        picture.paste(whole.crop((left, 0, left + cell, cell)), (column * cell, 0))
    return picture


def page(wide=900, high=380):
    """A page of the notebook: paper in a leather cover, ruled, with its binding rings."""
    picture = plate(wide, high, 18, False)
    inner = (wide - 44, high - 32)
    paper = shaded(inner, (222, 205, 165), 21, 0.16)
    picture.paste(paper, (30, 16), mask(inner, 0, 10))
    draw = ImageDraw.Draw(picture)
    for y in range(86, high - 30, 52):
        draw.line((70, y, wide - 40, y), fill=(160, 132, 96, 255), width=1)
    for y in range(40, high - 30, 44):
        draw.ellipse((36, y, 52, y + 16), fill=(52, 36, 22, 255))        # hole
        draw.line((10, y + 8, 44, y + 8), fill=GOLD + (255,), width=6)   # ring
    return picture


def icon(name):
    """One icon in cream, drawn in a square of 100 units."""
    k = CELL * OVERSAMPLE / 100
    picture = Image.new("RGBA", (CELL * OVERSAMPLE,) * 2, 0)
    draw = ImageDraw.Draw(picture)

    def poly(*points):
        draw.polygon([(x * k, y * k) for x, y in points], fill=CREAM)

    def line(*points, width=10):
        scaled = [(x * k, y * k) for x, y in points]
        draw.line(scaled, fill=CREAM, width=int(width * k), joint="curve")
        for x, y in (scaled[0], scaled[-1]):
            r = width * k / 2
            draw.ellipse((x - r, y - r, x + r, y + r), fill=CREAM)

    def arc(start, end, radius=28):
        line(*[(50 + radius * math.cos(math.radians(a)), 50 + radius * math.sin(math.radians(a)))
               for a in range(start, end + 1, 10)])

    if name in ("continue", "resume"):
        poly((32, 20), (80, 50), (32, 80))
    elif name == "new":             # a cog
        points = []
        for i in range(48):
            r = 38 if i % 6 < 3 else 28
            a = math.tau * i / 48
            points.append((50 + r * math.cos(a), 50 + r * math.sin(a)))
        poly(*points)
        draw.ellipse((38 * k, 38 * k, 62 * k, 62 * k), fill=0)
    elif name == "help":
        line((34, 34), (38, 24), (50, 20), (63, 24), (67, 36), (60, 45), (50, 52), (50, 63))
        draw.ellipse((43 * k, 73 * k, 57 * k, 87 * k), fill=CREAM)
    elif name == "quit":
        arc(-55, 235, 30)
        line((50, 12), (50, 46))
    elif name in ("save", "load"):  # an arrow into or out of a box
        line((20, 60), (20, 82), (80, 82), (80, 60))
        line((50, 14), (50, 60))
        tip = ((32, 42), (50, 62), (68, 42)) if name == "save" else ((32, 32), (50, 13), (68, 32))
        line(*tip)
    elif name == "title":           # a house
        poly((50, 14), (86, 48), (14, 48))
        poly((24, 46), (76, 46), (76, 84), (59, 84), (59, 62), (41, 62), (41, 84), (24, 84))
    elif name == "back":
        line((78, 50), (24, 50))
        line((44, 28), (22, 50), (44, 72))
    elif name == "place":           # down onto the ground
        line((50, 14), (50, 60))
        line((32, 44), (50, 63), (68, 44))
        line((22, 82), (78, 82))
    elif name == "next":
        line((22, 26), (46, 50), (22, 74))
        line((52, 26), (76, 50), (52, 74))
    elif name == "turn":
        arc(-30, 250)
        poly((57, 8), (82, 27), (54, 38))
    elif name == "undo":
        line((30, 38), (60, 38), (74, 46), (76, 62), (66, 74), (40, 74))
        line((44, 22), (26, 38), (44, 54))
    elif name == "remove":          # a bin
        line((22, 28), (78, 28), width=8)
        line((40, 18), (60, 18), width=8)
        poly((28, 36), (72, 36), (67, 86), (33, 86))
    elif name == "more":
        line((22, 50), (78, 50), width=13)
        line((50, 22), (50, 78), width=13)
    elif name == "less":
        line((22, 50), (78, 50), width=13)
    elif name == "brake":           # a wheel and its shoe
        draw.ellipse((14 * k, 22 * k, 70 * k, 78 * k), outline=CREAM, width=int(9 * k))
        draw.ellipse((36 * k, 44 * k, 48 * k, 56 * k), fill=CREAM)
        arc(-48, 48, 40)
        line((84, 50), (92, 50))
    elif name == "settings":        # three sliders
        for y, x in ((26, 64), (50, 34), (74, 56)):
            line((18, y), (82, y), width=6)
            draw.ellipse(((x - 10) * k, (y - 10) * k, (x + 10) * k, (y + 10) * k), fill=CREAM)
    elif name == "effects":          # a horn and its waves
        poly((16, 38), (32, 38), (52, 20), (52, 80), (32, 62), (16, 62))
        for radius in (14, 28):
            line(*[(54 + radius * math.cos(math.radians(a)), 50 + radius * math.sin(math.radians(a)))
                   for a in range(-55, 56, 11)], width=7)
    elif name == "music":           # two linked notes
        line((38, 70), (38, 24), (76, 16), (76, 62), width=7)
        for x, y in ((28, 72), (66, 64)):
            draw.ellipse(((x - 12) * k, (y - 9) * k, (x + 12) * k, (y + 9) * k), fill=CREAM)
    elif name == "mouse":
        draw.rounded_rectangle((28 * k, 12 * k, 72 * k, 88 * k), 22 * k, outline=CREAM, width=int(8 * k))
        line((50, 22), (50, 42))
    elif name == "invert":          # up and down
        line((34, 20), (34, 80))
        line((20, 36), (34, 18), (48, 36))
        line((66, 20), (66, 80))
        line((52, 64), (66, 82), (80, 64))
    elif name == "close":
        line((28, 28), (72, 72), width=12)
        line((72, 28), (28, 72), width=12)
    picture = picture.resize((CELL, CELL), Image.LANCZOS)
    # A dark edge under the icon so that it stands out on the lit face
    shadow = Image.new("RGBA", picture.size, 0)
    shadow.paste((20, 10, 4, 220), (2, 3), picture.getchannel("A"))
    return Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(1)), picture)


def interface(out):
    """Writes the bitmaps of the interface into `out`."""
    long = ((18, 36), (582, 36))
    corners = ((16, 16), (112, 16), (16, 112), (112, 112))
    for lit, suffix in ((False, ""), (True, "_lit")):
        plate(600, 72, 16, lit, long).save(out / f"button{suffix}.png")
        plate(128, 128, 22, lit, corners).save(out / f"tile{suffix}.png")
    keycap().save(out / "key.png")
    strip().save(out / "banner.png")
    page().save(out / "notebook.png")
    sheet = Image.new("RGBA", (CELL * len(ICONS), CELL), 0)
    for column, name in enumerate(ICONS):
        sheet.paste(icon(name), (column * CELL, 0))
    sheet.save(out / "icons.png")
