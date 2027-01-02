"""Tileable surfaces: colour in RGB, relief in alpha (the shader lights it)."""
import numpy as np

from noise import fbm, value


def pack(color, height):
    return (np.dstack([color, height]).clip(0, 1) * 255).astype(np.uint8)


def paint(base, tone):
    return np.array(base) / 255. * tone[..., None]


def cobbles(n=1024, across=13, along=15, seed=3):
    """Worn setts laid by hand: wandering rows, uneven widths, each stone a little askew."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    # Two scales of wandering: the rows bend, the edges of the stones are ragged
    x, y = (axis + (fbm((n, n), (5, 5), seed + i) - 0.5) * 0.07 + (fbm((n, n), (28, 28), seed + i + 2) - 0.5) * 0.022
            for i, axis in ((1, x), (2, y)))
    row = np.floor((y % 1) * along).astype(int) % along
    u, v = np.zeros_like(x), (y * along) % 1
    stone = np.zeros_like(x, dtype=int)
    for r in range(along):
        widths = rng.uniform(0.55, 1.55, across)
        edges = np.concatenate([[0.], np.cumsum(widths) / widths.sum()])
        here = row == r
        at = (x[here] + rng.random()) % 1
        k = np.clip(np.searchsorted(edges, at, side="right") - 1, 0, across - 1)
        stone[here] = r * across + k
        u[here] = (at - edges[k]) / (edges[k + 1] - edges[k])
    count = along * across
    fu, fv = (u - 0.5) * 2, (v - 0.5) * 2
    tilt = rng.uniform(-0.16, 0.16, count)[stone]
    fu, fv = fu + tilt * fv * 0.6, fv + tilt * fu
    size = rng.uniform(0.86, 0.99, count)[stone]
    reach = (np.abs(fu / size) ** 3.2 + np.abs(fv / size) ** 3.2) ** (1 / 3.2)
    grain = fbm((n, n), (64, 64), seed + 5)
    reach = np.maximum(reach + (grain - 0.5) * 0.22, 0)
    dome = np.clip(1 - reach ** 2.5, 0, 1) ** 0.45
    inside = reach < 1
    tone = rng.uniform(0.7, 1.22, count)[stone] * (0.85 + 0.3 * fbm((n, n), (4, 4), seed + 6))
    warm = rng.random(count)[stone]
    color = paint((130, 120, 112), tone * (0.72 + 0.56 * grain))
    color = np.where((warm > 0.74)[..., None], color * (1.12, 1.0, 0.88), color)
    color = np.where((warm < 0.2)[..., None], color * (0.9, 0.95, 1.07), color)
    sand = paint((96, 82, 66), 0.65 + 0.7 * fbm((n, n), (96, 96), seed + 4))
    edge = np.clip((1 - reach) * 8, 0, 1)[..., None]
    color = np.where(inside[..., None], sand + (color - sand) * edge, sand)
    # Each stone sits at its own height
    top = rng.uniform(0.5, 0.72, count)[stone]
    return pack(color, np.where(inside, 0.25 + top * dome + 0.08 * grain, 0.12 + 0.1 * grain))


def courses(n, rows, columns, joint, base, mortar, seed, spread=0.4):
    """Running bond of bricks or cut stones; `joint` is a share of the tile."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    wobble = (fbm((n, n), (32, 32), seed + 1) - 0.5) * joint * 1.6
    row = np.floor(y * rows).astype(int)
    u = x * columns + 0.5 * (row % 2) + rng.random(rows)[row] * 0.18
    column = np.floor(u).astype(int) % columns
    du = (0.5 - np.abs(u % 1 - 0.5)) / columns + wobble
    dv = (0.5 - np.abs((y * rows) % 1 - 0.5)) / rows + wobble
    depth = np.minimum(du, dv)
    inside = depth > joint / 2
    pick = rng.random((rows, columns))[row, column]
    grain = fbm((n, n), (48, 48), seed + 2)
    stain = fbm((n, n), (6, 6), seed + 3)
    color = paint(base, (1 - spread / 2 + spread * pick) * (0.72 + 0.56 * grain) * (0.85 + 0.3 * stain))
    color = np.where(((pick * 7) % 1 > 0.85)[..., None], color * 0.62, color)       # burnt ones
    joints = paint(mortar, 0.75 + 0.5 * fbm((n, n), (128, 128), seed + 4))
    bevel = np.clip((depth - joint / 2) / (joint * 1.5), 0, 1)
    return pack(np.where(inside[..., None], color, joints),
                np.where(inside, 0.35 + 0.5 * bevel + 0.15 * grain, 0.15 * grain))


def planks(n=512, boards=6, seed=11):
    y, x = np.mgrid[0:n, 0:n] / n
    board = np.floor(x * boards).astype(int) % boards
    rng = np.random.default_rng(seed)
    bend = fbm((n, n), (4, 8), seed + 1)
    lines = value((n, n), (3, 180), seed + 2)
    ring = 0.5 + 0.5 * np.sin((x * boards * 5 + bend * 7) * 2 * np.pi)
    tone = (0.72 + 0.5 * rng.random(boards)[board]) * (0.72 + 0.34 * lines + 0.18 * ring)
    color = paint((150, 101, 60), tone)
    edge = np.abs((x * boards) % 1 - 0.5) * 2
    seam = edge > 0.955
    nails = (np.hypot(((x * boards) % 1 - 0.5) / boards, np.minimum((y * 2) % 1, 1 - (y * 2) % 1) / 2 - 0.02) < 0.008)
    color[seam] *= 0.35
    color[nails] = (0.18, 0.16, 0.15)
    return pack(color, np.where(seam, 0.1, 0.55 + 0.25 * lines + 0.2 * nails))


def metal(n=512, seed=17):
    """Riveted plates of painted iron, worn to the bare metal at places; grey, tinted by the shader."""
    y, x = np.mgrid[0:n, 0:n] / n
    wear = fbm((n, n), (8, 8), seed)
    grain = fbm((n, n), (96, 96), seed + 1)
    tone = 0.78 + 0.3 * grain + 0.2 * (wear - 0.5)
    u, v = (x * 2) % 1, (y * 2) % 1
    seam = (np.minimum(u, 1 - u) < 0.008) | (np.minimum(v, 1 - v) < 0.008)
    rivet = np.zeros_like(x, dtype=bool)
    for at in (0.045, 0.955):
        rivet |= np.hypot(u - at, (v * 6) % 1 / 6 - 1 / 12) < 0.022
        rivet |= np.hypot(v - at, (u * 6) % 1 / 6 - 1 / 12) < 0.022
    color = np.dstack([tone] * 3)
    color[wear > 0.66] *= (1.35, 1.12, 0.9)
    color[seam] *= 0.55
    color[rivet] *= 1.3
    return pack(color * 0.8, np.where(rivet, 1.0, np.where(seam, 0.2, 0.55 + 0.1 * grain)))


def slates(n=512, seed=23):
    return courses(n, 10, 7, 0.006, (104, 112, 128), (38, 40, 46), seed, 0.5)
