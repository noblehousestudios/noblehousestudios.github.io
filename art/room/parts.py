"""What the two pictures of the room share: the shelf's walnut, brass, and blocks with soft edges. Built on art/covers/studio.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "covers"))
from studio import *

IMG = SITE / "img"


def picture(mat, path, scale=None, turn=0.0, socket="Base Color", tint=None, glow=0.0):
    """Paint a picture on a material: by its UV map, or repeated over the object when scale is given."""
    mat.use_nodes = True
    p, tree = shader(mat), mat.node_tree
    where, map_, tex = (tree.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexImage"))
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    if scale:
        tex.projection, tex.projection_blend = "BOX", .1
        map_.inputs["Scale"].default_value = (scale,) * 3
        map_.inputs["Rotation"].default_value = (0, turn, 0) if turn else (0, 0, 0)
        map_.inputs["Location"].default_value = [random.random() for _ in range(3)]
    tree.links.new(where.outputs["Object" if scale else "UV"], map_.inputs[0])
    tree.links.new(map_.outputs[0], tex.inputs[0])
    color = tex.outputs[0]
    if tint:
        mix = tree.nodes.new("ShaderNodeMix"); mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        tree.links.new(color, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); color = mix.outputs[2]
    tree.links.new(color, p.inputs[socket])
    if glow:
        tree.links.new(tex.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    if scale:
        bump = tree.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = .25; bump.inputs["Distance"].default_value = .02
        tree.links.new(tex.outputs[0], bump.inputs["Height"]); tree.links.new(bump.outputs[0], p.inputs["Normal"])
    return mat


def walnut(tint=(1, 1, 1), scale=.4, rough=.42, turn=0.0):
    return picture(matte("walnut", rough=rough), IMG / "shelf-wood.webp", scale, turn, tint=tint)


def block(at, size, mat, soft=.02, turn=(0, 0, 0), segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=turn)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co = [c * s for c, s in zip(v.co, size)]
    if soft:
        b = o.modifiers.new("soft", "BEVEL"); b.width, b.segments = min(soft, min(size) * .49), segments
        for f in o.data.polygons:
            f.use_smooth = True
    o.data.materials.append(mat)
    return o


def turned(profile, mat, at=(0, 0, 0), n=48, lean=(0, 0, 0)):
    """A shape turned on a lathe: pairs of height and radius."""
    vs = [(math.cos(k * math.tau / n) * r, math.sin(k * math.tau / n) * r, z) for z, r in profile for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(profile) - 1) for k in range(n)]
    me = bpy.data.meshes.new("turned"); me.from_pydata(vs, [], fs); me.materials.append(mat)
    for f in me.polygons:
        f.use_smooth = True
    o = put(bpy.data.objects.new("turned", me)); o.location, o.rotation_euler = at, lean
    o.modifiers.new("edge", "EDGE_SPLIT").split_angle = .7
    return o


def tube(points, r, mat):
    c = bpy.data.curves.new("tube", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 6
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(points) - 1)
    for b, p in zip(s.bezier_points, points):
        b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = put(bpy.data.objects.new("tube", c)); c.materials.append(mat)
    return o


def toy_rocket():
    iron = matte("iron", (.03, .028, .03), .5, .7)
    white, red = matte("white", (.8, .78, .72), .35), matte("red", (.6, .05, .05), .35)
    rocket = put(bpy.data.objects.new("rocket", None))
    for o in (turned([(.1, .0), (.1, .05), (.16, .065), (.32, .07), (.42, .06)], white), turned([(.42, .06), (.5, .035), (.55, .001)], red), turned([(.05, .045), (.1, .035)], iron), turned([(.27, .0715), (.30, .0715)], red)): o.parent = rocket
    for k in range(3):
        me = bpy.data.meshes.new("fin"); me.from_pydata([(.06, 0, .22), (.06, 0, .1), (.14, 0, 0), (.14, 0, .07)], [], [(0, 1, 2, 3)]); me.materials.append(red)
        o = put(bpy.data.objects.new("fin", me)); o.modifiers.new("t", "SOLIDIFY").thickness = .012; o.rotation_euler = (0, 0, k * math.tau / 3 - 1.2); o.parent = rocket
    return rocket


def save(name, size, samples, middle):
    """Render at this size and save img/<name>.webp and its middle for phones, or a small one in /tmp/w with --draft."""
    s = bpy.context.scene
    s.cycles.samples = 20 if DRAFT else samples
    s.render.resolution_x, s.render.resolution_y = size
    s.render.resolution_percentage = 45 if DRAFT else 100
    raw = Path(f"/tmp/w/{name}.png"); raw.parent.mkdir(parents=True, exist_ok=True)
    s.render.filepath = str(raw)
    bpy.ops.render.render(write_still=True)
    if not DRAFT:
        im, x = Image.open(raw).convert("RGB"), (size[0] - middle) // 2
        im.save(IMG / f"{name}.webp", quality=80, method=6)
        im.crop((x, 0, x + middle, size[1])).save(IMG / f"{name}-small.webp", quality=80, method=6)
    print("wrote", name)
