"""Cinder Reach: the salvage ship runs for it, past a star that is going out."""
from studio import *

M = GAMES / "cinder-reach/crates/cinder_app/assets/models"
scene = start(11)
sky((.02, .012, .035), .35)


def refit(meshes, bumps, metal, count):
    """The game's own hulls, with chamfered edges, worn plating and small fittings bolted on."""
    for o in meshes:
        for mat in o.data.materials:
            p = shader(mat)
            p.inputs["Metallic"].default_value = metal
            grit(mat, 14, .12, rough=(.25, .6))
        m = o.modifiers.new("bevel", "BEVEL"); m.width, m.segments, m.limit_method = .012, 2, "ANGLE"
        dark = matte("fitting", bumps, .45, .8); grit(dark, 20, .1, rough=(.25, .6))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -9999)); cube = bpy.context.object.data
        cube.materials.append(dark)
        faces = [f for f in o.data.polygons if f.area > .004]
        for f in random.choices(faces, weights=[f.area for f in faces], k=count):
            vs = [o.data.vertices[i].co for i in f.vertices]
            w = [random.random() ** 1.0 + .15 for _ in vs]; s = sum(w)
            c = sum((v * (k / s) for v, k in zip(vs, w)), Vector())
            g = put(bpy.data.objects.new("fitting", cube)); g.parent = o
            g.location = c
            g.rotation_euler = f.normal.to_track_quat("Z", "X").to_euler()
            g.scale = (random.uniform(.015, .10), random.uniform(.012, .045), random.uniform(.008, .035))


def burn(parent, at, r, length, color, power):
    """Engine flame along the ship's -X."""
    for k, (rr, ll, pw) in enumerate(((1, 1, power), (.55, .65, power * 4))):
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r * rr, radius2=.0, depth=length * ll)
        o = bpy.context.object; o.parent = parent
        o.location = (at[0] - length * ll / 2, at[1], at[2]); o.rotation_euler = (0, -math.pi / 2, 0)
        mat = bpy.data.materials.new("burn"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear()
        n = t.nodes; link = t.links.new
        geo, sep, fall, emit, out = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
        link(geo.outputs["Generated"], sep.inputs[0]); link(sep.outputs["Z"], fall.inputs[0])
        fall.inputs["To Min"].default_value, fall.inputs["To Max"].default_value = pw, 0
        emit.inputs[0].default_value = (*(color if k == 0 else tuple(.5 + c / 2 for c in color)), 1)
        link(fall.outputs[0], emit.inputs[1]); link(emit.outputs[0], out.inputs["Volume"])
        o.data.materials.append(mat)


ship, hull = load(M / "ship_salvage.glb", at=(0, 0, 0), turn=math.radians(-128), tilt=(math.radians(16), math.radians(-13)))
refit(hull, (.30, .33, .36), .35, 230)
for x, y, z, r in ((-1.36, .42, .22, .15), (-1.36, -.42, .22, .15), (-1.36, 0, .1, .14)):
    burn(ship, (x, y, z), r, 1.9, (.1, .75, 1), 26)

for at, turn, tilt, size in (((3.3, 6.2, 1.95), -122, (.45, -.15), 1.0), ((-3.2, 9.5, 3.0), -112, (-.5, -.12), 1.0), ((.7, 15, 4.6), -118, (.2, -.1), 1.0)):
    raider, h = load(M / "ship_tessk_raider.glb", at=at, turn=math.radians(turn), size=size, tilt=tilt)
    refit(h, (.22, .05, .04), .4, 90)
    burn(raider, (-1.55, 0, .15), .2, 1.6, (1, .16, .03), 26)

# Their shots, going wide.
shot = matte("shot", (0, 0, 0), glow=(1, .12, .03), power=14)
def bolt(a, b):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.011, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(shot)
bolt((2.6, 5.2, 1.5), (-.6, -3.6, -.2))

# The dying star: a dark crust with the fire showing through the cracks.
def ball(at, r, seg=160):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=at)
    bpy.ops.object.shade_smooth()
    return bpy.context.object
star = ball((46, 150, 46), 58)
mat = bpy.data.materials.new("star"); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); n = t.nodes; link = t.links.new
where, warp, cells, noise = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeTexNoise")
warp.inputs["Scale"].default_value, warp.inputs["Detail"].default_value = .05, 8
cells.feature, cells.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", .055
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value, noise.inputs["Distortion"].default_value = .035, 10, 1.5
mix = n.new("ShaderNodeVectorMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = (26, 26, 26)
crack, body, add = n.new("ShaderNodeMapRange"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMath")
crack.inputs["From Max"].default_value = .10; crack.inputs["To Min"].default_value, crack.inputs["To Max"].default_value = .75, 0
body.inputs["From Min"].default_value, body.inputs["From Max"].default_value = .42, .72
ramp = n.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
e[0].position, e[0].color = 0, (.035, .004, .006, 1); e[1].position, e[1].color = 1, (1, .62, .2, 1)
for pos, c in ((.3, (.30, .018, .008, 1)), (.6, (.95, .12, .012, 1)), (.82, (1, .33, .045, 1))):
    x = e.new(pos); x.color = c
emit, out = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"); emit.inputs[1].default_value = 1.5
link(where.outputs["Object"], warp.inputs["Vector"]); link(warp.outputs["Color"], mix.inputs[0]); link(where.outputs["Object"], mix.inputs[2])
link(mix.outputs[0], cells.inputs["Vector"]); link(where.outputs["Object"], noise.inputs["Vector"])
link(cells.outputs["Distance"], crack.inputs[0]); link(noise.outputs[0], body.inputs[0]); link(crack.outputs[0], add.inputs[0]); link(body.outputs[0], add.inputs[1])
link(add.outputs[0], ramp.inputs[0]); link(ramp.outputs[0], emit.inputs[0]); link(emit.outputs[0], out.inputs[0])
star.data.materials.append(mat)
# Its corona: a disc behind it that fades out from the rim.
aim = (Vector((-.35, -7.4, -.95)) - Vector((46, 150, 46))).normalized()
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=200, fill_type="NGON", location=Vector((46, 150, 46)) - aim * 30)
disc = bpy.context.object; disc.rotation_euler = aim.to_track_quat("Z", "Y").to_euler()
m = bpy.data.materials.new("corona"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes; link = t.links.new
where, long, fade, curve, noise, streak = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMath"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMath")
long.operation, curve.operation, streak.operation = "LENGTH", "POWER", "MULTIPLY"
fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 62, 175
fade.inputs["To Min"].default_value, fade.inputs["To Max"].default_value = 1, 0
curve.inputs[1].default_value = 3.2
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value, noise.inputs["Distortion"].default_value = .018, 7, 1.2
em, clear, both, ou = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeAddShader"), n.new("ShaderNodeOutputMaterial")
em.inputs[0].default_value = (1, .13, .03, 1)
link(where.outputs["Object"], long.inputs[0]); link(long.outputs["Value"], fade.inputs[0]); link(fade.outputs[0], curve.inputs[0]); link(where.outputs["Object"], noise.inputs["Vector"])
link(curve.outputs[0], streak.inputs[0]); link(noise.outputs[0], streak.inputs[1]); link(streak.outputs[0], em.inputs[1])
link(em.outputs[0], both.inputs[0]); link(clear.outputs[0], both.inputs[1]); link(both.outputs[0], ou.inputs[0])
disc.data.materials.append(m)

# What is left of its planets.
rock = matte("rock", (.10, .075, .08), .9); grit(rock, 3, .8)
rocks = []
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(0, 0, -9999)); o = bpy.context.object
    tex = bpy.data.textures.new(f"r{k}", "CLOUDS"); tex.noise_scale = .9
    from mathutils import noise as mn
    for v in o.data.vertices:
        d = mn.fractal(v.co * 1.1 + Vector((k * 9, 0, 0)), 1.0, 2.0, 5); v.co *= 1 + .42 * d
    o.data.materials.append(rock); rocks.append(o.data)
def stone(at, r):
    o = put(bpy.data.objects.new("rock", random.choice(rocks))); o.location = at; o.scale = [r * random.uniform(.6, 1.2) for _ in range(3)]; o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]
for _ in range(420):   # a belt across the star
    t_ = random.uniform(-1, 1); y = random.uniform(45, 95)
    stone((t_ * 48 + 10, y, 14 + t_ * 13 + random.gauss(0, 2.4) + (y - 60) * .15), random.random() ** 5 * 1.9 + .12)
for at, r in (((-2.7, 1.2, -1.75), .75), ((2.5, 3.5, -2.0), .8), ((-3.6, 6, -.6), .6), ((1.9, -2.2, -1.35), .22), ((-1.5, -2.4, -1.25), .16), ((3.6, 9, -.2), .7), ((-1.55, -1.6, 1.95), .1), ((-.4, 8, -2.9), 1.1)):
    stone(at, r)

light("SUN", (0, 0, 0), 9, (1, .34, .12), .12, to=(-.42, -1, -.40))
light("AREA", (-5, -5, 4), 330, (.35, .55, 1), 3, to=(0, 0, 0))
light("AREA", (4, -6, -3), 90, (.75, .35, .9), 5, to=(0, 0, 0))
def far():
    v = Vector((random.uniform(-1, 1) * .75, 1, random.uniform(-.6, 1.1))).normalized() * 900
    return v
sparks(1100, far, (.8, .85, 1), 5, (.25, 1.1))

camera((-.35, -7.0, -1.25), (.12, 0, .62), lens=44, roll=math.radians(-5))
shoot("cinder-reach", 72, bloom=.55)
