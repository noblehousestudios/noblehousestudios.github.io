"""What the cover scenes share: a clean Blender file, a few materials, a camera and the print finish.

    pip install bpy==5.3.1 pillow numpy        (Python 3.13)
    python3 art/covers/<game>.py               writes boxes/<game>/cover.jpg
    python3 art/covers/<game>.py --draft       a quarter of the size, in /tmp
"""
import math, random, sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageFilter

SITE = Path(__file__).resolve().parents[2]
GAMES = SITE.parent                      # the games' own repositories, cloned beside this one
DRAFT = "--draft" in sys.argv
SIZE = (1280, 1600)                      # the front of a box is 8 by 10 inches


def start(seed=1):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.volume_bounces = 0
    scene.cycles.sample_clamp_indirect = 4
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("world")
    scene.world = world
    return scene


def put(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def sky(color, strength=1.0):
    tree = bpy.context.scene.world.node_tree
    node = tree.nodes.get("Background") or tree.nodes.new("ShaderNodeBackground")
    node.inputs[0].default_value = (*color, 1)
    node.inputs[1].default_value = strength
    out = tree.nodes.get("World Output") or tree.nodes.new("ShaderNodeOutputWorld")
    tree.links.new(node.outputs[0], out.inputs[0])


def load(path, at=(0, 0, 0), turn=0.0, size=1.0, tilt=(0, 0)):
    """Bring in a model from one of the games, under one handle."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    handle = put(bpy.data.objects.new(Path(path).stem, None))
    for o in new:
        if o.parent is None:
            o.parent = handle
        if o.type == "EMPTY":
            o.hide_render = False
    handle.location, handle.scale = at, (size,) * 3
    handle.rotation_euler = (tilt[0], tilt[1], turn)
    return handle, [o for o in new if o.type == "MESH"]


def camera(at, to, lens=35, focus=None, fstop=2.8, roll=0.0):
    data = bpy.data.cameras.new("camera")
    data.lens, data.sensor_fit, data.sensor_height = lens, "VERTICAL", 36
    data.clip_end = 5000
    cam = put(bpy.data.objects.new("camera", data))
    cam.location = at
    cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    if focus is not None:
        data.dof.use_dof, data.dof.focus_distance, data.dof.aperture_fstop = True, focus, fstop
    bpy.context.scene.camera = cam
    return cam


def light(kind, at, energy, color, size=1.0, to=None, spot=1.0):
    data = bpy.data.lights.new("light", kind)
    data.energy, data.color = energy, color
    if kind == "AREA":
        data.size = size
    elif kind == "SUN":
        data.angle = size
    else:
        data.shadow_soft_size = size
    if kind == "SPOT":
        data.spot_size, data.spot_blend = spot, 0.6
    obj = put(bpy.data.objects.new("light", data))
    obj.location = at
    obj.visible_camera = False
    if to is not None:
        obj.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return obj


def matte(name, color=(.5, .5, .5), rough=.7, metal=0.0, glow=None, power=0.0):
    mat = bpy.data.materials.new(name)
    p = shader(mat)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if glow:
        p.inputs["Emission Color"].default_value = (*glow, 1)
        p.inputs["Emission Strength"].default_value = power
    return mat


def shader(mat):
    mat.use_nodes = True
    tree = mat.node_tree
    for n in tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    p, out = tree.nodes.new("ShaderNodeBsdfPrincipled"), tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(p.outputs[0], out.inputs[0])
    return p


def grit(mat, scale=6.0, depth=.4, stretch=(1, 1, 1), rough=(.45, .95)):
    """Bumps and uneven shine, so that a plain surface reads as stone, soil or worn metal."""
    tree, p = mat.node_tree, shader(mat)
    n = tree.nodes
    where, map_ = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    map_.inputs["Scale"].default_value = stretch
    noise, bump, ramp = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeMapRange")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, 9
    noise.inputs["Roughness"].default_value = .65
    bump.inputs["Strength"].default_value = depth
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = rough
    link = tree.links.new
    link(where.outputs["Object"], map_.inputs[0]); link(map_.outputs[0], noise.inputs["Vector"])
    link(noise.outputs[0], bump.inputs["Height"]); link(bump.outputs[0], p.inputs["Normal"])
    link(noise.outputs[0], ramp.inputs[0]); link(ramp.outputs[0], p.inputs["Roughness"])
    return noise


def haze(size, at, density, color=(1, 1, 1), lean=.5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    box = bpy.context.object
    box.scale = size
    mat = bpy.data.materials.new("haze")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    v, out = tree.nodes.new("ShaderNodeVolumeScatter"), tree.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value = (*color, 1), density
    v.inputs["Anisotropy"].default_value = lean
    tree.links.new(v.outputs[0], out.inputs["Volume"])
    box.data.materials.append(mat)
    return box


def sparks(count, where, color, power, size=(.01, .05)):
    """Embers, dust and stars: one small mesh used many times. where() gives a place."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, -9999))
    mesh = bpy.context.object.data
    mesh.materials.append(matte("spark", (0, 0, 0), glow=color, power=power))
    for _ in range(count):
        o = put(bpy.data.objects.new("spark", mesh))
        o.location = where()
        r = size[0] + (size[1] - size[0]) * random.random() ** 3
        o.scale = (r, r, r * random.uniform(1, 2))


def shoot(name, samples=160, bloom=.5, threshold=.72, vignette=.35, clear=False, contrast=1.0, out="cover.jpg"):
    """Render, then finish: bloom around the lights, a darker rim and a little film grain."""
    scene = bpy.context.scene
    scene.cycles.samples = 24 if DRAFT else samples
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    scene.render.resolution_percentage = 35 if DRAFT else 100
    scene.render.film_transparent = clear
    raw = Path(f"/tmp/w/{name}-{'draft' if DRAFT else 'full'}.png")
    raw.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(raw)
    bpy.ops.render.render(write_still=True)
    if clear:
        return raw
    return finish(Image.open(raw).convert("RGB"), name, bloom, threshold, vignette, contrast, out)


def finish(im, name, bloom=.5, threshold=.72, vignette=.35, contrast=1.0, out="cover.jpg"):
    w, h = im.size
    a = np.asarray(im, np.float32) / 255
    small = Image.fromarray((np.clip((a - threshold) / (1 - threshold), 0, 1) * 255).astype(np.uint8)).resize((w // 4, h // 4))
    for r, k in ((3, .5), (9, .35), (28, .3)):
        glow = np.asarray(small.filter(ImageFilter.GaussianBlur(r * w / 1280)).resize((w, h), Image.BICUBIC), np.float32) / 255
        a = 1 - (1 - a) * (1 - np.clip(glow * k * bloom * 2, 0, 1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((x / w - .5) ** 2 + (y / h - .5) ** 2) / .5
    a *= (1 - vignette * d)[..., None]
    a = np.clip((a - .5) * contrast + .5, 0, 1)
    a += np.random.default_rng(1).normal(0, .009, (h, w, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    path = Path(f"/tmp/w/{name}-draft.jpg") if DRAFT else SITE / "boxes" / name / out
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=93)
    print("wrote", path)
    return path
