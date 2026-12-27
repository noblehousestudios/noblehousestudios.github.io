"""Chaos Guardians: Kharzul, the Ash Forge, in the arena, and one Bulwark who has come to argue."""
from studio import *

M = GAMES / "chaos-guardians/assets/models"
scene = start(4)
sky((.012, .014, .03), .5)

arena, parts = load(M / "world/arena_stoker.glb")
elder, more = load(M / "creatures/elder_stoker.glb", at=(0, 1.5, 0))
hero, few = load(M / "creatures/bulwark.glb", at=(-2.3, -13.4, 0), turn=.35, size=1.5)

for mat in bpy.data.materials:
    if not mat.node_tree:
        continue
    p = shader(mat)
    if mat.name.startswith("glow"):
        p.inputs["Emission Color"].default_value = (1, .17, .018, 1)
        for l in list(p.inputs["Emission Color"].links):
            mat.node_tree.links.remove(l)
        p.inputs["Emission Strength"].default_value = 2.2
    elif mat.name.startswith("body"):
        grit(mat, 2.2, .75, rough=(.35, .95))
    else:
        grit(mat, 9, .3, rough=(.2, .6))

# The fire in its chest: a flame shape filled with a glowing volume.
def flame(at, size, power, seed):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=at)
    o = bpy.context.object
    for v in o.data.vertices:
        t = (v.co.z + 1) / 2
        k = (1 - t) ** .75 * 1.25 + .02
        v.co.x *= k; v.co.y *= k
        v.co.z = v.co.z * (1 + .25 * t)
    o.scale = size
    mat = bpy.data.materials.new("flame"); mat.use_nodes = True
    t = mat.node_tree; t.nodes.clear(); n = t.nodes; link = t.links.new
    where, map_, noise = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
    map_.inputs["Scale"].default_value = (1.7, 1.7, .7); map_.inputs["Location"].default_value = (seed, 0, 0)
    noise.inputs["Scale"].default_value = 2.2; noise.inputs["Detail"].default_value = 6; noise.inputs["Distortion"].default_value = 1.1
    cut, sep = n.new("ShaderNodeMapRange"), n.new("ShaderNodeSeparateXYZ")
    cut.inputs["From Min"].default_value, cut.inputs["From Max"].default_value = .46, .68
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (1, .06, .004, 1), (1, .5, .12, 1)
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = power
    emit, out = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    link(where.outputs["Object"], map_.inputs[0]); link(map_.outputs[0], noise.inputs["Vector"]); link(noise.outputs[0], cut.inputs[0])
    link(cut.outputs[0], mul.inputs[0]); link(mul.outputs[0], emit.inputs[1]); link(cut.outputs[0], ramp.inputs[0]); link(ramp.outputs[0], emit.inputs[0])
    link(emit.outputs[0], out.inputs["Volume"])
    o.data.materials.append(mat)

flame((0, -2.2, 5.6), (2.0, 2.0, 3.6), 3.4, 1)
flame((-.6, -2.0, 4.4), (2.6, 2.2, 2.2), 2.2, 5)

light("POINT", (0, -3.4, 5.2), 5200, (1, .3, .07), 1.2)
light("POINT", (0, -5.5, .8), 1800, (1, .24, .04), 1.5)
light("SUN", (0, 0, 0), 1.1, (.35, .48, 1), .1, to=(.12, -.8, -.62))
light("AREA", (-13, -9, 16), 2600, (.45, .55, 1), 4, to=(0, 0, 9))
light("SPOT", (4, -23, 11), 2600, (1, .72, .5), 1, to=(-2.3, -13, 1.6), spot=.35)
haze((70, 70, 44), (0, 0, 20), .0035, (1, .7, .5), .3)

def ember():
    a, r = random.uniform(0, 6.3), random.random() ** .6 * 9
    return (math.cos(a) * r, -5 + math.sin(a) * r, random.random() ** 1.3 * 19)
sparks(420, ember, (1, .22, .02), 14, (.012, .05))

cam = camera((2.6, -24.5, 5.2), (-.2, -1, 6.6), lens=31, focus=20, fstop=2.4)
cam.data.clip_start = 8.5                # the pit wall stands between us and the fight
if DRAFT:
    print('\n'.join(f'{o.name} {o.type}' for o in arena.children_recursive))
shoot("chaos-guardians", 72, bloom=.6, contrast=1.1)
