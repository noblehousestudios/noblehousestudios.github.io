"""The toy rocket from the mantel, for the launch in secrets.js: img/rocket.webp, with a clear background.

    python3 art/room/rocket.py
"""
from parts import *

scene = start(2)
sky((.5, .45, .42), .6)
scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
scene.render.film_transparent = True
rocket = toy_rocket()
for z, r, c, p in ((-.02, .034, (1, .75, .3), 5), (-.0, .045, (1, .3, .06), 1.6)):
    turned([(.06 + z * 0 - .3 * k / 16 * (1 if r < .04 else 1.35), max(.0005, r * (1 - (k / 16) ** 1.6))) for k in range(17)], matte("flame", (0, 0, 0), glow=c, power=p), (0, 0 if r > .04 else -.05, 0))
light("AREA", (-1.5, -2, 1.5), 45, (1, .85, .65), 1, to=(0, 0, .2)); light("AREA", (1.5, -1, .5), 12, (1, .5, .25), 1, to=(0, 0, .2))
camera((0, -6, .3), (0, 0, .11), lens=36 * 6 / .98)
scene.cycles.samples, scene.render.resolution_x, scene.render.resolution_y = 64, 168, 480
scene.render.filepath = "/tmp/w/rocket.png"
bpy.ops.render.render(write_still=True)
Image.open("/tmp/w/rocket.png").save(IMG / "rocket.webp", quality=88)
