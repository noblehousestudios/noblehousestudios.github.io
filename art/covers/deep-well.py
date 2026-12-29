"""Deepwell: a working mine in cross-section. The miner rides the hoist home with a load of ore. Off the shaft, a roof
comes down behind its posts, a flooded chamber drains, a fan clears gas that turns a lamp blue, and lava heats the rock."""
from studio import *
from mathutils import noise as mn

M = GAMES / "deepwell/crates/deepwell_app/assets/models"
scene = start(7)
sky((.05, .05, .10), .25)

W, TOP, BOTTOM, DEPTH = 12, 0, -23, 5      # cells left and right of the shaft, and layers going back

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

LAYERS = [(-1, "5a8a3c"), (-5, "a4562f"), (-10, "56657f"), (-14, "64507a"), (-18, "7a3a28"), (-99, "34343f")]
def soil(z):
    return srgb(next(h for d, h in LAYERS if z >= d))

# Rooms cut into the rock: centre, half width, half height.
ROOMS = [((7.6, -5.4), 3.5, 1.9), ((7.6, -13.2), 3.7, 2.0), ((0, -18.8), 7.4, 4.3)]
DRIFTS = [(-12, -3, -5, -2), (-12, -3, -12, -8)]       # left, right, floor, roof: dug square, as a miner would
def hollow(x, z):
    if abs(x) < 3.3 and z > -19:
        return True
    if any(a <= x <= b and lo < z < hi for a, b, lo, hi in DRIFTS):
        return True
    n = mn.noise(Vector((x * .45, z * .45, 3))) * .55
    return any(((x - cx) / a) ** 2 + ((z - cz) / b) ** 2 < 1 + n for (cx, cz), a, b in ROOMS)

bpy.ops.mesh.primitive_cube_add(size=.985, location=(0, 0, -9999))
cube = bpy.context.object
m = cube.modifiers.new("b", "BEVEL"); m.width, m.segments = .055, 2
bpy.ops.object.modifier_apply(modifier="b")
stone = bpy.data.materials.new("stone"); p = shader(stone); grit(stone, 3.4, .35, rough=(.55, .95))
info = stone.node_tree.nodes.new("ShaderNodeObjectInfo"); stone.node_tree.links.new(info.outputs["Color"], p.inputs["Base Color"])
cube.data.materials.append(stone)
ores = {k: (lambda c, g, pw: matte(k, c, .25, .3, g, pw))(*v) for k, v in {
    "copper": (srgb("fb9a4b"), (1, .35, .08), .12), "teal": (srgb("30e1b9"), (.05, 1, .75), .7), "violet": (srgb("a884f3"), (.45, .15, 1), .8), "ember": (srgb("ea4f36"), (1, .12, .02), 1.6), "gold": (srgb("f9c22b"), (1, .55, .08), 2)}.items()}
nugget = {}
for k, mat in ores.items():
    d = cube.data.copy(); d.materials.clear(); d.materials.append(mat); nugget[k] = d

def block(x, y, z, color=None, mesh=None, size=1.0):
    o = put(bpy.data.objects.new("block", mesh or cube.data)); o.location = (x, y, z); o.scale = (size,) * 3
    if color:
        o.color = (*color, 1)
    return o

for zi in range(TOP - 1, BOTTOM - 3, -1):
    for x in range(-W, W + 1):
        z = zi + .5
        void = hollow(x, z)
        for y in range(DEPTH):
            if void and y < DEPTH - 1:
                continue
            if not void and y > 0 and not any(hollow(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and zi != TOP - 1:
                continue
            c = soil(zi if y or zi != TOP - 1 else -1); k = random.uniform(.72, 1.18) * (.55 if void else 1)
            jut = 0 if y else random.choice((0, 0, 0, .06, .12, -.05))
            block(x, y - jut, z, tuple(v * k for v in c))
        if not void and random.random() < .33 and mn.noise(Vector((x * .3 + 9, z * .3, 0))) > .12:
            kind = "copper" if z > -5 else "teal" if z > -10 else "violet" if z > -14 else "ember"
            for _ in range(5):
                block(x + random.uniform(-.36, .36), -.52, z + random.uniform(-.36, .36), mesh=nugget[kind], size=random.uniform(.13, .3))

wood, iron, brass = matte("wood", srgb("8a5a36"), .75), matte("iron", srgb("2e3440"), .4, .8), matte("brass", srgb("b8843a"), .28, 1)
grit(wood, 5, .5, stretch=(1, 1, .15)); grit(iron, 9, .2, rough=(.25, .6)); grit(brass, 6, .25, rough=(.18, .5))
def beam(a, b, r, mat=wood):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2); o = bpy.context.object
    o.scale = (r, r, (b - a).length); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(mat)
    v = o.modifiers.new("b", "BEVEL"); v.width = .04
    return o

lamp_glass = matte("lamp", (1, .6, .2), glow=(1, .48, .12), power=60)
def lamp(x, y, z, watts=160, color=(1, .46, .14)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(x, y, z)); bpy.context.object.data.materials.append(lamp_glass)
    beam((x, y, z + .12), (x, y, z + .5), .04, iron); beam((x, y, z - .2), (x, y, z - .12), .26, iron)
    light("POINT", (x, y - .25, z), watts, color, .14)

# The shaft: timber sets, a ladder on each side, a hoist rope.
for z in range(-3, -16, -4):
    for x in (-3.1, 3.1):
        beam((x, .2, z - 2), (x, .2, z + 2), .3); beam((x, 3.4, z - 2), (x, 3.4, z + 2), .3)
    beam((-3.3, .2, z + 1.9), (3.3, .2, z + 1.9), .32); beam((-3.1, .2, z + .5), (-1.8, .2, z + 1.8), .2); beam((3.1, .2, z + .5), (1.8, .2, z + 1.8), .2)
for side in (-2.2,):
    beam((side - .4, 3.0, 0.8), (side - .4, 3.0, -15.5), .11); beam((side + .4, 3.0, 0.8), (side + .4, 3.0, -15.5), .11)
    for k in range(32):
        beam((side - .4, 3.0, .5 - k * .5), (side + .4, 3.0, .5 - k * .5), .08)

# Headframe and shed against the last of the light.
for s in (-1, 1):
    beam((s * 3.0, .6, 0), (s * .8, 1.6, 6.0), .3); beam((s * 3.0, 3.4, 0), (s * .8, 2.4, 6.0), .3)
for z in (1.6, 3.1, 4.6):
    r = 3.0 - z * .37
    beam((-r, 1, z), (r, 1, z), .2); beam((-r, 1, z), (r - .5, 1.2, z + 1.4), .12); beam((r, 1, z), (-r + .5, 1.2, z + 1.4), .12)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.1, location=(0, 2, 6.4), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(iron)
for k in range(6):
    a = k * math.pi / 3; beam((0, 2, 6.4), (math.cos(a), 2, 6.4 + math.sin(a)), .07, iron)
for x in (-.9, .9):
    beam((x, 2, 6.4), (x, 2, -2.6), .05, iron)
for x0, w, h in ((-7.6, 1.9, 1.9), (7.8, 1.4, 1.6)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x0, 2.2, h / 2)); o = bpy.context.object; o.scale = (w * 2, 2.6, h); o.data.materials.append(wood)
    me = bpy.data.meshes.new("roof"); q, r = w + .5, 1.3; me.from_pydata([(-q, -1.7, 0), (q, -1.7, 0), (0, -1.7, r), (-q, 1.7, 0), (q, 1.7, 0), (0, 1.7, r)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    me.materials.append(iron); put(bpy.data.objects.new("roof", me)).location = (x0, 2.2, h)
    bpy.ops.mesh.primitive_plane_add(size=.8, location=(x0 + .6, .86, h * .5), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(lamp_glass)
# Block trees, as they grow in the game
leaf, bark = matte("leaf", srgb("2f6b36"), .9), matte("bark", srgb("4a2f28"), .9)
for x in (-11.6, -10.3, -4.6, 5.0, 10.7, 12.0, -13.2):
    h = random.uniform(2.0, 3.6); y = random.uniform(3, 6)
    beam((x, y, 0), (x, y, h), .34, bark)
    for a, b in ((-.5, 0), (.5, 0), (-.5, 1), (.5, 1)):
        for d in (-.5, .5):
            bpy.ops.mesh.primitive_cube_add(size=.97, location=(x + a, y + d, h + .3 + b)); bpy.context.object.data.materials.append(leaf)

# Sky: a banded sunset with mountains.
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 60, 12), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (120, 60, 1)
mat = bpy.data.materials.new("sunset"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); n = t.nodes; link = t.links.new
where, sep, ramp, em, ou = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
e = ramp.color_ramp.elements; e[0].position, e[0].color = .28, (*srgb("ffb45a"), 1); e[1].position, e[1].color = .95, (*srgb("141036"), 1)
for pos, c in ((.38, "f2606a"), (.50, "a03c78"), (.66, "46307c")):
    x = e.new(pos); x.color = (*srgb(c), 1)
link(where.outputs["Generated"], sep.inputs[0]); link(sep.outputs["Y"], ramp.inputs[0]); link(ramp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.15; link(em.outputs[0], ou.inputs[0]); o.data.materials.append(mat)
for y, c, hi, seed in ((52, "6a3f78", 13, 1), (40, "3a2a5c", 8, 5)):
    vs, fs = [], []
    for k in range(121):
        x = -60 + k; h = 1 + hi * abs(mn.fractal(Vector((x * .055, seed, 0)), 1, 2, 5)) + hi * .3
        vs += [(x, y, -4), (x, y, h)]
    for k in range(120):
        fs.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    me = bpy.data.meshes.new("ridge"); me.from_pydata(vs, [], fs); me.materials.append(matte("ridge", (0, 0, 0), glow=srgb(c), power=.8)); put(bpy.data.objects.new("ridge", me))
bpy.ops.mesh.primitive_uv_sphere_add(radius=5, location=(-9, 58, 14)); bpy.context.object.data.materials.append(matte("sun", (0, 0, 0), glow=(1, .5, .2), power=2))

# The miner on the hoist platform, drawn larger than life because it is his box.
Z = -8.4
beam((-2.7, 1.2, Z), (2.7, 1.2, Z), .26).scale.y = 2.4
for x in (-2.5, 2.5):
    beam((x, 1.6, Z), (0, 2, Z + 6.6), .05, iron)
miner, body = load(M / "miner.glb", at=(-.2, .7, Z + 2.7), turn=math.radians(28), size=3.5)
for o in body:
    v = o.modifiers.new("b", "BEVEL"); v.width, v.segments = .012, 2
    for mat in o.data.materials:
        shader(mat).inputs["Roughness"].default_value = .75
# and his pick, over the shoulder
beam((-1.5, -.2, Z + 1.6), (-.7, .1, Z + 4.3), .11); beam((-1.5, .1, Z + 4.05), (-.75, .1, Z + 4.35), .2, iron); beam((-.75, .1, Z + 4.35), (.05, .1, Z + 4.15), .2, iron)
# and the ore, going home
tub = matte("tub", srgb("5a6988"), .45, .5); grit(tub, 5, .3, rough=(.3, .7))
beam((1.65, -.2, Z + .1), (1.65, -.2, Z + 1.5), 1.6, tub); beam((.8, -.2, Z + 1.5), (2.5, -.2, Z + 1.5), .16, brass).scale.y = 1.72
for _ in range(34):
    block(1.65 + random.gauss(0, .36), -.3 + random.gauss(0, .3), Z + 1.55 + random.uniform(0, .6), mesh=nugget[random.choice(("copper", "copper", "gold", "teal"))], size=random.uniform(.22, .42))
light("SPOT", (.4, -5, Z + 4), 260, (1, .75, .45), .3, to=(1.4, 0, Z + 1.6), spot=.5)
lamp(1.9, .2, Z + 3.4, 170); beam((1.9, .2, Z + 3.9), (3.1, .2, Z + 3.9), .09, iron)
light("SPOT", (.1, -1.6, Z + 5.2), 500, (1, .85, .6), .1, to=(.8, 2, Z - 11), spot=.9)
light("AREA", (-3, -9, Z + 5), 150, (1, .75, .5), 2, to=(0, 1, Z + 1.5))

# Off the shaft, top left: the posts hold, and the bare roof behind them does not.
lamp(-5.0, 1.4, -2.9)
for x in (-4.2, -6.6):
    beam((x, .4, -5), (x, .4, -2.25), .34); beam((x - .95, .4, -2.1), (x + .95, .4, -2.1), .3)
def rock(x, y, z, size, color=srgb("a4562f")):
    o = block(x, y, z, tuple(v * random.uniform(.6, 1.1) for v in color), size=size)
    o.rotation_euler = [random.uniform(0, 3) for _ in range(3)]
for k in range(60):          # what has landed, heaped against the far wall
    x = -11.4 + 3.4 * random.random() ** 1.3
    rock(x, random.uniform(-.3, 3), -4.75 + random.random() * max(.1, (-8.2 - x) * .75), random.uniform(.45, .95), srgb("b8683a"))
for k in range(16):          # and what is on its way
    rock(random.uniform(-10.8, -7.9), random.uniform(-.2, 2), random.uniform(-3.7, -1.9), random.uniform(.3, .75), srgb("b8683a"))
light("POINT", (-7.6, .2, -2.7), 260, (1, .5, .2), .25)
haze((4.4, 3, 2.6), (-9.8, 1.6, -3.6), .07, (1, .72, .5), .2)

# Top right: a flooded chamber, broken open and running out down the shaft.
water = matte("water", srgb("2ce8f5"), .06, glow=(.01, .38, .5), power=.55); shader(water).inputs["Alpha"].default_value = .62
def pool(x0, x1, z0, z1, y0=-.12, y1=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(water)
pool(4.4, 11, -7.4, -5.35); pool(3.0, 4.5, -5.95, -5.6, .1, 1.5)
foam = matte("foam", (.75, .97, 1), .4, glow=(.3, .85, 1), power=.7)
for k in range(16):          # the fall is strands, thinner as it goes
    x, y = 2.95 - k * .035 + random.uniform(-.06, .06), .1 + k * .1
    beam((x, y, -5.7), (x - .28, y, random.uniform(-14.5, -11)), random.uniform(.05, .14), water if k % 3 else foam)
sparks(110, lambda: (2.7 + random.gauss(0, .22), random.uniform(-.2, 1.7), random.uniform(-15, -5.6)), (.4, .9, 1), 1.4, (.02, .06))
light("POINT", (7.6, 1.2, -6.4), 420, (.1, .8, 1), .6); light("POINT", (2.4, -.6, -7.4), 60, (.2, .8, 1), .4)
lamp(9.4, 1.4, -4.4, 90)

# Bottom left: gas. The lamp burns blue, and a fan blows good air in through its duct.
tin = matte("tin", srgb("8b9bb4"), .35, .85); grit(tin, 7, .15, rough=(.25, .5))
def pipe(a, b, r, mat=tin):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=(b - a).length, location=(a + b) / 2); o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(mat)
pipe((-10.8, 1.2, -8.9), (-5.2, 1.2, -8.9), .36)
for x in (-10.8, -9.4, -8.0, -6.6, -5.2):
    pipe((x - .07, 1.2, -8.9), (x + .07, 1.2, -8.9), .43, iron)
pipe((-5.2, 1.2, -8.9), (-4.5, 1.2, -8.9), .8, brass); pipe((-4.52, 1.2, -8.9), (-4.44, 1.2, -8.9), .68, iron)
for k in range(6):
    a = k * math.pi / 3; beam((-4.4, 1.2, -8.9), (-4.3, 1.2 + .62 * math.cos(a), -8.9 + .62 * math.sin(a)), .17, tin)
flame = matte("blue flame", (0, 0, 0), glow=(.0, .12, 1), power=1.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.24, location=(-7.6, .3, -11.35)); o = bpy.context.object; o.scale.z = 1.7; o.data.materials.append(flame)
pipe((-7.6, .3, -12.2), (-7.6, .3, -11.75), .3, brass); pipe((-7.6, .3, -10.85), (-7.6, .3, -10.7), .3, brass)
for a in (.4, 2.5, 3.8, 5.9):
    beam((-7.6 + .27 * math.cos(a), .3 + .27 * math.sin(a), -11.8), (-7.6 + .27 * math.cos(a), .3 + .27 * math.sin(a), -10.8), .045, brass)
light("POINT", (-7.6, -.3, -11.2), 460, (.1, .32, 1), .4); light("POINT", (-9.6, 1.2, -10.6), 120, (.12, .3, 1), .6)
sparks(60, lambda: (random.uniform(-11, -4.6), random.uniform(-.2, 2.5), random.uniform(-12, -9.8)), (.2, .5, 1), 3, (.012, .035))

# Bottom right: lava, and the heat that comes off it.
lava = matte("lava", (0, 0, 0), glow=(1, .2, .01), power=2.2); crust = matte("crust", (.05, .01, .005), .8, glow=(1, .07, .002), power=.35)
slab = cube.data.copy(); slab.materials.clear(); slab.materials.append(crust)
for k in range(8):
    for d in range(4):
        block(4.7 + k * .86, d * .9 + .1, -14.98 + random.uniform(-.2, .14), mesh=slab, size=.86)
bpy.ops.mesh.primitive_plane_add(size=1, location=(7.7, 1.8, -14.62)); o = bpy.context.object; o.scale = (7, 4, 1); o.data.materials.append(lava)
light("POINT", (7.7, .3, -13.2), 420, (1, .24, .04), .9)
sparks(70, lambda: (random.uniform(4.8, 10.6), random.uniform(-.2, 2.5), -14.5 + 3 * random.random() ** 2), (1, .35, .06), 9, (.015, .05))

# The Core Vault: a door that is a machine, and awake.
V = Vector((0, 3.2, -18.6))
teal = matte("lit", (0, 0, 0), glow=(.05, .9, .75), power=2.2); hot = matte("hot", (0, 0, 0), glow=(1, .55, .1), power=5)
def ring(r, thick, mat, y=0):
    bpy.ops.mesh.primitive_torus_add(major_segments=72, minor_segments=10, major_radius=r, minor_radius=thick, location=V + Vector((0, y, 0)), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(mat)
ring(4.2, .42, brass); ring(3.5, .10, teal, -.2); ring(2.7, .34, brass, -.15); ring(1.75, .07, hot, -.4); ring(1.3, .26, brass, -.35)
bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=4.2, depth=.5, location=V + Vector((0, .4, 0)), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(iron)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.95, location=V + Vector((0, -.3, 0))); bpy.context.object.data.materials.append(hot)
for k in range(24):
    a = k * math.pi / 12; c, s_ = math.cos(a), math.sin(a)
    beam(V + Vector((c * 4.3, -.1, s_ * 4.3)), V + Vector((c * 5.0, -.1, s_ * 5.0)), .5, brass)
for k in range(12):
    a = k * math.pi / 6 + .13; c, s_ = math.cos(a), math.sin(a)
    beam(V + Vector((c * 1.5, -.25, s_ * 1.5)), V + Vector((c * 2.6, -.2, s_ * 2.6)), .16, brass)
light("POINT", V + Vector((0, -2.4, 0)), 1500, (1, .55, .16), .9)
light("POINT", V + Vector((0, -1.5, 3)), 900, (.15, 1, .85), .8)
haze((40, 7, 30), (0, 1.6, -15), .012, (1, .92, .85), .4)
light("SUN", (0, 0, 0), 1.7, (.62, .58, 1), .3, to=(.5, 1, -.7))
light("AREA", (-9, 40, 14), 9000, (1, .5, .3), 10, to=(0, 0, 3))
def mote():
    return (random.uniform(-2.4, 2.4), random.uniform(-.5, 3), random.uniform(-18, -2))
sparks(160, mote, (1, .7, .3), 6, (.012, .035))

camera((0, -31, -3.0), (0, 0, -7.9), lens=39)
shoot("deep-well", 72, bloom=.5, contrast=1.08)
