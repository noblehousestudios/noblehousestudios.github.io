"""The studio's logo as a lit sign on the top of the shelf: img/sign.webp, and img/sign-small.webp for phones.

    python3 art/room/sign.py [--draft]
"""
from parts import *

scene = start(4)
sky((.05, .04, .04), .25)
brass, iron = matte("brass", (.72, .42, .15), .28, 1), matte("iron", (.03, .028, .03), .45, .8)
grit(brass, 9, .05, rough=(.2, .42))

# The top of the case: a panelled board between two mouldings.
block((0, .1, 0), (22, .2, 5), walnut((.62, .5, .46)), 0)
for z, h, out in ((1.93, .16, .5), (1.8, .12, .36), (1.7, .08, .2), (-1.94, .14, .3), (-1.83, .08, .16)):
    block((0, -out / 2, z), (22, out, h), walnut((.95, .8, .72)), .03)
for x in (-8.1, -5.5, 5.5, 8.1):
    for a, b, w, h in ((0, 1.22, 2.3, .07), (0, -1.22, 2.3, .07), (-1.12, 0, .07, 2.5), (1.12, 0, .07, 2.5)):
        block((x + a, -.03, b), (w, .08, h), walnut((.9, .74, .66)), .025)

# The sign: a brass-edged light box. The logo is what glows.
W, H, Z = 3.3, 3.02, -.02
block((0, -.18, Z), (W, .36, H), iron, .1)
for x, z, w, h in ((0, H / 2 - .06, W, .12), (0, -H / 2 + .06, W, .12), (-W / 2 + .06, 0, .12, H), (W / 2 - .06, 0, .12, H)):
    block((x, -.38, Z + z), (w, .1, h), brass, .035)
for x in (-1, 1):
    for z in (-1, 1):
        turned([(0, .035), (.02, .035), (.035, .02), (.04, 0)], iron, (x * (W / 2 - .06), -.43, Z + z * (H / 2 - .06)), lean=(math.pi / 2, 0, 0))
logo = Image.open(IMG / "logo.png").convert("RGB").crop((8, 18, 452, 424))
logo.resize((logo.width * 4, logo.height * 4), Image.NEAREST).save("/tmp/w/sign-face.png")
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -.365, Z), rotation=(math.pi / 2, 0, 0))
face = bpy.context.object; face.scale = (W - .2, H - .2, 1)
glow = picture(matte("face", rough=.18), "/tmp/w/sign-face.png", tint=(.22, .22, .22), glow=1); face.data.materials.append(glow)

# A lamp on each side.
bulb = matte("bulb", (1, .9, .75), .4, glow=(1, .62, .28), power=2.2)
for x in (-2.7, 2.7):
    turned([(0, .22), (.05, .22), (.08, .16), (.1, .05)], brass, (x, 0, -.35), lean=(math.pi / 2, 0, 0))
    tube([(x, 0, -.35), (x, -.42, -.42), (x, -.5, -.12)], .03, brass)
    turned([(-.05, .03), (0, .13), (.05, .15), (.07, .1)], brass, (x, -.5, -.1))
    turned([(z / 20 * .5, max(.001, .235 * math.sin(math.pi * (.12 + .88 * z / 20)) ** .7)) for z in range(21)], bulb, (x, -.5, -.05))
    light("POINT", (x, -.62, .2), 170, (1, .66, .36), .2)
light("AREA", (0, -9, 5), 850, (1, .8, .6), 7, to=(0, 0, 0))

cam = camera((0, -22, .0), (0, 0, 0), lens=36 * 22 / 4)
scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"     # so that the logo keeps its own colors
spill = light("AREA", (0, -.75, Z), 60, (1, .5, .35), 2.6, to=(0, 0, Z))
spill.visible_glossy = False
shader(glow).inputs["Emission Strength"].default_value = .95
save("sign", (3200, 640), 110, middle=1100)
