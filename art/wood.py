"""Draws the walnut of the shelf, img/shelf-wood.webp. It repeats in both directions. Run: python3 art/wood.py (needs Pillow and numpy)."""
from pathlib import Path

import numpy as np
from PIL import Image

N, rng = 1024, np.random.default_rng(8)


def noise(nx, ny):
    """Smooth random values that wrap around, nx by ny lumps."""
    g = rng.random((ny, nx))
    y, x = np.mgrid[0:N, 0:N] / N
    x, y = x * nx, y * ny
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b = g[j, i] * (1 - u) + g[j, (i + 1) % nx] * u, g[(j + 1) % ny, i] * (1 - u) + g[(j + 1) % ny, (i + 1) % nx] * u
    return a * (1 - v) + b * v


y = np.mgrid[0:N, 0:N][0] / N
planks = 4
board = (y * planks).astype(int)
offset = rng.random(planks)[board]
warp = noise(2, 8) * .9 + noise(5, 20) * .35 + noise(9, 60) * .08
rings = .5 + .5 * np.sin(2 * np.pi * (y * 26 + warp * 3.2 + offset * 7))
fibre = .5 * noise(8, 256) + .3 * noise(16, 512) + .2 * noise(40, 512)
pores = np.clip((noise(24, 340) - .74) * 6, 0, 1)
tone = .30 + .26 * rings ** 1.6 + .38 * (fibre - .5) + .14 * (noise(3, 5) - .5) + .12 * (rng.random(planks)[board] - .5)
tone = np.clip(tone - .28 * pores, 0, 1)[..., None]
dark, light = np.array([38, 21, 16.]), np.array([158, 98, 62.])
im = dark + (light - dark) * tone
edge = np.abs((y * planks) % 1 - .5) * 2
im *= (1 - .7 * np.clip((edge - .985) / .015, 0, 1))[..., None]
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(Path(__file__).resolve().parent.parent / "img" / "shelf-wood.webp", quality=82)
