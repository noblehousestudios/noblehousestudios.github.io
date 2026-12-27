"""Draws the pixel art for the landing page. Run: python3 art/draw.py (needs Pillow)."""
import math, random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "img"
NIGHT, CREAM, GOLD, ORANGE = "#01030e", "#feebc7", "#ffd976", "#fb9a4b"
CORAL, ROSE, PURPLE, INDIGO, PLUM = "#f2606a", "#b83a8c", "#7c4aa5", "#3b2a6b", "#1c1236"


# The whole page is painted from the logo's dusk: a night-to-cream ramp plus three in-between shades.
PALETTE = [NIGHT, "#0f0a26", PLUM, INDIGO, "#56347f", PURPLE, "#a58fd0", "#4a2038", "#7d2f5c", ROSE, "#a8524c", CORAL, ORANGE, GOLD, CREAM]


def nearest(c):
    """Closest palette color, weighted roughly the way eyes judge difference."""
    def distance(p):
        q = rgb(p)
        mean = (c[0] + q[0]) / 2
        r, g, b = (c[n] - q[n] for n in range(3))
        return (2 + mean / 256) * r * r + 4 * g * g + (2 + (255 - mean) / 256) * b * b
    return rgb(min(PALETTE, key=distance))


def snap(im):
    """Repaint a picture using only PALETTE, keeping its transparency."""
    im = im.convert("RGBA")
    seen = {}
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if (r, g, b) not in seen:
                seen[r, g, b] = nearest((r, g, b))
            px[x, y] = seen[r, g, b] + (a,)
    return im


FRAMES = 8


def logo_frames(logo):
    """The logo with its flag flying, clouds drifting and windows flickering."""
    base = snap(logo)
    night, cream, gold = rgb(NIGHT), rgb(CREAM), rgb(GOLD)
    px = base.load()

    def lift(box, wanted):
        """Cut the pixels of one color out of a box, returning them."""
        return [(x, y) for y in range(box[1], box[3]) for x in range(box[0], box[2]) if px[x, y][:3] in wanted]

    clouds = [lift((90, 118, 185, 165), {cream}), lift((300, 138, 395, 185), {cream})]
    flag = lift((232, 72, 280, 108), {rgb(CORAL), rgb(ROSE), rgb("#7d2f5c")})
    windows = lift((180, 130, 290, 215), {gold, cream})

    def behind(x, y):
        """What the sky or sun looks like where something has been lifted away."""
        if math.hypot(x - 230, y - 199) > 128:
            return night + (255,)
        return px[186, y]

    empty = base.copy()
    ep = empty.load()
    # include the soft fringe around each cloud, or it stays behind as specks
    fringe = {(x + dx, y + dy) for c in clouds for x, y in c for dx in range(-3, 4) for dy in range(-3, 4)}
    fringe = [(x, y) for x, y in fringe if y > 100 and math.hypot(x - 230, y - 199) > 100]
    for x, y in [p for c in clouds for p in c] + fringe + flag:
        ep[x, y] = behind(x, y)

    frames = []
    for i in range(FRAMES):
        f = empty.copy()
        fp = f.load()
        turn = math.tau * i / FRAMES
        for x, y in flag:
            # the pole side stays put; the free end ripples
            wave = round(3 * math.sin(turn - (x - 232) / 7) * min(1, max(0, (x - 236) / 20)))
            fp[x, y + wave] = px[x, y]
        for n, cloud_px in enumerate(clouds):
            drift = round(5 * math.sin(turn + n * math.pi))
            for x, y in cloud_px:
                fp[x + drift, y] = px[x, y]
        if i in (3, 6):
            for x, y in windows:
                fp[x, y] = rgb(ORANGE if i == 6 and y > 185 else GOLD) + (255,)
        frames.append(f)
    return frames


def canvas(w, h, fill=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w, h), fill)
    return im, ImageDraw.Draw(im)


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def glow(im, x, y, r, color, strength, inside=None):
    """Light in three flat steps, so it stays pixel art."""
    px, c = im.load(), rgb(color)
    for j in range(max(0, y - r), min(im.height, y + r + 1)):
        for i in range(max(0, x - r), min(im.width, x + r + 1)):
            d = math.hypot(i - x, j - y) / r
            if d > 1 or (inside and not inside(i, j)):
                continue
            k = strength * (1 if d < .4 else .6 if d < .7 else .28)
            p = px[i, j]
            px[i, j] = tuple(round(p[n] + (c[n] - p[n]) * k) for n in range(3)) + (p[3],)


def cloud(d, x, y, w, color=CREAM):
    d.rectangle((x, y, x + w, y + 1), fill=color)
    d.rectangle((x + w // 5, y - 2, x + w * 4 // 5, y - 1), fill=color)
    d.rectangle((x + w * 2 // 5, y - 4, x + w * 3 // 5, y - 3), fill=color)


def skies(w=176, h=132):
    im, d = canvas(w, h, NIGHT)
    bands = ["#0b0a24", "#1a1240", "#321b5c", "#5b2676", "#8f3186", ROSE, "#dc4b78", CORAL, "#f97d58", ORANGE, "#fdb95f"]
    edges = [0, 18, 32, 44, 55, 64, 72, 79, 85, 91, 96]
    for c, y in zip(bands, edges):
        d.rectangle((0, y, w, h), fill=c)
    rnd = random.Random(4)
    for _ in range(46):
        d.point((rnd.randrange(w), rnd.randrange(46)), fill=rnd.choice([CREAM, "#a58fd0", "#a58fd0"]))
    # ringed planet, lit from the lower right where the sun is
    d.ellipse((22, 12, 46, 36), fill=PURPLE)
    d.chord((22, 12, 46, 36), -45, 135, fill="#b06ac0")
    d.line((14, 30, 54, 18), fill=GOLD, width=2)
    d.pieslice((22, 12, 46, 36), 185, 340, fill=PURPLE)
    # sun
    d.ellipse((92, 74, 136, 118), fill=GOLD)
    d.ellipse((97, 79, 131, 113), fill="#ffeeb0")
    cloud(d, 8, 68, 34, "#f7b3a0"); cloud(d, 138, 60, 30, "#f7b3a0"); cloud(d, 60, 84, 24, CREAM)
    # far and near hills
    for x in range(w):
        d.line((x, 105 - 5 * math.sin(x / 21) - 3 * math.sin(x / 9 + 1), x, h), fill="#6b2f74")
    for x in range(w):
        d.line((x, 114 - 4 * math.sin(x / 30 + 2), x, h), fill=INDIGO)
    d.rectangle((0, 121, w, h), fill=PLUM)
    # rocket and its trail, climbing from the pad
    for i in range(60):
        y = 121 - i; half = max(1, 5 - i // 12)
        off = round(1.5 * math.sin(i / 5))
        d.line((78 - half + off, y, 78 + half + off, y), fill=CREAM if i > 24 else "#f7c9a8")
        d.point((78 - half + off, y), fill="#e98a86")
    for r, c in ((9, ORANGE), (5, GOLD)):
        d.polygon((78 - r // 2, 52, 78 + r // 2, 52, 78, 52 + r + 4), fill=c)
    d.rectangle((74, 32, 82, 51), fill=CREAM); d.rectangle((80, 32, 82, 51), fill="#e2b9a0")
    d.polygon((74, 31, 82, 31, 78, 23), fill=CORAL)
    d.polygon((73, 44, 73, 53, 69, 53), fill=CORAL); d.polygon((83, 44, 83, 53, 87, 53), fill="#b83a5c")
    d.rectangle((76, 36, 79, 39), fill=INDIGO); d.point((76, 36), fill="#8fd0ff")
    # launch tower
    d.rectangle((94, 84, 100, 122), outline="#120a26")
    for y in range(84, 116, 6):
        d.line((94, y, 100, y + 6), fill="#120a26")
    d.point((97, 82), fill=CORAL)
    # headframe over the first mine
    d.line((20, 122, 28, 98, 36, 122), fill="#120a26", width=2); d.line((22, 112, 34, 112), fill="#120a26")
    d.ellipse((25, 94, 31, 100), outline="#120a26")
    d.rectangle((38, 111, 53, 122), fill="#120a26"); d.polygon((36, 111, 55, 111, 46, 104), fill="#120a26")
    for x in (41, 47):
        d.rectangle((x, 114, x + 2, 117), fill=GOLD)
    # the solar array
    for x in (118, 136, 154):
        d.line((x + 6, 118, x + 6, 123), fill="#120a26", width=2)
        d.polygon((x, 118, x + 5, 109, x + 16, 109, x + 11, 118), fill="#2f4a94")
        d.line((x + 5, 109, x + 16, 109), fill="#9fc3ff"); d.line((x + 3, 114, x + 13, 114), fill="#5f83cf")
        d.line((x + 6, 118, x + 11, 109), fill="#5f83cf")
    return im


def well(w=176, h=132):
    im, d = canvas(w, h, NIGHT)
    for c, y in ((PURPLE, 0), (ROSE, 7), (CORAL, 13), (ORANGE, 19)):
        d.rectangle((0, y, w, h), fill=c)
    rnd = random.Random(9)
    strata = [(27, "#8a4b35", "#a15d3e", "#74392f"), (58, "#41567a", "#506a90", "#344565"), (91, "#3c3150", "#4a3d61", "#2f2642"), (117, "#5e2430", "#7b2f35", "#481b2b")]
    top = [strata[0][0] + round(1.5 * math.sin(x / 13)) for x in range(w)]
    for n, (y, base, hi, lo) in enumerate(strata):
        for x in range(w):
            y0 = top[x] if n == 0 else y + round(2 * math.sin(x / 17 + n * 2) + math.sin(x / 5))
            d.line((x, y0, x, h), fill=base)
        for _ in range(150):
            x, yy = rnd.randrange(w), rnd.randrange(y + 4, min(h, y + 34))
            d.rectangle((x, yy, x + rnd.randrange(1, 5), yy + rnd.randrange(0, 2)), fill=rnd.choice((hi, lo)))
    for x in range(w):
        d.line((x, top[x], x, top[x] + 1), fill="#5f8a4a")
    # what has been dug: one shaft and four galleries
    rooms = [(80, 24, 95, 124), (18, 42, 80, 56), (95, 62, 160, 78), (30, 84, 80, 99), (95, 105, 150, 124)]
    dug = lambda i, j: any(a <= i <= c and b <= j <= e for a, b, c, e in rooms)
    for r in rooms:
        d.rectangle(r, fill="#1a1024")
    # ore in the walls
    for cx, cy, c, s in ((10, 47, "#e8854a", "#ffc08a"), (165, 70, "#5fd0c5", "#c4fff2"), (22, 92, GOLD, "#fff3c0"), (158, 114, CORAL, "#ffc4b0"), (120, 48, "#e8854a", "#ffc08a"), (56, 74, "#5fd0c5", "#c4fff2")):
        for _ in range(7):
            x, y = cx + rnd.randrange(-5, 6), cy + rnd.randrange(-4, 5)
            if not dug(x, y) and not dug(x + 1, y + 1):
                d.rectangle((x, y, x + 1, y + 1), fill=c); d.point((x, y), fill=s)
    lamps = [(48, 45), (128, 65), (56, 87), (122, 108), (87, 36)]
    for x, y in lamps:
        glow(im, x, y + 3, 24, ORANGE, .42, dug)
    wood, light = "#7a4a30", "#b87848"
    for a, b, c, e in rooms[1:]:
        d.line((a, b, c, b), fill=light); d.line((a, b + 1, c, b + 1), fill=wood)
        for x in range(a + 5, c - 2, 19):
            d.rectangle((x, b + 2, x + 1, e), fill=wood); d.point((x, b + 2), fill=light)
        d.line((a, e, c, e), fill="#3a2230")
    # ladder
    for x in (84, 91):
        d.line((x, 22, x, 124), fill=light)
    for y in range(25, 124, 4):
        d.line((85, y, 90, y), fill=wood)
    # pool at the bottom
    d.rectangle((95, 119, 150, 124), fill="#2a8fa0"); d.line((95, 119, 150, 119), fill="#a5f0e6")
    for x in (102, 118, 138):
        d.line((x, 121, x + 6, 121), fill="#5fd0c5")
    for x, y in lamps:
        d.line((x, y - 3, x, y - 1), fill="#120a18"); d.rectangle((x - 1, y, x + 1, y + 3), fill="#fff3c0"); d.point((x - 1, y), fill=GOLD); d.point((x + 1, y), fill=GOLD)
    # headframe and a hut with the light on
    d.line((76, 27, 87, 5, 99, 27), fill="#2a1530", width=2); d.line((80, 18, 95, 18), fill="#2a1530")
    d.ellipse((83, 1, 91, 9), outline="#2a1530", fill=GOLD)
    d.rectangle((112, 14, 131, 27), fill="#2a1530"); d.polygon((109, 14, 134, 14, 122, 5), fill="#46204c")
    d.rectangle((116, 17, 120, 21), fill=GOLD); d.rectangle((125, 18, 128, 27), fill=ORANGE)
    for x, s in ((22, 15), (36, 11), (152, 14), (166, 10)):
        d.polygon((x - s // 2, 28, x + s // 2, 28, x, 28 - s), fill="#46204c")
    # the miner, headlamp on, and a cart of copper
    mx, my = 112, 77
    glow(im, mx + 12, my - 8, 11, GOLD, .4, dug)
    d.rectangle((mx - 2, my - 2, mx - 1, my), fill="#241433"); d.rectangle((mx + 1, my - 2, mx + 2, my), fill="#241433")
    d.rectangle((mx - 3, my - 7, mx + 2, my - 3), fill="#4d74c0"); d.rectangle((mx - 2, my - 10, mx + 2, my - 8), fill="#f0b88c")
    d.rectangle((mx - 3, my - 12, mx + 2, my - 11), fill=GOLD); d.point((mx + 3, my - 11), fill="#ffffff")
    d.line((mx + 3, my - 5, mx + 8, my - 10), fill=light); d.line((mx + 5, my - 12, mx + 10, my - 8), fill="#d8dcec")
    d.polygon((26, 49, 42, 49, 40, 54, 28, 54), fill="#6d7690"); d.line((26, 49, 42, 49), fill="#c0cbdc")
    d.rectangle((28, 47, 40, 48), fill="#e8854a"); d.point((31, 47), fill="#ffc08a"); d.point((36, 47), fill="#ffc08a")
    d.rectangle((29, 55, 31, 56), fill="#120a18"); d.rectangle((37, 55, 39, 56), fill="#120a18")
    return im


def forge(w=176, h=132):
    """Kharzul, the Ash Forge, as the game shows it: a stone smith with a furnace for a chest."""
    im, d = canvas(w, h, NIGHT); rnd = random.Random(12)
    deep, dark, mid, hi, maroon, wine = "#0f0a26", INDIGO, PURPLE, "#a58fd0", "#4a2038", "#7d2f5c"
    # the cavern: rough blocks that the fire only half reaches
    for r, y in enumerate(range(0, 90, 11)):
        for x in range(-(r % 2) * 13, w, 26):
            d.rectangle((x, y, x + 24, y + 9), fill=rnd.choice((deep, deep, PLUM)))
    glow(im, 88, 66, 84, wine, .62)
    # molten metal running down the walls
    for x in (7, 164):
        d.rectangle((x - 2, 20, x + 7, 96), fill=NIGHT); d.rectangle((x, 22, x + 5, 96), fill=CORAL); d.rectangle((x + 1, 22, x + 3, 96), fill=ORANGE)
        for y in range(24, 94, 9):
            d.line((x + 2, y, x + 2, y + rnd.randrange(2, 6)), fill=GOLD)
        d.rectangle((x - 3, 17, x + 8, 22), fill=dark); d.line((x - 3, 17, x + 8, 17), fill=mid)
    # floor, with channels cut toward the pool
    d.rectangle((0, 94, w, h), fill=PLUM); d.line((0, 94, w, 94), fill=dark)
    for _ in range(60):
        x, y = rnd.randrange(w), rnd.randrange(97, h)
        d.line((x, y, x + rnd.randrange(2, 8), y), fill=rnd.choice((dark, dark, "#56347f")))
    for x in (-34, 30, 146, 210):
        d.line((88 + (x - 88) * .4, 104, x, h), fill=maroon, width=4); d.line((88 + (x - 88) * .4, 104, x, h), fill=CORAL)
    # the pool
    d.ellipse((38, 87, 138, 120), fill=NIGHT); d.ellipse((41, 89, 135, 117), fill=CORAL); d.ellipse((48, 92, 128, 114), fill=ORANGE)
    for x, y, n in ((52, 100, 10), (60, 107, 14), (108, 108, 12), (114, 99, 9), (82, 111, 12), (100, 113, 7)):
        d.rectangle((x, y, x + n, y + 1), fill=GOLD)
    for x, y, n in ((45, 104, 6), (70, 112, 6), (122, 104, 7), (103, 103, 5)):
        d.rectangle((x, y, x + n, y + 1), fill=wine)
    # swords it made and never handed over, left in its back
    for x, y, tx, ty in ((66, 24, 53, 5), (75, 17, 69, 1), (88, 14, 88, 0), (102, 17, 109, 1), (112, 24, 124, 6)):
        d.line((x, y, tx, ty), fill=hi, width=2)
        k = math.hypot(tx - x, ty - y); ux, uy = (tx - x) / k, (ty - y) / k
        gx, gy = tx - ux * 5, ty - uy * 5
        d.line((gx - uy * 4, gy + ux * 4, gx + uy * 4, gy - ux * 4), fill=GOLD); d.line((gx, gy, tx, ty), fill=ORANGE)
    # the back, a hill of rock
    def rock(pts, shade=mid, light=hi, cut=4):
        """Stone lit from above left, with an outline to lift it off the dark."""
        d.polygon(pts, fill=NIGHT); d.line([*pts, pts[0]], fill=NIGHT, width=3)
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        for k, c, off in ((1, "#56347f", 0), (.86, shade, 1), (.5, light, cut)):
            d.polygon([(cx + (x - cx) * k - off, cy + (y - cy) * k - off) for x, y in pts], fill=c)
    rock([(60, 44), (62, 26), (72, 15), (88, 11), (104, 15), (114, 26), (116, 44), (100, 52), (76, 52)], cut=7)
    for p in ((76, 20, 80, 27, 78, 34), (98, 18, 101, 26, 97, 32, 100, 39), (108, 30, 105, 37)):
        d.line(p, fill=dark)
    # the chest: an open furnace behind ribs
    d.polygon((60, 46, 116, 46, 113, 78, 104, 92, 72, 92, 63, 78), fill=NIGHT)
    d.polygon((65, 50, 111, 50, 108, 76, 101, 88, 75, 88, 68, 76), fill=maroon)
    inside = lambda i, j: 65 <= i <= 111 and 50 <= j <= 90
    glow(im, 88, 78, 30, CORAL, .85, inside)
    for half, tall, c in ((14, 30, CORAL), (11, 25, ORANGE), (7, 18, GOLD), (4, 10, CREAM)):
        d.polygon((88 - half, 88, 88 - half, 88 - tall * .45, 88 - half * .55, 88 - tall * .75, 88 - half * .3, 88 - tall * .55, 88 + half * .1, 88 - tall, 88 + half * .45, 88 - tall * .55, 88 + half * .75, 88 - tall * .8, 88 + half, 88 - tall * .4, 88 + half, 88), fill=c)
    for k in (-1, 1):
        for n, y in enumerate((55, 63, 71, 79)):
            tip = 12 + n
            pts = [(88 + k * 27, y - 3), (88 + k * (25 - n), y + 2), (88 + k * tip, y + 5)]
            d.line(pts, fill=NIGHT, width=5); d.line(pts, fill=hi if k < 0 else mid, width=3); d.line([(x, y0 - 1) for x, y0 in pts], fill=CREAM if k < 0 else hi)
    # the crucible it stands in
    d.polygon((70, 87, 106, 87, 102, 108, 74, 108), fill=NIGHT); d.polygon((73, 90, 103, 90, 100, 106, 76, 106), fill=maroon)
    for x in (79, 87, 95):
        d.line((x, 92, x, 105), fill=wine)
    d.rectangle((69, 85, 107, 90), fill=NIGHT); d.rectangle((70, 86, 106, 89), fill="#a8524c"); d.line((70, 86, 106, 86), fill=GOLD); d.rectangle((78, 86, 98, 87), fill=CREAM)
    # arms: rock, then iron with the heat showing through
    def limb(points, width):
        d.line(points, fill=NIGHT, width=width + 4, joint="curve"); d.line(points, fill="#56347f", width=width, joint="curve")
        d.line([(x - 1, y - 1) for x, y in points], fill=mid, width=max(1, width - 4), joint="curve")
        d.line([(x + 1, y + 1) for x, y in points], fill=ORANGE)
    limb([(44, 46), (28, 62), (30, 86)], 8)
    limb([(132, 44), (150, 56), (146, 74)], 8)
    rock([(33, 44), (35, 33), (45, 28), (57, 31), (63, 41), (58, 53), (44, 56)])
    rock([(113, 40), (118, 30), (130, 26), (142, 31), (144, 43), (134, 54), (119, 52)])
    rock([(22, 60), (28, 55), (34, 61), (31, 68), (24, 67)], cut=1); rock([(145, 54), (151, 49), (157, 55), (154, 62), (147, 61)], cut=1)
    # left hand: a hammer the size of a cart
    d.rectangle((13, 83, 47, 107), fill=NIGHT); d.rectangle((15, 85, 45, 105), fill="#56347f"); d.rectangle((15, 85, 40, 100), fill=mid); d.rectangle((15, 85, 45, 87), fill=hi); d.line((15, 85, 45, 85), fill=CREAM)
    d.rectangle((25, 85, 35, 105), fill=dark); d.line((30, 88, 30, 102), fill=ORANGE); d.line((26, 95, 34, 95), fill=ORANGE)
    # right hand: five blades still hot from the fire
    for tx, ty in ((131, 92), (140, 100), (150, 102), (160, 98), (167, 89)):
        k = math.hypot(tx - 147, ty - 76); nx, ny = -(ty - 76) / k * 3, (tx - 147) / k * 3
        mx, my = 147 + (tx - 147) * .45, 76 + (ty - 76) * .45
        blade = [(147, 76), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)]
        d.polygon(blade, fill=CREAM); d.line([*blade, blade[0]], fill=NIGHT); d.line((mx, my, tx, ty), fill=GOLD)
    rock([(140, 72), (147, 68), (154, 72), (153, 79), (146, 82), (140, 78)], cut=1)
    # the head, hung low in front of the chest, with slag for a beard
    d.polygon((77, 57, 80, 64, 84, 62, 88, 71, 91, 62, 96, 65, 99, 57), fill=NIGHT)
    d.polygon((79, 56, 81, 61, 85, 59, 88, 67, 91, 59, 95, 62, 97, 56), fill=CORAL); d.line((88, 58, 88, 64), fill=GOLD)
    rock([(76, 41), (80, 33), (88, 30), (96, 33), (100, 41), (98, 54), (92, 59), (84, 59), (78, 54)], cut=2)
    d.polygon((76, 43, 87, 47, 87, 51, 78, 48), fill=NIGHT); d.polygon((100, 43, 89, 47, 89, 51, 98, 48), fill=NIGHT)
    d.rectangle((80, 47, 84, 48), fill=GOLD); d.rectangle((92, 47, 96, 48), fill=GOLD); d.point((83, 47), fill=CREAM); d.point((93, 47), fill=CREAM)
    d.line((89, 31, 87, 35, 90, 38, 88, 42), fill=ORANGE); d.line((83, 55, 93, 55), fill=NIGHT)
    # the player, seen from behind, about a fingernail tall
    x, y = 88, 129
    d.ellipse((x - 11, y - 4, x + 11, y + 2), outline=GOLD)
    d.rectangle((x - 4, y - 4, x - 2, y), fill=NIGHT); d.rectangle((x + 2, y - 4, x + 4, y), fill=NIGHT)
    d.rectangle((x - 6, y - 15, x + 6, y - 4), fill=NIGHT); d.polygon((x - 4, y - 15, x + 4, y - 15, x + 6, y - 2, x + 2, y - 4, x, y - 1, x - 3, y - 4, x - 6, y - 2), fill=CORAL); d.line((x - 1, y - 13, x - 2, y - 5), fill=ROSE); d.line((x + 2, y - 13, x + 3, y - 5), fill=ROSE)
    d.rectangle((x - 4, y - 22, x + 4, y - 15), fill=NIGHT); d.rectangle((x - 3, y - 21, x + 3, y - 16), fill=hi); d.line((x - 3, y - 21, x + 3, y - 21), fill=CREAM)
    d.line((x - 4, y - 20, x - 7, y - 24), fill=CREAM, width=2); d.line((x + 4, y - 20, x + 7, y - 24), fill=CREAM, width=2)
    d.line((x + 9, y - 6, x + 14, y - 21), fill=NIGHT, width=4); d.line((x + 9, y - 6, x + 14, y - 21), fill=CREAM, width=2); d.line((x + 7, y - 8, x + 12, y - 6), fill=GOLD)
    d.rectangle((x - 12, y - 14, x - 6, y - 5), fill=NIGHT); d.rectangle((x - 11, y - 13, x - 7, y - 6), fill="#a8524c"); d.point((x - 9, y - 10), fill=GOLD)
    for _ in range(26):
        d.point((rnd.randrange(16, 160), rnd.randrange(4, 92)), fill=rnd.choice((ORANGE, GOLD, CORAL)))
    return im


def reach(w=176, h=132):
    """Cinder Reach: a salvage ship under a dying star."""
    im, d = canvas(w, h, NIGHT); rnd = random.Random(31)
    for _ in range(90):
        d.point((rnd.randrange(w), rnd.randrange(h)), fill=rnd.choice((INDIGO, PURPLE, "#a58fd0", CREAM)))
    # the dying star, cooling in bands
    glow(im, 134, 36, 46, ROSE, .5)
    for r, c in ((24, "#7d2f5c"), (21, CORAL), (16, ORANGE), (9, GOLD)):
        d.ellipse((134 - r, 36 - r, 134 + r, 36 + r), fill=c)
    for x0, y0, x1 in ((113, 28, 132), (130, 47, 155), (118, 40, 127), (140, 24, 150)):
        d.rectangle((x0, y0, x1, y0 + 1), fill="#4a2038")
    # jump lanes between systems
    nodes = ((14, 24), (50, 12), (82, 40), (134, 36))
    for (ax, ay), (bx, by) in zip(nodes, nodes[1:]):
        for i in range(0, 20, 2):
            d.point((round(ax + (bx - ax) * i / 20), round(ay + (by - ay) * i / 20)), fill="#a58fd0")
    for x, y in nodes[:3]:
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=CREAM); d.point((x - 3, y), fill=PURPLE); d.point((x + 3, y), fill=PURPLE)
    # a ruined moon along the bottom, with a Vael monolith on it
    d.ellipse((-60, 100, 200, 220), fill=PLUM); d.arc((-60, 100, 200, 220), 180, 360, fill="#56347f")
    for x, y, r in ((24, 116, 7), (64, 108, 4), (100, 122, 9), (158, 118, 5)):
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=NIGHT); d.arc((x - r, y - r // 2, x + r, y + r // 2), 0, 180, fill=INDIGO)
    d.polygon((138, 106, 141, 78, 147, 74, 150, 108), fill="#56347f"); d.line((141, 78, 147, 74), fill=CREAM)
    for y in (84, 91, 98):
        d.rectangle((143, y, 145, y + 2), fill=GOLD)
    # the salvage ship
    d.polygon((34, 66, 58, 56, 92, 60, 106, 68, 90, 76, 56, 78), fill="#a58fd0")
    d.polygon((34, 66, 58, 70, 106, 68, 90, 76, 56, 78), fill=PURPLE)
    d.polygon((54, 58, 66, 46, 78, 59), fill=INDIGO); d.polygon((58, 76, 66, 90, 80, 76), fill=INDIGO)
    d.line((58, 56, 92, 60), fill=CREAM); d.rectangle((88, 62, 96, 65), fill=GOLD)
    for x in (62, 70, 78):
        d.rectangle((x, 68, x + 3, 70), fill="#3b2a6b")
    for n, c in ((18, CORAL), (12, ORANGE), (6, GOLD)):
        d.polygon((34, 63, 34 - n, 67, 34, 71), fill=c)
    # raiders closing in
    for x, y in ((150, 70), (164, 88)):
        d.polygon((x - 9, y, x + 5, y - 6, x + 1, y, x + 5, y + 6), fill=CORAL); d.point((x + 6, y), fill=GOLD)
    d.line((106, 68, 124, 69), fill=CREAM)
    return im


def armchair(w=72, h=64):
    """Stands left of the fire, turned toward it."""
    im, d = canvas(w, h)
    d.rectangle((10, 57, 14, 63), fill=NIGHT); d.rectangle((52, 57, 56, 63), fill=NIGHT)
    d.rounded_rectangle((6, 2, 34, 56), 7, fill="#7d2f5c"); d.rounded_rectangle((12, 6, 38, 50), 6, fill=ROSE)
    for x, y in ((20, 14), (29, 14), (24, 23), (20, 32), (30, 32)):
        d.point((x, y), fill=GOLD)
    d.rectangle((14, 40, 58, 49), fill=CORAL); d.line((14, 40, 58, 40), fill=ORANGE)
    d.rounded_rectangle((8, 32, 62, 40), 3, fill=ROSE); d.line((11, 32, 60, 32), fill=CORAL)
    d.rectangle((8, 41, 60, 57), fill="#7d2f5c"); d.line((8, 57, 60, 57), fill="#4a2038"); d.rectangle((57, 36, 62, 57), fill="#a8524c"); d.line((62, 36, 62, 57), fill=ORANGE)
    # a blanket over the arm
    d.polygon((26, 30, 42, 30, 42, 50, 26, 50), fill=PURPLE)
    for y in (34, 40, 46):
        d.line((26, y, 42, y), fill="#a58fd0")
    for x in range(26, 43, 3):
        d.line((x, 51, x, 52), fill="#a58fd0")
    return im


def bookcase(w=60, h=92):
    """Stands right of the fire."""
    im, d = canvas(w, h); rnd = random.Random(21)
    d.rectangle((2, 4, 57, 91), fill="#4a2038"); d.rectangle((0, 2, 59, 6), fill="#7d2f5c"); d.line((0, 2, 59, 2), fill=CORAL)
    for n, y in enumerate((9, 30, 51, 72)):
        d.rectangle((6, y, 53, y + 17), fill=PLUM); d.rectangle((4, y + 17, 55, y + 19), fill="#7d2f5c"); d.line((4, y + 17, 55, y + 17), fill="#a8524c")
        x = 7
        while x < (34 if n in (0, 2) else 50):
            wide, tall = rnd.randrange(2, 5), rnd.randrange(10, 15)
            c = rnd.choice(("#7d2f5c", PURPLE, INDIGO, "#a8524c", ROSE, "#56347f", ORANGE))
            d.rectangle((x, y + 17 - tall, x + wide - 1, y + 16), fill=c); d.line((x, y + 19 - tall, x + wide - 1, y + 19 - tall), fill=GOLD if rnd.random() < .4 else "#4a2038")
            x += wide + (rnd.random() < .25)
    # a skull with a candle, and a globe
    d.rectangle((42, 18, 49, 23), fill=CREAM); d.rectangle((43, 24, 48, 25), fill=CREAM); d.point((44, 21), fill=NIGHT); d.point((47, 21), fill=NIGHT); d.rectangle((45, 14, 46, 17), fill="#a58fd0"); d.point((45, 12), fill=GOLD); d.point((45, 13), fill=ORANGE)
    d.ellipse((40, 53, 49, 62), fill=PURPLE); d.line((42, 57, 46, 56), fill=GOLD); d.line((44, 60, 47, 60), fill=GOLD); d.line((42, 65, 47, 65), fill=GOLD); d.line((45, 63, 45, 65), fill=GOLD)
    return im


def hearth(frame, w=128, h=136):
    im, d = canvas(w, h)
    # chimney breast
    d.rectangle((26, 0, 101, 46), fill="#5b4468"); d.rectangle((14, 52, 113, 119), fill="#5b4468")
    rnd = random.Random(2)
    for (x0, y0, x1, y1) in ((26, 0, 101, 46), (14, 52, 113, 119)):
        for r, y in enumerate(range(y0, y1, 8)):
            for x in range(x0 - (r % 2) * 8, x1, 16):
                a, b = max(x, x0), min(x + 14, x1)
                if b > a:
                    d.rectangle((a, y, b, min(y + 6, y1)), fill=rnd.choice(("#7d6189", "#735880", "#876a90")))
                    d.line((a, y, b, y), fill="#9c7fa3")
    # logo's sun over the mantel
    d.rectangle((44, 6, 84, 38), fill="#5a2f2e"); d.rectangle((46, 8, 82, 36), fill=PLUM)
    for y, c in ((14, GOLD), (18, ORANGE), (22, CORAL), (26, ROSE)):
        for j in range(4):
            half = int(math.sqrt(max(0, 13 ** 2 - (y + j - 27) ** 2)))
            d.line((64 - half, y + j, 64 + half, y + j), fill=c)
    d.polygon((57, 25, 71, 25, 64, 18), fill="#241546"); d.rectangle((59, 25, 69, 32), fill="#241546"); d.rectangle((63, 28, 65, 32), fill=GOLD)
    d.line((48, 33, 80, 33), fill=PURPLE)
    # mantel shelf
    d.rectangle((6, 46, 121, 52), fill="#7a4434"); d.line((6, 46, 121, 46), fill="#c07a50"); d.line((6, 52, 121, 52), fill="#4a2528")
    # one keepsake from each game, and candles
    d.rectangle((16, 34, 20, 44), fill=CREAM); d.polygon((16, 33, 20, 33, 18, 28), fill=CORAL); d.polygon((14, 45, 16, 39, 16, 45), fill=CORAL); d.polygon((22, 45, 20, 39, 20, 45), fill=CORAL)
    d.rectangle((106, 36, 114, 45), fill="#3a2a30"); d.rectangle((108, 37, 112, 43), fill=GOLD if frame % 2 else "#ffe9a8"); d.arc((106, 29, 114, 39), 180, 360, fill="#c0a090")
    d.rectangle((36, 41, 42, 45), fill=ROSE); d.rectangle((37, 36, 41, 40), fill=ROSE); d.line((35, 33, 35, 36), fill=CREAM); d.line((43, 33, 43, 36), fill=CREAM); d.point((36, 37), fill=CREAM); d.point((42, 37), fill=CREAM); d.point((38, 38), fill=GOLD); d.point((40, 38), fill=GOLD)
    for x, k in ((30, 0), (95, 1)):
        d.rectangle((x, 38, x + 2, 45), fill=CREAM); d.point((x + 1, 36 - (frame + k) % 2), fill=GOLD); d.point((x + 1, 37), fill=ORANGE)
    # firebox
    d.rectangle((34, 66, 93, 119), fill="#120a1c"); d.chord((34, 56, 93, 80), 180, 360, fill="#120a1c")
    inside = lambda i, j: 34 <= i <= 93 and j <= 119 and (j >= 68 or ((i - 63.5) / 29.5) ** 2 + ((j - 68) / 12) ** 2 <= 1)
    glow(im, 64, 110, 44 + frame % 2, "#c2453c", .6, inside)
    f = random.Random(frame + 11)
    for hgt, wide, c in ((40, 21, CORAL), (31, 16, ORANGE), (20, 11, GOLD), (10, 6, "#fff3c0")):
        tips = [(-.55, .55 + f.random() * .25), (0, .85 + f.random() * .2), (.5, .5 + f.random() * .3)]
        for x in range(-wide, wide + 1):
            top = max(t * math.exp(-((x / wide - c0) / .3) ** 2) for c0, t in tips)
            y = round(hgt * top)
            if y > 1:
                d.line((64 + x, 112 - y, 64 + x, 112), fill=c)
    for _ in range(5):
        d.point((64 + f.randrange(-18, 19), 66 + f.randrange(0, 18)), fill=GOLD)
    d.rectangle((44, 110, 84, 115), fill="#5a2f2e"); d.line((44, 110, 84, 110), fill="#a85b3c"); d.rectangle((50, 105, 78, 109), fill="#6b3830"); d.line((50, 105, 78, 105), fill="#d0703f")
    d.rectangle((42, 116, 86, 117), fill="#2b1b2c")
    # hearthstone, rug
    d.rectangle((8, 120, 119, 125), fill="#8a6d92"); d.line((8, 120, 119, 120), fill="#d79a86"); d.line((8, 125, 119, 125), fill="#4b3558")
    # the studio cat, asleep
    b = 1 if frame in (1, 2) else 0
    d.ellipse((76, 110 - b, 104, 125), fill="#2a1a3c"); d.ellipse((70, 113, 83, 124), fill="#2a1a3c")
    d.polygon((71, 116, 71, 109, 76, 113), fill="#2a1a3c"); d.polygon((78, 113, 82, 109, 82, 116), fill="#2a1a3c")
    d.arc((76, 110 - b, 104, 125), 190, 300, fill="#d98a6a"); d.line((73, 119, 75, 119), fill=CREAM); d.line((78, 119, 80, 119), fill=CREAM); d.point((76, 121), fill=CORAL)
    d.line((84, 125, 106, 125), fill="#3d2857", width=2); d.line((104, 121, 107, 124), fill="#3d2857", width=2)
    return im.crop((0, 0, w, 127))


def treeline(w=320, h=56):
    im, d = canvas(w, h); rnd = random.Random(6)
    for layer, (c, n, lo, hi, base) in enumerate((("#1d1440", 34, 14, 26, 42), ("#0f0a26", 26, 18, 34, 56))):
        d.rectangle((0, base - 6, w, h), fill=c)
        for i in range(n):
            x, t = int(i * w / n + rnd.randrange(5)), rnd.randrange(lo, hi)
            for o in (-w, 0, w):
                for k in range(3):
                    y = base - t + k * t // 4; s = 3 + k * 2 + layer
                    d.polygon((x + o - s, y + t // 3 + 2, x + o + s, y + t // 3 + 2, x + o, y), fill=c)
    return im


def night_cloud(w=64, h=16):
    """A dim cloud for the sky outside, catching a little light on top."""
    im, d = canvas(w, h)
    lumps = ((0, 9, 63, 13), (6, 6, 30, 9), (20, 3, 42, 9), (36, 6, 56, 9), (12, 13, 48, 14))
    for x0, y0, x1, y1 in lumps:
        d.rectangle((x0, y0, x1, y1), fill=INDIGO)
    for x0, y0, x1, _ in lumps[:4]:
        for x in range(x0, x1 + 1):
            if im.getpixel((x, y0 - 1))[3] == 0:
                d.point((x, y0), fill="#56347f")
    return im


def wall(n=32):
    im, d = canvas(n, n, PLUM)
    for x, y in ((7, 7), (23, 23)):
        d.polygon((x - 3, y, x, y - 3, x + 3, y, x, y + 3), fill=INDIGO); d.point((x, y), fill="#56347f")
    return im


def floor(w=128, h=32):
    im, d = canvas(w, h, "#4a2038"); rnd = random.Random(3)
    for r in range(4):
        y = r * 8
        d.rectangle((0, y, w, y + 7), fill=("#4a2038", "#4a2038")[r % 2]); d.line((0, y, w, y), fill="#7d2f5c"); d.line((0, y + 7, w, y + 7), fill="#1c1236")
        x = 20 + r * 29 % 60
        for xx in (x, x + 64):
            d.line((xx % w, y, xx % w, y + 7), fill="#1c1236")
        for _ in range(6):
            a = rnd.randrange(w); d.line((a, y + 4, a + 7, y + 4), fill="#7d2f5c")
    return im


def big(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def banner(logo):
    """The README picture and the link preview: the logo with the games in a row under it."""
    w, h = 1280, 640
    im, d = canvas(w, h, NIGHT); rnd = random.Random(8)
    for _ in range(90):
        x, y = rnd.randrange(w // 4) * 4, rnd.randrange(110) * 4
        if 400 < x < 880:
            continue
        d.rectangle((x, y, x + 3, y + 3), fill=rnd.choice(("#3b2a6b", "#7c6aa8", CREAM)))
    im.alpha_composite(big(treeline(), 4), (0, h - 56 * 4))
    spot = ((w - logo.width) // 2, -66)
    under = im.crop((*spot, spot[0] + logo.width, spot[1] + logo.height)).convert("RGB")
    im.paste(ImageChops.lighter(under, logo), spot)
    for n, pic in enumerate((skies(), well(), forge(), reach())):
        x, y = 68 + n * 300, 386
        d.rectangle((x - 12, y - 12, x + 255, y + 194), fill="#4a2528"); d.rectangle((x - 8, y - 8, x + 251, y + 190), fill="#a5633f"); d.rectangle((x - 4, y - 4, x + 247, y + 186), fill="#4a2528")
        im.paste(pic.resize((244, 183), Image.NEAREST), (x, y))
    return im.convert("RGB")


if __name__ == "__main__":
    logo = Image.open(OUT / "logo.png").convert("RGB")
    night_cloud().save(OUT / "cloud.png")
    snap(skies()).convert("RGB").save(OUT / "tame-the-skies.png"); snap(well()).convert("RGB").save(OUT / "deep-well.png"); snap(forge()).convert("RGB").save(OUT / "chaos-guardians.png")
    snap(reach()).convert("RGB").save(OUT / "cinder-reach.png")
    snap(armchair()).save(OUT / "armchair.png"); snap(bookcase()).save(OUT / "bookcase.png")
    frames = [snap(hearth(i)) for i in range(4)]
    sheet, _ = canvas(128 * 4, 127)
    for i, f in enumerate(frames):
        sheet.paste(f, (128 * i, 0))
    sheet.save(OUT / "hearth.png"); snap(treeline()).save(OUT / "trees.png"); snap(wall()).save(OUT / "wall.png"); snap(floor()).save(OUT / "floor.png")
    strip, _ = canvas(logo.width * FRAMES, logo.height)
    for i, f in enumerate(logo_frames(logo)):
        strip.paste(f, (logo.width * i, 0))
    strip.convert("RGB").save(OUT / "logo-animated.png", optimize=True)
    still = snap(logo).convert("RGB")
    snap(banner(still)).convert("RGB").save(OUT / "banner.png")
    still.crop((130, 90, 330, 290)).resize((180, 180), Image.NEAREST).save(OUT / "icon.png")
