"""Draws the pixel art for the landing page. Run: python3 art/draw.py (needs Pillow)."""
import math, random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "img"
NIGHT, CREAM, GOLD, ORANGE = "#01030e", "#feebc7", "#ffd976", "#fb9a4b"
CORAL, ROSE, PURPLE, INDIGO, PLUM = "#f2606a", "#b83a8c", "#7c4aa5", "#3b2a6b", "#1c1236"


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
        glow(im, x, y + 3, 27, ORANGE, .62, dug)
        glow(im, x, y + 3, 22, ORANGE, .2)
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


def wall(n=32):
    im, d = canvas(n, n, "#38204f")
    d.rectangle((0, 0, 15, n), fill="#3c2354")
    for x, y in ((7, 7), (23, 23)):
        d.polygon((x - 3, y, x, y - 3, x + 3, y, x, y + 3), fill="#4a2d66"); d.point((x, y), fill="#6d468c")
    return im


def floor(w=128, h=32):
    im, d = canvas(w, h, "#6b3a32"); rnd = random.Random(3)
    for r in range(4):
        y = r * 8
        d.rectangle((0, y, w, y + 7), fill=("#7a4434", "#713e33")[r % 2]); d.line((0, y, w, y), fill="#96573e"); d.line((0, y + 7, w, y + 7), fill="#4a2528")
        x = 20 + r * 29 % 60
        for xx in (x, x + 64):
            d.line((xx % w, y, xx % w, y + 7), fill="#4a2528")
        for _ in range(6):
            a = rnd.randrange(w); d.line((a, y + 4, a + 7, y + 4), fill="#653630")
    return im


def big(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def banner(logo):
    """The README picture and the link preview: the logo with both games beside it."""
    w, h = 1280, 640
    im, d = canvas(w, h, NIGHT); rnd = random.Random(8)
    for _ in range(90):
        x, y = rnd.randrange(w // 4) * 4, rnd.randrange(110) * 4
        if 400 < x < 880 and 100 < y:
            continue
        d.rectangle((x, y, x + 3, y + 3), fill=rnd.choice(("#3b2a6b", "#7c6aa8", CREAM)))
    im.alpha_composite(big(treeline(), 4), (0, h - 56 * 4))
    spot = ((w - logo.width) // 2, 70)
    under = im.crop((*spot, spot[0] + logo.width, spot[1] + logo.height)).convert("RGB")
    im.paste(ImageChops.lighter(under, logo), spot)
    for pic, x in ((skies(), 36), (well(), w - 36 - 352)):
        d.rectangle((x - 12, 188, x + 363, 475), fill="#4a2528"); d.rectangle((x - 8, 192, x + 359, 471), fill="#a5633f"); d.rectangle((x - 4, 196, x + 355, 467), fill="#4a2528")
        im.paste(big(pic, 2), (x, 200))
    return im.convert("RGB")


if __name__ == "__main__":
    logo = Image.open(OUT / "logo.png").convert("RGB")
    skies().convert("RGB").save(OUT / "tame-the-skies.png"); well().convert("RGB").save(OUT / "deep-well.png")
    frames = [hearth(i) for i in range(4)]
    sheet, _ = canvas(128 * 4, 127)
    for i, f in enumerate(frames):
        sheet.paste(f, (128 * i, 0))
    sheet.save(OUT / "hearth.png"); treeline().save(OUT / "trees.png"); wall().save(OUT / "wall.png"); floor().save(OUT / "floor.png")
    banner(logo).save(OUT / "banner.png")
    logo.crop((130, 90, 330, 290)).resize((180, 180), Image.LANCZOS).save(OUT / "icon.png")
