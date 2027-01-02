"""The far landscape: evening sky, clouds, hills and the roofs of the city, all around."""
import numpy as np
from PIL import Image, ImageDraw

from noise import fbm

WIDE, HIGH = 4096, 1024
TOP, BOTTOM = 0.75, -0.1        # elevation (height of the unit direction) of the first and last rows


def row(elevation):
    return (TOP - elevation) / (TOP - BOTTOM) * HIGH


def sky():
    elevation = TOP - (np.arange(HIGH) + 0.5) / HIGH * (TOP - BOTTOM)
    stops = (-0.1, 0.0, 0.08, 0.2, 0.4, 0.75)
    colours = ((226, 178, 138), (246, 205, 160), (226, 204, 190), (160, 186, 214), (112, 154, 204), (76, 118, 180))
    column = np.stack([np.interp(elevation, stops, [c[i] for c in colours]) for i in range(3)], axis=-1)
    picture = np.repeat(column[:, None, :], WIDE, axis=1)
    puffs = fbm((HIGH, WIDE), (9, 18), 41, 6)
    cover = np.clip((puffs - 0.5) * 3.4, 0, 1) * np.clip(elevation * 7, 0, 1)[:, None]
    light = np.clip((puffs - np.roll(puffs, 14, axis=0)) * 9 + 0.55, 0, 1)[..., None]     # lit from below
    cloud = np.array((150., 140., 168.)) * (1 - light) + np.array((255., 220., 180.)) * light
    return picture * (1 - cover[..., None]) + cloud * cover[..., None]


def skyline(draw, rng, base, high, colour, windows, step):
    """One row of houses with their roofs, chimneys, domes and towers."""
    x = 0
    while x < WIDE:
        wide = int(rng.integers(step[0], step[1]))
        top = row(base + high * (0.35 + 0.65 * rng.random()))
        foot = row(BOTTOM)
        draw.rectangle((x, top, x + wide, foot), fill=colour)
        roof = tuple(int(c * 0.78) for c in colour)
        kind = rng.random()
        if kind < 0.45:             # mansard
            draw.polygon((x - 2, top, x + wide * 0.14, top - wide * 0.24, x + wide * 0.86, top - wide * 0.24,
                          x + wide + 2, top), fill=roof)
        elif kind < 0.75:           # gable
            draw.polygon((x - 2, top, x + wide / 2, top - wide * 0.42, x + wide + 2, top), fill=roof)
        elif kind < 0.8 and wide > 60:  # dome with its lantern
            draw.pieslice((x + 4, top - wide / 2, x + wide - 4, top + wide / 2), 180, 360, fill=roof)
            draw.rectangle((x + wide / 2 - 5, top - wide / 2 - 16, x + wide / 2 + 5, top - wide / 2), fill=roof)
            draw.polygon((x + wide / 2 - 7, top - wide / 2 - 16, x + wide / 2, top - wide / 2 - 40,
                          x + wide / 2 + 7, top - wide / 2 - 16), fill=(196, 150, 86))
        for _ in range(int(rng.integers(0, 3))):
            cx = x + rng.random() * wide
            draw.rectangle((cx, top - wide * 0.4, cx + 7, top), fill=roof)
        if windows:
            for wy in range(int(top) + 8, int(foot) - 6, 16):
                for wx in range(x + 7, x + wide - 9, 15):
                    lit = rng.random() < 0.3
                    draw.rectangle((wx, wy, wx + 5, wy + 9),
                                   fill=(255, 196, 112) if lit else tuple(int(c * 0.65) for c in colour))
        x += wide + int(rng.integers(0, 6))


def panorama():
    rng = np.random.default_rng(5)
    picture = Image.fromarray(sky().clip(0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(picture)
    # Hills first, then the city, nearer rows darker and warmer
    x = np.arange(WIDE + 1)
    hill = 0.07 + 0.05 * np.sin(x / WIDE * 2 * np.pi * 3) + 0.025 * np.sin(x / WIDE * 2 * np.pi * 11 + 1)
    draw.polygon([(int(i), row(h)) for i, h in zip(x, hill)] + [(WIDE, HIGH), (0, HIGH)], fill=(166, 150, 162))
    skyline(draw, rng, 0.04, 0.11, (172, 138, 132), False, (30, 80))
    skyline(draw, rng, 0.01, 0.10, (142, 100, 92), True, (50, 120))
    skyline(draw, rng, -0.03, 0.09, (112, 74, 66), True, (70, 160))
    return picture.resize((2048, 512), Image.LANCZOS)
