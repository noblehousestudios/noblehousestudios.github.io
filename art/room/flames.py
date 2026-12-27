"""The fire on the hearth, as a strip of frames that loops: img/flames.webp. Black is laid over the room as light.

    python3 art/room/flames.py        (needs Pillow and numpy)
"""
from pathlib import Path

import numpy as np
from PIL import Image

W, H, FRAMES = 300, 230, 20


def field(nx, ny, seed):
    """Smooth noise that wraps in both directions; sampled at any point."""
    g = np.random.default_rng(seed).random((ny, nx))
    def at(x, y):
        x, y = (x % 1) * nx, (y % 1) * ny
        i, j = x.astype(int) % nx, y.astype(int) % ny
        u, v = x - np.floor(x), y - np.floor(y)
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        i1, j1 = (i + 1) % nx, (j + 1) % ny
        return (g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v
    return at


big, mid, fine = field(5, 4, 1), field(11, 8, 2), field(26, 18, 5)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
x, y = (x + .5) / W, 1 - (y + .5) / H                                  # y grows upward from the logs
frames = []
for f in range(FRAMES):
    t = f / FRAMES
    sway = (big(x * .8, y * .5 - t) - .5) * .30 * y + (mid(x, y * .6 - t) - .5) * .13 * (.2 + y)
    u = x + sway
    body = np.zeros_like(x)
    for cx, wide, tall in ((.50, .15, 1.02), (.37, .12, .76), (.63, .13, .84), (.25, .10, .50), (.76, .10, .55)):
        k = y / (1.3 * tall * (1 + .14 * np.sin(2 * np.pi * (t + cx * 3.1)) + .08 * np.sin(4 * np.pi * (t + cx * 1.7))))
        body += np.exp(-((u - cx) / (wide * (1.1 - .62 * np.clip(k, 0, 1)))) ** 2 * 1.6) * np.clip(1 - k, 0, 1) ** .7
    # Streaks rising through it tear holes that grow toward the tips.
    tear = .5 * mid(u * 1.3, y * .7 - 2 * t) + .5 * fine(u * 1.2, y * .5 - 2 * t)
    heat = np.clip(body * 1.05 - (tear - .18) * (.75 + .75 * y), 0, 1) * np.clip(y / (.12 + .3 * mid(x * 1.7, y * 0 + t)), 0, 1) ** .8
    heat = np.clip(heat * 1.1, 0, 1) ** 1.25
    a = heat[..., None]
    color = np.concatenate([np.clip(a * 2.3, 0, 1), np.clip(a * 1.75 - .28, 0, 1) ** 1.25 * .88, np.clip(a * 1.9 - 1.05, 0, 1) ** 1.4 * .62], -1)
    frames.append((np.clip(color * np.clip(a * 3.2, 0, 1), 0, 1) * 255).astype(np.uint8))
strip = Image.fromarray(np.concatenate(frames, 1))
strip.save(Path(__file__).resolve().parents[2] / "img" / "flames.webp", quality=72, method=6)
strip.crop((0, 0, W * 5, H)).save("/tmp/w/flames.png")
