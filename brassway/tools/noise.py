"""Tileable noise for the textures."""
import numpy as np


def value(size, cells, seed):
    """Smooth periodic noise from 0 to 1; `size` and `cells` are (height, width)."""
    grid = np.random.default_rng(seed).random(cells)
    y, x = (np.arange(n) * c / n for n, c in zip(size, cells))
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    y1, x1 = (y0 + 1) % cells[0], (x0 + 1) % cells[1]
    top = grid[np.ix_(y0, x0)] * (1 - fx) + grid[np.ix_(y0, x1)] * fx
    low = grid[np.ix_(y1, x0)] * (1 - fx) + grid[np.ix_(y1, x1)] * fx
    return top * (1 - fy[:, None]) + low * fy[:, None]


def fbm(size, cells, seed, octaves=5):
    total, weight = 0., 0.
    for i in range(octaves):
        amount = 0.5 ** i
        total = total + amount * value(size, (cells[0] << i, cells[1] << i), seed + i)
        weight += amount
    return total / weight
