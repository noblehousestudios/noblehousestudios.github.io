"""The room at the foot of the page: img/fireside.webp. img/fireside-small.webp is its middle, for phones. The flames are drawn by flames.py and laid over it by the page.

    python3 art/room/fireside.py [--draft]
"""
from parts import *
from mathutils import noise as mn        # comes with bpy, so after it

scene = start(11)
sky((.10, .07, .06), .3)
scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
brass, iron = matte("brass", (.72, .42, .15), .28, 1), matte("iron", (.03, .028, .03), .5, .7)
grit(brass, 9, .05, rough=(.2, .42))

# ---- The room -----------------------------------------------------------------------------------------------
block((0, -3, -.06), (16, 8, .12), walnut((.62, .5, .45), .5, .3, 0), 0)
block((0, .1, 2.6), (16, .2, 5.4), walnut((.62, .5, .46)), 0)
trim = walnut((.9, .74, .66))
block((0, -.05, .14), (16, .1, .28), trim, .03)
for x in (-6.6, -4.7, -2.8, 2.8, 4.7, 6.6):
    for a, b, w, h in ((0, 1.35, 1.56, .07), (0, -1.35, 1.56, .07), (-.75, 0, .07, 2.7), (.75, 0, .07, 2.7)):
        block((x + a, -.03, 2 + b), (w, .08, h), trim, .025)

# ---- The fireplace ------------------------------------------------------------------------------------------
stones = []
for k in range(5):
    g = random.uniform(.13, .27); m = matte("stone", (g, g * .86, g * .74), .9); grit(m, 7, .5, rough=(.7, 1)); stones.append(m)
mortar = matte("mortar", (.09, .08, .075), 1); grit(mortar, 20, .5)

def stone(at, size):
    o = block(at, size, random.choice(stones), 0)
    o.modifiers.new("round", "BEVEL").width = .035; o.modifiers["round"].segments = 2
    s = o.modifiers.new("fine", "SUBSURF"); s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 3, 4
    t = bpy.data.textures.get("rough") or bpy.data.textures.new("rough", "CLOUDS"); t.noise_scale, t.noise_depth = .16, 3
    d = o.modifiers.new("rough", "DISPLACE"); d.texture, d.strength, d.mid_level, d.texture_coords = t, .05, .5, "GLOBAL"

def wall(x0, x1, z0, z1, y, deep, hole=None):
    """Courses of stone of uneven length, around an opening."""
    z = z0
    while z < z1 - .05:
        h = min(random.uniform(.15, .24), z1 - z); h = z1 - z if z1 - z - h < .1 else h
        x = x0
        spans = [(x0, x1)]
        if hole and z + h / 2 < hole[2]: spans = [(x0, hole[0]), (hole[1], x1)]
        for a, b in spans:
            x = a
            while x < b - .02:
                w = random.uniform(.24, .5); w = b - x if b - x - w < .16 else w
                stone((x + w / 2, y - deep / 2 + random.uniform(-.015, .015), z + h / 2), (w - .018, deep, h - .018)); x += w
        z += h

HOLE = (-.82, .82, 1.13)
wall(-1.6, 1.6, .1, 1.62, -.35, .3, HOLE)
wall(-1.25, 1.25, 1.8, 4.9, -.2, .25)
for x in (-1.2, 1.2): block((x, -.3, .86), (.76, .3, 1.52), mortar, 0)
block((0, -.3, 1.38), (1.7, .3, .46), mortar, 0); block((0, -.15, 3.35), (2.46, .3, 3.1), mortar, 0)
soot = matte("soot", (.012, .009, .008), 1); grit(soot, 6, .8, rough=(.9, 1))
for at, size in (((0, -.03, .7), (2, .04, 1.5)), ((-.9, -.25, .7), (.12, .5, 1.5)), ((.9, -.25, .7), (.12, .5, 1.5)), ((0, -.25, 1.2), (2, .5, .1))): block(at, size, soot, 0)
x = -1.9
while x < 1.85:                                      # the hearth
    w = min(random.uniform(.5, .8), 1.9 - x); w = 1.9 - x if 1.9 - x - w < .3 else w
    stone((x + w / 2, -.62, .05), (w - .015, 1.75, .12)); x += w
oak = walnut((1.25, 1, .86), .45, .5)
block((0, -.42, 1.72), (3.7, .62, .17), oak, .03, segments=4); block((0, -.4, 1.61), (3.4, .52, .08), oak, .02)

# ---- The fire: logs, embers and the light. No flames. -------------------------------------------------------
bark = matte("bark", (.03, .02, .014), .95); grit(bark, 5, 1, stretch=(1, 1, .25)); shader(bark)
coal = matte("coal", (.02, .012, .01), 1); n = grit(coal, 7, 1)
ramp = coal.node_tree.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .56, .74
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (0, 0, 0, 1), (1, .16, .02, 1)
coal.node_tree.links.new(n.outputs[0], ramp.inputs[0]); coal.node_tree.links.new(ramp.outputs[0], shader(coal).inputs["Emission Color"]); shader(coal).inputs["Emission Strength"].default_value = 1.8
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(0, 0, -99)); lump = bpy.context.object.data; lump.materials.append(coal)
for v in lump.vertices: v.co *= 1 + .3 * mn.fractal(v.co * 1.5, 1, 2, 4)
for _ in range(130):
    o = put(bpy.data.objects.new("coal", lump)); s = random.uniform(.03, .07); o.scale = (s,) * 3; o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]
    o.location = (random.gauss(0, .3), random.uniform(-.55, -.15), .13 + random.uniform(0, .06))
def log(a, b, r):
    a, b = Vector(a), Vector(b); L = (b - a).length
    o = turned([(0, 0), (0, r * .93)] + [(L * k / 14, r * (1 + .07 * math.sin(k * 2.1 + a.x * 9))) for k in range(15)] + [(L, r * .93), (L, 0)], bark, a, 28)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
log((-.55, -.5, .27), (.55, -.44, .27), .085); log((-.5, -.2, .28), (.52, -.24, .27), .09); log((-.42, -.4, .43), (.38, -.28, .4), .075)
for x in (-.4, .4):
    tube([(x, -.1, .2), (x, -.56, .2), (x, -.64, .3), (x, -.64, .5)], .018, iron); turned([(0, .02), (.03, .045), (.06, .04), (.09, .002)], brass, (x, -.64, .5))
    block((x, -.62, .15), (.12, .03, .1), iron, .01)
for at, w in (((0, -.36, .66), 70), ((.1, -1.0, .6), 60)):
    light("POINT", at, w, (1, .42, .13), .2).visible_glossy = False

# ---- On the mantel ------------------------------------------------------------------------------------------
TOP = 1.805
def framed(at, w, h, pic, border=.07, lean=.0):
    block(at, (w, .05, h), matte("mount", (.02, .02, .03)), 0)
    for a, b, c, d in ((0, h / 2, w + border, border), (0, -h / 2, w + border, border), (-w / 2, 0, border, h + border), (w / 2, 0, border, h + border)):
        block((at[0] + a, at[1] - .03, at[2] + b), (c, .06, d), brass, .02)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(at[0], at[1] - .03, at[2]), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.scale = (w, h, 1); o.data.materials.append(picture(matte("print", rough=.35), pic)); return o
Image.open(SITE / "boxes/tame-the-skies/cover.jpg").convert("RGB").crop((0, 330, 1280, 1130)).save("/tmp/w/painting.png")
framed((0, -.52, 2.56), 1.32, 1.32 * .625, "/tmp/w/painting.png")

wax, flame = matte("wax", (.82, .72, .52), .5), matte("flame", (1, .6, .2), glow=(1, .55, .16), power=5)
shader(wax).inputs["Subsurface Weight"].default_value = .6; shader(wax).inputs["Subsurface Scale"].default_value = .04
def candle(x, y, h, z=TOP, r=.045, holder=True):
    if holder: turned([(0, .1), (.012, .1), (.025, .05), (.05, .055), (.06, .05)], brass, (x, y, z)); z += .03
    turned([(0, r), (h - .01, r), (h, r * .85), (h - .012, r * .5), (h - .014, 0)], wax, (x, y, z), 32)
    turned([(h + t * .1, max(.0005, .017 * math.sin(math.pi * min(1, t * .85 + .1)) ** 1.2)) for t in [k / 14 for k in range(15)]], flame, (x, y, z + .01), 20)
    light("POINT", (x, y - .02, z + h + .1), 1.6, (1, .58, .24), .03)
candle(-1.5, -.45, .3); candle(-1.3, -.5, .19); candle(1.62, -.46, .24)

bone = matte("bone", (.62, .52, .38), .55); grit(bone, 7, .15, rough=(.4, .7)); shader(bone).inputs["Subsurface Weight"].default_value = .2; shader(bone).inputs["Subsurface Scale"].default_value = .03
def metaballs(name, parts, mat, res=.02):
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = res; mb.threshold = .3
    o = put(bpy.data.objects.new(name, mb))
    for x, y, z, sx, sy, sz, neg in parts:
        e = mb.elements.new(type="ELLIPSOID"); e.co, e.radius, e.size_x, e.size_y, e.size_z, e.use_negative = (x, y, z), 1, sx, sy, sz, neg
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    m = put(bpy.data.objects.new(name, me)); me.materials.clear(); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    return m
skull = metaballs("skull", [(0, .06, .25, .15, .185, .15, False), (0, -.05, .15, .10, .10, .09, False), (-.075, -.07, .17, .05, .05, .04, False), (.075, -.07, .17, .05, .05, .04, False), (0, -.08, .07, .075, .075, .055, False)], bone, .012)
hole = matte("hole", (.012, .008, .006), 1)
for x in (-.052, .052):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, -.135, .19)); o = bpy.context.object; o.scale = (.036, .045, .034); o.parent = skull; o.data.materials.append(hole)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, -.15, .135)); o = bpy.context.object; o.scale = (.014, .03, .024); o.parent = skull; o.data.materials.append(hole)
for k in range(-3, 4):
    t = block((k * .017, -.138 + abs(k) * .006, .078), (.014, .02, .034), bone, .005); t.parent = skull
    t = block((k * .017, -.136 + abs(k) * .006, .044), (.013, .02, .026), bone, .005); t.parent = skull
skull.location, skull.scale, skull.rotation_euler = (1.12, -.44, TOP - .012), (1.12,) * 3, (0, 0, -.28)

rocket = toy_rocket()
rocket.location, rocket.scale = (-1.02, -.46, TOP), (.95,) * 3

# ---- The cat, asleep on the hearth --------------------------------------------------------------------------
def coat(name, color, parts, length, count):
    """A furry shape made of ellipsoids."""
    m = matte(name, color, .5); shader(m).inputs["Specular IOR Level"].default_value = .6
    o = metaballs(name, parts, m, .015)
    p = o.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system.settings
    p.type, p.count, p.hair_length, p.render_type = "HAIR", count, length, "PATH"
    p.child_type, p.rendered_child_count, p.root_radius, p.tip_radius, p.radius_scale = "INTERPOLATED", 16, 1, .15, .0012
    p.brownian_factor, p.roughness_2, p.clump_factor = .004, .004, .15
    o.parent = cat
    return o, m
cat = put(bpy.data.objects.new("cat", None))
_, black = coat("black fur", (.022, .017, .017), [(.12, .06, .15, .34, .22, .19, False), (.26, .0, .13, .2, .19, .17, False), (-.1, .03, .14, .2, .19, .16, False),
    (-.31, -.13, .185, .125, .11, .108, False), (.36, -.13, .05, .1, .08, .05, False), (.26, -.22, .048, .11, .055, .046, False), (.12, -.26, .045, .11, .05, .042, False), (0, -.275, .042, .08, .045, .038, False)], .014, 5000)
_, white_fur = coat("white fur", (.75, .70, .64), [(-.315, -.225, .15, .055, .05, .042, False), (-.24, -.24, .04, .12, .05, .04, False), (-.40, -.2, .04, .07, .06, .04, False), (-.27, -.17, .09, .08, .07, .06, False)], .010, 2200)
pink = matte("pink", (.45, .16, .15), .5)
for x, lean in ((-.385, -.30), (-.235, .30)):          # ears: a dark one with a pink one just inside it
    for mat, r, h, y in ((black, .052, .092, -.12), (pink, .034, .066, -.141)):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=.005, depth=h, location=(x, y, .292 if mat is black else .286), rotation=(.12, lean, 0))
        o = bpy.context.object; o.scale[1] = .42; o.parent = cat; o.data.materials.append(mat)
        for f in o.data.polygons: f.use_smooth = True
block((-.315, -.292, .172), (.026, .016, .016), pink, .006).parent = cat
lid = matte("lid", (.55, .45, .30), .6)
for x in (-.372, -.258):                              # closed eyes
    tube([(x - .024, -.243, .206), (x, -.258, .197), (x + .024, -.243, .206)], .0035, lid).parent = cat
cat.location, cat.scale, cat.rotation_euler = (1.14, -1.06, .1), (1.12,) * 3, (0, 0, .1)

# ---- A leather armchair -------------------------------------------------------------------------------------
hide = matte("leather", (.20, .055, .03), .38); grit(hide, 26, .12, rough=(.3, .55))
def cushion(at, size, turn=(0, 0, 0), puff=.05):
    o = block(at, size, hide, 0); o.modifiers.new("b", "BEVEL").width = min(size) * .32; o.modifiers["b"].segments = 5
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 2; o.rotation_euler = turn; o.parent = chair; return o
chair = put(bpy.data.objects.new("chair", None))
cushion((0, 0, .30), (1.02, .95, .3)); cushion((0, -.06, .5), (.7, .82, .2)); cushion((0, .4, .88), (.92, .26, 1.0), (-.16, 0, 0))
for x in (-.5, .5):
    cushion((x, -.02, .45), (.22, .95, .6)); cushion((x * 1.02, -.05, .74), (.27, 1.0, .2)); cushion((x * .93, .3, 1.03), (.15, .42, .62), (-.12, 0, 0))
    for y in (-.38, .38): turned([(0, .025), (.1, .04), (.18, .045)], trim, (x * .86, y, 0)).parent = chair
stud = matte("button", (.13, .035, .02), .35)
for r in range(3):
    for k in range(-1 - r % 2, 2):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.018, location=((k + (.5 if r % 2 else 0)) * .22, .262 + r * .032, .78 + r * .18)); o = bpy.context.object; o.parent = chair; o.data.materials.append(stud)
chair.location, chair.rotation_euler, chair.scale = (-2.75, -1.25, 0), (0, 0, .62), (1.12,) * 3
# a lamp behind it
turned([(0, .17), (.025, .17), (.05, .03), (1.75, .016)], brass, (-3.75, -.55, 0))
shade = matte("shade", (.85, .6, .35), .9, glow=(1, .50, .20), power=.9)
turned([(1.62, .27), (1.98, .16)], shade, (-3.75, -.55, 0)); light("POINT", (-3.75, -.55, 1.78), 34, (1, .62, .32), .1)

# ---- A crate and a pile of the games ------------------------------------------------------------------------
import json
games = json.loads((SITE / "boxes/games.json").read_text())
def carton(slug, at, turn, flat=False, size=.062):
    w, h, d = 8 * size, 10 * size, 2 * size
    o = put(bpy.data.objects.new(slug, None)); o.location = at; o.rotation_euler = (math.pi / 2 if not flat else 0, 0, turn)
    # local: x to the right, y up the front, z out of the front
    sides = {"front": ((w, h), (0, 0, d / 2), (0, 0, 0)), "right": ((d, h), (w / 2, 0, 0), (0, math.pi / 2, 0)), "left": ((d, h), (-w / 2, 0, 0), (0, -math.pi / 2, 0)),
             "top": ((w, d), (0, h / 2, 0), (-math.pi / 2, 0, 0)), "bottom": ((w, d), (0, -h / 2, 0), (math.pi / 2, 0, 0)), "back": ((w, h), (0, 0, -d / 2), (0, math.pi, 0))}
    for s, (sz, p, r) in sides.items():
        bpy.ops.mesh.primitive_plane_add(size=1, location=p, rotation=r); f = bpy.context.object; f.scale = (*sz, 1); f.parent = o
        png = Path(f"/tmp/w/{slug}-{s}.png"); Image.open(SITE / f"boxes/{slug}/{s}.webp").convert("RGB").save(png)
        m = picture(matte("card", rough=.4), png); shader(m).inputs["Coat Weight"].default_value = .3; f.data.materials.append(m)
    return o
plank = walnut((1.2, 1, .8), .7, .6)
for z in (.09, .26, .43): block((2.95, -.98, z), (1.25, .04, .14), plank, .01); block((2.95, -.32, z), (1.25, .04, .14), plank, .01); block((2.33, -.65, z), (.04, .7, .14), plank, .01); block((3.57, -.65, z), (.04, .7, .14), plank, .01)
block((2.95, -.65, .52), (1.32, .74, .04), plank, .01)
d = 2 * .062
slugs = [g["slug"] for g in games]
# on their sides in a pile, spines to the room: a front that faces up, turned so that the long side looks out
for k, (s, t) in enumerate(zip([slugs[(i + 1) % len(slugs)] for i in range(4)], (.05, -.07, .1, -.02))):
    carton(s, (2.78, -.66, .54 + d * (k + .5) + .002 * k), math.pi / 2 + t, flat=True)
carton(slugs[1 % len(slugs)], (3.72, -.98, 10 * .062 / 2), -.28).rotation_euler[0] -= 0
carton(slugs[-1], (2.42, -1.35, 10 * .062 / 2), .18)

# ---- A rug, the light, the camera ---------------------------------------------------------------------------
wool = matte("wool", (.17, .035, .035), 1); grit(wool, 70, .7, rough=(1, 1)); edge = matte("edge", (.42, .28, .13), 1); grit(edge, 70, .7, rough=(1, 1))
block((0, -2.5, .012), (4.3, 1.7, .024), edge, .01); block((0, -2.5, .016), (4.1, 1.5, .026), wool, .01); block((0, -2.5, .019), (3.8, 1.2, .026), edge, .01); block((0, -2.5, .022), (3.7, 1.1, .026), wool, .01)
light("AREA", (-1.5, -7, 5.5), 150, (1, .74, .5), 5, to=(0, 0, 1.2)); light("AREA", (0, -5, 5), 22, (.7, .75, 1), 5, to=(0, 0, 1))

light("AREA", (2.2, -2.6, 1.6), 9, (1, .7, .45), .5, to=(1.1, -1.1, .2))          # so that the cat can be seen
CLOSE = "--cat" in sys.argv
camera((0, -13, 2.5), (1.1 if CLOSE else 0, 0, .1 if CLOSE else 1.42), lens=36 * 13 / (1.2 if CLOSE else 4.1))
save("fireside", (2600, 1100), 110, middle=1180)
