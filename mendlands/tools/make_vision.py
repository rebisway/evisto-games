"""Makes assets/vision_wood.jpg and vision_camp.jpg, painted pictures of the first scene, from those of probes/vision.py:
python tools/make_vision.py <its folder>. The light is made warmer and the edges darker, as a hope rather than a place."""
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageEnhance, ImageFilter

SIZE = 1680, 816
FRAME = 122, 78, 1796, 891          # of the scene in the pictures of the probe


def main(folder):
    for name in ("wood", "camp"):
        picture = Image.open(Path(folder) / f"{name}.png").convert("RGB").crop(FRAME).resize(SIZE, Image.LANCZOS)
        picture = ImageEnhance.Contrast(ImageEnhance.Color(picture).enhance(1.12)).enhance(1.05)
        # the brightest parts spread a little
        glow = picture.point(lambda v: max(0, v - 120) * 2 // 3).filter(ImageFilter.GaussianBlur(24))
        picture = ImageChops.screen(picture, ImageChops.multiply(glow, Image.new("RGB", SIZE, "#FFD9A0")))
        corners = Image.radial_gradient("L").resize(SIZE).point(lambda v: max(0, v - 105))
        picture = Image.composite(Image.new("RGB", SIZE, "#120E08"), picture, corners)
        picture.save(Path(__file__).parents[1] / f"assets/vision_{name}.jpg", quality=88, optimize=True)


main(sys.argv[1])
