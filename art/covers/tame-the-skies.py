"""Tame the Skies: a rocket climbing out of the dawn on the game's own title screen.

The planet, the sun and the city lights are the title screen itself, captured at 1200 by 1500 with the menu hidden:
    python3 art/covers/tame-the-skies.py --backdrop=title.png
"""
from studio import *

backdrop = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--backdrop=")), None)
scene = start(3)
sky((.05, .07, .11), .5)

white, black, steel = matte("white", (.78, .78, .76), .35, .1), matte("black", (.02, .022, .028), .4, .2), matte("steel", (.45, .43, .4), .3, 1)
amber = matte("amber", (.85, .38, .07), .4)
for m in (white, black, steel, amber):
    grit(m, 5, .06, stretch=(1, 1, .3), rough=(.25, .55))
rocket = put(bpy.data.objects.new("rocket", None))

def turned(profile, mat, at=(0, 0), n=64):
    """A shape turned on a lathe: pairs of height and radius."""
    vs, fs = [], []
    for z, r in profile:
        for k in range(n):
            a = k * math.tau / n; vs.append((at[0] + math.cos(a) * r, at[1] + math.sin(a) * r, z))
    for i in range(len(profile) - 1):
        for k in range(n):
            j = (k + 1) % n; fs.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    me = bpy.data.meshes.new("turned"); me.from_pydata(vs, [], fs); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    o = put(bpy.data.objects.new("turned", me)); o.parent = rocket
    e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = .6
    return o

def nose(z, r, h, n=14):
    return [(z + h * k / n, r * math.sqrt(max(0, 1 - (k / n) ** 1.7)) + .002) for k in range(n + 1)]

turned([(0, .5), (4.6, .5)], white)
turned([(4.6, .5), (4.62, .515), (4.95, .515), (4.97, .5)], black)
turned([(4.97, .5), (6.9, .5)], white)
turned([(6.9, .5), (6.92, .51), (7.02, .51), (7.25, .60)], black)
turned([(7.25, .60), (8.4, .60)] + nose(8.4, .60, 1.7)[1:], white)
turned([(8.05, .606), (8.2, .606)], amber)
turned([(2.2, .505), (3.2, .505)], black)
for z in (1.0, 1.9, 3.7, 5.6, 6.3, 7.6):
    turned([(z, .5 if z < 7 else .6), (z + .01, (.5 if z < 7 else .6) + .008), (z + .05, (.5 if z < 7 else .6) + .008), (z + .06, .5 if z < 7 else .6)], steel)
for k in range(4):
    a = k * math.pi / 2 + .5; x, y = math.cos(a) * .82, math.sin(a) * .82
    turned([(-.1, .30), (3.6, .30)] + nose(3.6, .30, 1.0)[1:], white, (x, y))
    turned([(3.2, .304), (3.5, .304)], amber, (x, y)); turned([(.1, .305), (.75, .305)], black, (x, y))
    turned([(-.1, .16), (-.45, .26)], steel, (x, y))
for k in range(5):
    a = k * math.tau / 5; turned([(0, .1), (-.4, .17)], steel, (math.cos(a) * .27, math.sin(a) * .27) if k else (0, 0))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
box = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); box.materials.append(steel)
for _ in range(90):   # pipes, hatches and brackets
    a, z = random.uniform(0, 6.28), random.uniform(.2, 6.8); o = put(bpy.data.objects.new("fit", box)); o.parent = rocket
    o.location = (math.cos(a) * .505, math.sin(a) * .505, z); o.rotation_euler = (0, 0, a); o.scale = (.025, random.uniform(.02, .07), random.choice((.05, .08, .9)))

def fire(at, r, length, power):
    for rr, ll, pw, c in ((1, 1, power, (1, .42, .1)), (.55, .5, power * 4, (1, .8, .5))):
        o = turned([(-.4 - length * ll * t, r * rr * (.75 + 1.1 * t) * (1 - t ** 3)) for t in [k / 24 for k in range(25)]], None, at)
        mat = bpy.data.materials.new("fire"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); n = t.nodes; link = t.links.new
        where, sep, fall, em, ou = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
        link(where.outputs["Generated"], sep.inputs[0]); link(sep.outputs["Z"], fall.inputs[0]); fall.inputs["To Max"].default_value = pw; em.inputs[0].default_value = (*c, 1)
        link(fall.outputs[0], em.inputs[1]); link(em.outputs[0], ou.inputs["Volume"]); o.data.materials.clear(); o.data.materials.append(mat)
for k in range(4):
    a = k * math.pi / 2 + .5; fire((math.cos(a) * .82, math.sin(a) * .82), .24, 4.6, 2.2)
fire((0, 0), .42, 5.6, 2)

rocket.location = (.55, 0, .2)
rocket.rotation_euler = (math.radians(-30), math.radians(17), .3)

# The trail it leaves, filling the bottom of the picture.
bpy.context.view_layer.update()
base = rocket.matrix_world @ Vector((0, 0, -2.5)); down = (rocket.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
points = [base + down * k for k in (.4, 4, 11, 19)]
def along(t):
    a, b, c, d = points; u = 1 - t
    return a * u ** 3 + b * 3 * u * u * t + c * 3 * u * t * t + d * t ** 3
puff = matte("puff", (.86, .84, .82), 1); grit(puff, 5, .5, rough=(1, 1))
p = shader(puff); p.inputs["Subsurface Weight"].default_value = .8; p.inputs["Subsurface Radius"].default_value = (1, .8, .6); p.inputs["Subsurface Scale"].default_value = .4; p.inputs["Specular IOR Level"].default_value = 0
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(0, 0, 0)); ball = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); ball.materials.append(puff)
from mathutils import noise as mn
for v in ball.vertices:
    v.co *= 1 + .13 * mn.fractal(v.co * 1.8, 1, 2, 4)
for f in ball.polygons: f.use_smooth = True
t_ = 0
while t_ < 1:
    r = .5 + t_ ** .7 * 7
    for _ in range(16):
        d = Vector([random.gauss(0, 1) for _ in range(3)]).normalized(); s = r * random.uniform(.2, .46)
        o = put(bpy.data.objects.new("puff", ball)); o.location = along(t_) + d * (r - s * .5); o.scale = (s,) * 3; o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]
    t_ += r * .16 / 20 + .002

light("SUN", (0, 0, 0), 7, (1, .82, .56), .04, to=(0, -1, -.16))
light("AREA", (-7, -9, 3), 900, (.55, .72, 1), 6, to=(0, 0, 3))
light("AREA", (8, -4, 8), 700, (1, .8, .55), 4, to=(0, 0, 4))
light("POINT", base + Vector((0, 0, .6)), 500, (1, .5, .16), .6)
cam = camera((0, -17.5, 5.0), (.1, 0, 4.4), lens=41)

if backdrop:
    d = 900; h = d * 36 / cam.data.lens
    bpy.ops.mesh.primitive_plane_add(size=1); plane = bpy.context.object
    plane.parent, plane.location, plane.scale = cam, (0, 0, -d), (h * SIZE[0] / SIZE[1], h, 1)
    for ray in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
        setattr(plane, ray, False)
    mat = bpy.data.materials.new("backdrop"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); n = t.nodes
    im, em, ou = n.new("ShaderNodeTexImage"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"); im.image = bpy.data.images.load(str(Path(backdrop).resolve())); em.inputs[1].default_value = 1.9
    t.links.new(im.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], ou.inputs[0]); plane.data.materials.append(mat)
shoot("tame-the-skies", 72, bloom=.45, vignette=.3)
