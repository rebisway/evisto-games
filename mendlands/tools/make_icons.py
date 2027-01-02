"""Makes assets/icons.png, the painted buttons, from the two pictures of probes/icons.py: python tools/make_icons.py <its folder> [names]
Only these names are painted again, else all those of the pictures: the others stay as they are in the sheet.
What differs between the black and the white background is see-through. A dark outline and a shadow are painted around each."""
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).parents[1] / "packages"))

from mendlands.toolbar import COLUMNS, ICONS, PAINTED, ROWS

SIDE = 128              # pixels of an icon
INSIDE = 116            # of its picture
OUTLINE = "#1A130C"


def cells(picture):
    """The boxes of the squares, found on the white picture."""
    white = picture.convert("L").point(lambda v: 255 * (v > 250))
    wide, high = white.size

    def runs(line, least):
        found, start = [], None
        for n, v in enumerate([*line, 0]):
            if v and start is None:
                start = n
            elif not v and start is not None:
                if n - start > least:
                    found.append((start, n))
                start = None
        return found

    # the first pixels of a square are always background
    left = next(x for x in range(wide) if sum(white.crop((x, 0, x + 1, high)).tobytes()) > 255 * high // 4)
    # a row is where the first square is lighter than the window, whatever its picture covers
    strip = picture.convert("L").crop((left + 1, 0, left + 71, high)).point(lambda v: 255 * (v > 90))
    rows = runs([any(strip.crop((0, y, 70, y + 1)).tobytes()) for y in range(high)], 70)[:ROWS]
    # a picture may reach the top of its square: the row whose squares are all seen tells the columns
    columns = max((runs(white.crop((0, row[0] + 1, wide, row[0] + 2)).tobytes(), 70)[:COLUMNS] for row in rows[:-1] or rows), key=len)
    assert (len(columns), len(rows)) == (COLUMNS, -(-(len(ICONS) - PAINTED) // COLUMNS)), (columns, rows)
    return [(a + 2, c + 2, b - 2, d - 2) for c, d in rows for a, b in columns]


def cut(black, white, box):
    dark, light = black.crop(box), white.crop(box)
    clear = ImageChops.subtract(light, dark).convert("L")
    alpha = ImageChops.invert(clear)
    bands = []
    for band in dark.split():       # the black background is taken out of the edges
        bands.append(Image.frombytes("L", band.size, bytes(min(255, 255 * v // a) if a else 0 for v, a in zip(band.tobytes(), alpha.tobytes()))))
    return Image.merge("RGBA", (*bands, alpha))


def painted(picture):
    picture = picture.resize((INSIDE, INSIDE), Image.LANCZOS)
    alpha = picture.getchannel("A")
    colours = ImageEnhance.Brightness(ImageEnhance.Color(picture.convert("RGB")).enhance(1.25)).enhance(1.08)
    icon, edge = Image.new("RGBA", (SIDE, SIDE)), (SIDE - INSIDE) // 2
    shape = Image.new("L", icon.size)
    shape.paste(alpha, (edge, edge))
    around = shape.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.8))
    shadow = ImageChops.offset(around, 0, 3).filter(ImageFilter.GaussianBlur(3)).point(lambda v: v * 5 // 10)
    for mask in (shadow, around):
        layer = Image.new("RGBA", icon.size, OUTLINE)
        layer.putalpha(mask)
        icon.alpha_composite(layer)
    top = Image.new("RGBA", icon.size)
    top.paste(colours, (edge, edge))
    top.putalpha(shape)
    icon.alpha_composite(top)
    return icon


def main(folder, *names):
    black, white = (Image.open(Path(folder) / f"{name}.png").convert("RGB") for name in ("black", "white"))
    path = Path(__file__).parents[1] / "assets/icons.png"
    sheet = Image.new("RGBA", (COLUMNS * SIDE, ROWS * SIDE))
    sheet.paste(Image.open(path).convert("RGBA"), (0, 0))
    for n, box in enumerate(cells(white)[:len(ICONS) - PAINTED], PAINTED):
        if names and ICONS[n] not in names:
            continue
        sheet.paste(painted(cut(black, white, box)), (n % COLUMNS * SIDE, n // COLUMNS * SIDE))
    sheet.save(path, optimize=True)


main(*sys.argv[1:])
