"""Makes assets/title.jpg, the picture of the title, from the one of probes/title.py: python tools/make_title.py <its folder> <a font, .ttf>
The light is made warmer, the edges darker, then the name is written in the sky."""
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

NAME, MOTTO = "MENDLANDS", "Restore the land. Rebuild life."
SIZE = 1680, 924
FRAME = 122, 78, 1796, 1008         # of the scene in the picture of the probe


def spaced(text, font, gap):
    """A mask of the size of the picture, with letters `gap` pixels apart, and its box."""
    mask = Image.new("L", SIZE)
    draw = ImageDraw.Draw(mask)
    wide = sum(font.getlength(letter) for letter in text) + gap * (len(text) - 1)
    x = (SIZE[0] - wide) / 2
    for letter in text:
        draw.text((x, 0), letter, 255, font)
        x += font.getlength(letter) + gap
    return mask


def written(picture, text, font, gap, y, color):
    mask = ImageChops.offset(spaced(text, font, gap), 0, y)
    for blur, strength in ((22, .55), (4, .45)):
        shade = mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * strength * (2.2 if blur > 9 else 1))))
        picture.paste("#10202B", (0, 3), shade)
    picture.paste(color, (0, 0), mask)


def main(folder, face):
    picture = Image.open(Path(folder) / "v0.png").convert("RGB").crop(FRAME)
    picture = picture.resize(SIZE, Image.LANCZOS)
    picture = ImageEnhance.Contrast(ImageEnhance.Color(picture).enhance(1.14)).enhance(1.06)
    # evening light which comes from the left
    glow = Image.linear_gradient("L").rotate(90).resize(SIZE).point(lambda v: max(0, 150 - v) * 2 // 5)
    warm = ImageChops.screen(picture, Image.new("RGB", SIZE, "#B8692C"))
    picture = Image.composite(warm, picture, glow)
    # darker towards the corners and the top of the sky
    corners = Image.radial_gradient("L").resize(SIZE).point(lambda v: max(0, v - 110) * 3 // 4)
    picture = Image.composite(Image.new("RGB", SIZE, "#0E1B26"), picture, corners)
    sky = Image.linear_gradient("L").resize((SIZE[0], SIZE[1] // 2)).point(lambda v: (255 - v) * 2 // 5)
    top = Image.new("L", SIZE)
    top.paste(sky, (0, 0))
    picture = Image.composite(Image.new("RGB", SIZE, "#173247"), picture, top)
    written(picture, NAME, ImageFont.truetype(face, 128), 34, 92, "#FFF6E2")
    written(picture, MOTTO, ImageFont.truetype(face, 34), 5, 246, "#FFE3AE")
    picture.save(Path(__file__).parents[1] / "assets/title.jpg", quality=90, optimize=True)


main(*sys.argv[1:3])
