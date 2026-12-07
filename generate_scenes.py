#!/usr/bin/env python3
"""Astral Age Sprint — 8 original flat-vector scenes for a 60s vertical pilot.
Drawn entirely in code with PIL. No photos, no borrowed art, no real people.
Scenes (7.5s each, 60s total), one arc, recurring hooded traveller + star companion.
"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")
os.makedirs(OUT, exist_ok=True)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DEEP = (8, 5, 32)
VIOLET = (43, 16, 90)
PINK = (255, 93, 162)
MAGENTA = (214, 51, 190)
CYAN = (34, 211, 238)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)
CHROME1 = (232, 238, 247)
CHROME2 = (154, 167, 189)


def vgrad(top, mid, bottom):
    """Vertical gradient image."""
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    t = np.linspace(0, 1, H)[:, None, None]
    top_a = np.array(top, dtype=float)
    mid_a = np.array(mid, dtype=float)
    bot_a = np.array(bottom, dtype=float)
    upper = t < 0.5
    col = np.where(upper, top_a + (mid_a - top_a) * (t * 2),
                   mid_a + (bot_a - mid_a) * ((t - 0.5) * 2))
    arr[:] = np.clip(col, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def soft_blob(base, cx, cy, rx, ry, color, alpha, blur=90):
    """Soft glowing ellipse."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def stars(img, seed, n, y0=0, y1=1920, bright=1.0):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x = rnd.randint(0, W - 1)
        y = rnd.randint(y0, y1 - 1)
        r = rnd.choice([1, 1, 2, 2, 3])
        c = rnd.choice([WHITE, (180, 240, 255), (255, 200, 230), (255, 240, 200)])
        a = int(rnd.randint(120, 255) * bright)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
        if r >= 3 and rnd.random() < 0.5:  # sparkle cross
            L = r * 4
            d.line([x - L, y, x + L, y], fill=c + (a // 2,), width=1)
            d.line([x, y - L, x, y + L], fill=c + (a // 2,), width=1)


def glow_shape(base, draw_fn, blur=24, passes=1):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    for _ in range(passes):
        base.alpha_composite(layer)


def moon(img, cx, cy, r, color, glow=60):
    soft_blob(img, cx, cy, r * 2, r * 2, color, 70, blur=60)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,))
    d.ellipse([cx - r + int(r * 0.35), cy - r - int(r * 0.15),
               cx + r + int(r * 0.35), cy + r - int(r * 0.15)],
              fill=(10, 8, 40, 90))


def ringed_planet(img, cx, cy, r):
    soft_blob(img, cx, cy, r * 2, r * 2, (255, 120, 180), 60, blur=70)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 150, 200, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 220, 235, 255), width=3)
    # ring
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([cx - r * 2.1, cy - r * 0.55, cx + r * 2.1, cy + r * 0.55],
               outline=(255, 210, 120, 220), width=10)
    rd.ellipse([cx - r * 2.1, cy - r * 0.55, cx + r * 2.1, cy + r * 0.55],
               outline=(255, 240, 200, 120), width=3)
    ring = ring.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(ring)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 150, 200, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 220, 235, 255), width=3)


def crystal(img, cx, base_y, w, h, body, core, tip_glow=True):
    """Faceted crystal spire."""
    pts = [(cx - w // 2, base_y), (cx - w // 2 + w // 5, base_y - int(h * 0.55)),
           (cx, base_y - h), (cx + w // 2 - w // 6, base_y - int(h * 0.5)),
           (cx + w // 2, base_y)]
    d = ImageDraw.Draw(img)
    if tip_glow:
        soft_blob(img, cx, base_y - h, w, int(h * 0.35), core, 110, blur=60)
    d.polygon(pts, fill=body + (255,))
    # facet lines
    d.line([(cx, base_y - h), (cx - w // 5, base_y)], fill=(255, 255, 255, 160), width=4)
    d.line([(cx, base_y - h), (cx + w // 6, base_y)], fill=(255, 255, 255, 120), width=4)
    # bright core crack
    glow_shape(img, lambda dd: dd.line(
        [(cx, base_y - int(h * 0.92)), (cx - 8, base_y - int(h * 0.4)),
         (cx + 10, base_y - int(h * 0.15)), (cx, base_y - 6)],
        fill=core + (255,), width=10), blur=12)
    d.line([(cx, base_y - int(h * 0.92)), (cx - 8, base_y - int(h * 0.4)),
            (cx + 10, base_y - int(h * 0.15)), (cx, base_y - 6)],
           fill=(255, 255, 255, 230), width=4)


def traveller(img, x, y, s, cloak=(38, 18, 82), rim=CYAN, staff=True,
              facing=1, eyes=PINK, cape=True):
    """Hooded traveller, standing, feet at (x, y), scale s (~1.0 = 520px tall)."""
    d = ImageDraw.Draw(img)
    hgt = 520 * s
    wdt = 250 * s
    # glow behind figure
    soft_blob(img, x, y - hgt * 0.55, int(220 * s), int(300 * s), rim, 45, blur=70)
    # cape
    if cape:
        glow_shape(img, lambda dd: dd.polygon(
            [(x - 30 * s * facing, y - hgt * 0.82),
             (x - 150 * s * facing, y - hgt * 0.12),
             (x - 120 * s * facing, y),
             (x + 60 * s * facing, y)],
            fill=rim + (70,)), blur=18)
        d.polygon([(x - 30 * s * facing, y - hgt * 0.82),
                   (x - 150 * s * facing, y - hgt * 0.12),
                   (x - 120 * s * facing, y),
                   (x + 60 * s * facing, y)], fill=(24, 10, 60, 255))
    # cloak body
    d.polygon([(x - 55 * s, y - hgt * 0.78), (x + 55 * s, y - hgt * 0.78),
               (x + wdt // 2, y), (x - wdt // 2, y)],
              fill=cloak + (255,))
    # rim light on one edge
    d.line([(x + 55 * s * facing, y - hgt * 0.78), (x + wdt // 2 * facing, y)],
           fill=rim + (255,), width=max(3, int(5 * s)))
    # hood
    hx, hy = x, y - hgt * 0.86
    d.ellipse([hx - 62 * s, hy - 62 * s, hx + 62 * s, hy + 55 * s],
              fill=cloak + (255,))
    d.polygon([(hx - 58 * s, hy - 10 * s), (hx + 58 * s, hy - 10 * s),
               (hx, hy - 95 * s)], fill=cloak + (255,))
    # face shadow + glowing eyes
    d.ellipse([hx - 42 * s, hy - 40 * s, hx + 42 * s, hy + 40 * s],
              fill=(6, 3, 18, 255))
    ex = 16 * s
    glow_shape(img, lambda dd: (
        dd.ellipse([hx - ex - 7 * s, hy - 8 * s, hx - ex + 7 * s, hy + 8 * s],
                   fill=eyes + (255,)),
        dd.ellipse([hx + ex - 7 * s, hy - 8 * s, hx + ex + 7 * s, hy + 8 * s],
                   fill=eyes + (255,))), blur=8)
    # staff
    if staff:
        sx = x + 95 * s * facing
        d.line([(sx, y), (sx, y - hgt * 1.02)], fill=(200, 170, 120, 255),
               width=max(4, int(7 * s)))
        ox, oy = sx, y - hgt * 1.08
        glow_shape(img, lambda dd: dd.ellipse(
            [ox - 26 * s, oy - 26 * s, ox + 26 * s, oy + 26 * s],
            fill=PINK + (255,)), blur=16)
        d.ellipse([ox - 20 * s, oy - 20 * s, ox + 20 * s, oy + 20 * s],
                  fill=(255, 190, 225, 255))
        d.ellipse([ox - 10 * s, oy - 10 * s, ox + 10 * s, oy + 10 * s],
                  fill=(255, 255, 255, 255))


def star_creature(img, cx, cy, s):
    """Small glowing star companion: orb body, tiny wings, big eyes."""
    soft_blob(img, cx, cy, int(120 * s), int(120 * s), GOLD, 90, blur=40)
    d = ImageDraw.Draw(img)
    # wings
    d.polygon([(cx - 30 * s, cy), (cx - 95 * s, cy - 55 * s),
               (cx - 70 * s, cy + 15 * s)], fill=(140, 240, 255, 230))
    d.polygon([(cx + 30 * s, cy), (cx + 95 * s, cy - 55 * s),
               (cx + 70 * s, cy + 15 * s)], fill=(140, 240, 255, 230))
    # body
    d.ellipse([cx - 48 * s, cy - 48 * s, cx + 48 * s, cy + 48 * s],
              fill=(255, 214, 120, 255))
    d.ellipse([cx - 48 * s, cy - 48 * s, cx + 48 * s, cy + 48 * s],
              outline=(255, 255, 255, 255), width=3)
    # eyes + smile
    d.ellipse([cx - 24 * s, cy - 12 * s, cx - 8 * s, cy + 6 * s],
              fill=(20, 10, 40, 255))
    d.ellipse([cx + 8 * s, cy - 12 * s, cx + 24 * s, cy + 6 * s],
              fill=(20, 10, 40, 255))
    d.arc([cx - 14 * s, cy + 8 * s, cx + 14 * s, cy + 28 * s], 20, 160,
          fill=(20, 10, 40, 255), width=3)


def title_text(img, text, y, size=96, color=WHITE, glow=PINK, sub=None):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(SERIF_B, size)
    # letterspaced
    tw = sum(d.textlength(ch, font=f) for ch in text) + 18 * (len(text) - 1)
    x = (W - tw) // 2
    glow_shape(img, lambda dd: _draw_spaced(dd, text, x, y, f, glow + (255,)),
               blur=14)
    _draw_spaced(d, text, x, y, f, color + (255,))
    if sub:
        fs = ImageFont.truetype(SANS_B, 40)
        sw = d.textlength(sub, font=fs)
        glow_shape(img, lambda dd: dd.text(((W - sw) // 2, y + size + 26),
                                           sub, font=fs, fill=CYAN + (255,)),
                   blur=8)
        d.text(((W - sw) // 2, y + size + 26), sub, font=fs, fill=(220, 250, 255, 255))


def _draw_spaced(d, text, x, y, f, fill):
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=f, fill=fill)
        cx += d.textlength(ch, font=f) + 18


def ground(img, y, color=(14, 8, 40)):
    d = ImageDraw.Draw(img)
    d.polygon([(0, y), (W, y - 60), (W, H), (0, H)], fill=color + (255,))


# ---------------------------------------------------------------- scenes
def scene1():
    img = vgrad((10, 6, 40), (52, 18, 100), (16, 8, 44))
    soft_blob(img, 300, 480, 520, 340, PINK, 110, blur=110)
    soft_blob(img, 780, 300, 420, 300, (140, 80, 255), 100, blur=110)
    stars(img, 11, 260)
    ringed_planet(img, 830, 330, 110)
    moon(img, 200, 210, 55, (255, 240, 210))
    ground(img, 1560)
    traveller(img, 540, 1560, 1.5, rim=PINK)
    title_text(img, "ASTRAL AGE", 1660, size=100, sub="STAR MAGIC BEGINS")
    return img


def scene2():
    img = vgrad((6, 4, 28), (30, 12, 70), (10, 6, 36))
    soft_blob(img, 540, 700, 480, 380, (120, 60, 220), 90, blur=120)
    stars(img, 22, 200)
    d = ImageDraw.Draw(img)
    cx, cy, R = 540, 820, 380
    # glowing rune circles
    for r, col, wd in [(R, CYAN, 10), (R - 55, MAGENTA, 6), (R - 130, (255, 210, 120), 5)]:
        glow_shape(img, lambda dd, r=r, col=col, wd=wd: dd.ellipse(
            [cx - r, cy - r, cx + r, cy + r], outline=col + (255,), width=wd),
            blur=14)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (255,), width=wd)
    # rune ticks around outer ring
    for k in range(24):
        a = k * math.pi / 12
        x1, y1 = cx + (R - 22) * math.cos(a), cy + (R - 22) * math.sin(a)
        x2, y2 = cx + (R + 22) * math.cos(a), cy + (R + 22) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=(200, 250, 255, 220), width=5)
    # glyph dots on inner ring
    for k in range(12):
        a = k * math.pi / 6 + 0.26
        gx, gy = cx + (R - 92) * math.cos(a), cy + (R - 92) * math.sin(a)
        d.ellipse([gx - 10, gy - 10, gx + 10, gy + 10], fill=GOLD + (255,))
    # hand reaching up from bottom — big, lit by the sigil
    hx, hy = 540, 1560
    glow_shape(img, lambda dd: dd.ellipse(
        [hx - 130, hy - 330, hx + 130, hy - 70], fill=PINK + (255,)), blur=40)
    d.polygon([(hx - 85, H), (hx - 70, hy - 190), (hx + 70, hy - 190),
               (hx + 85, H)], fill=(52, 24, 100, 255))
    d.polygon([(hx - 85, H), (hx - 70, hy - 190), (hx + 70, hy - 190),
               (hx + 85, H)], outline=CYAN + (200,), width=4)
    d.ellipse([hx - 95, hy - 290, hx + 95, hy - 100], fill=(28, 14, 64, 255))
    d.ellipse([hx - 95, hy - 290, hx + 95, hy - 100], outline=CYAN + (220,), width=4)
    d.ellipse([hx - 48, hy - 250, hx + 48, hy - 150], fill=(255, 200, 230, 255))
    d.ellipse([hx - 48, hy - 250, hx + 48, hy - 150], outline=WHITE + (255,), width=3)
    # sparks
    rnd = random.Random(7)
    for _ in range(40):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(60, 300)
        sx, sy = cx + rr * math.cos(a), cy + rr * math.sin(a)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 240, 180, 230))
    return img


def scene3():
    img = vgrad((8, 5, 34), (40, 14, 88), (12, 6, 38))
    soft_blob(img, 540, 500, 500, 320, (150, 80, 255), 100, blur=120)
    stars(img, 33, 220)
    moon(img, 880, 260, 70, (255, 235, 200))
    crystal(img, 540, 1700, 560, 1150, (150, 60, 200), PINK)
    crystal(img, 250, 1700, 260, 620, (90, 40, 160), CYAN)
    crystal(img, 830, 1700, 260, 700, (110, 50, 180), GOLD)
    ground(img, 1700)
    # light beams from crystal
    d = ImageDraw.Draw(img)
    for bx in (430, 540, 650):
        glow_shape(img, lambda dd, bx=bx: dd.polygon(
            [(bx - 12, 620), (bx + 12, 620), (bx + 40, 1700), (bx - 40, 1700)],
            fill=(255, 150, 210, 90)), blur=10)
    traveller(img, 540, 1700, 0.62, rim=PINK)
    # floating shards
    rnd = random.Random(5)
    for _ in range(14):
        sx = rnd.randint(120, 960)
        sy = rnd.randint(700, 1300)
        sz = rnd.randint(12, 34)
        d.polygon([(sx, sy - sz), (sx + sz // 2, sy), (sx, sy + sz),
                   (sx - sz // 2, sy)], fill=(200, 120, 255, 220))
    return img


def scene4():
    img = vgrad((10, 6, 40), (46, 16, 96), (14, 8, 42))
    soft_blob(img, 540, 760, 520, 360, (90, 60, 220), 95, blur=120)
    stars(img, 44, 240)
    # chrome spaceship silhouette in sky
    d = ImageDraw.Draw(img)
    glow_shape(img, lambda dd: dd.polygon(
        [(300, 300), (780, 300), (700, 360), (380, 360)], fill=CYAN + (120,)),
        blur=10)
    d.polygon([(300, 300), (780, 300), (700, 360), (380, 360)],
              fill=(210, 220, 235, 255))
    for wx in range(360, 740, 60):
        d.ellipse([wx, 318, wx + 26, 338], fill=CYAN + (255,))
    # portal: swirling interior + chrome ring
    cx, cy, R = 540, 1050, 330
    soft_blob(img, cx, cy, R + 90, R + 90, MAGENTA, 110, blur=70)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(60, 10, 110, 255))
    for k in range(5):
        rr = R - 30 - k * 48
        col = [PINK, CYAN, (160, 100, 255), GOLD, MAGENTA][k]
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], k * 50, k * 50 + 220,
              fill=col + (230,), width=16)
    # chrome ring
    for rr, wd, col in [(R + 26, 26, CHROME1), (R + 26, 8, WHITE)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (255,), width=wd)
    d.ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40],
              outline=(120, 130, 160, 160), width=4)
    ground(img, 1620)
    traveller(img, 470, 1620, 0.95, rim=CYAN, facing=1)
    return img


def scene5():
    img = vgrad((8, 5, 32), (36, 12, 80), (10, 6, 36))
    soft_blob(img, 540, 900, 500, 380, (140, 60, 200), 90, blur=120)
    stars(img, 55, 200)
    ground(img, 1600)
    # shadow sorcerer, right
    d = ImageDraw.Draw(img)
    sx, sy = 830, 1600
    soft_blob(img, sx, sy - 300, 200, 280, (150, 60, 255), 80, blur=60)
    d.polygon([(sx - 70, sy - 430), (sx + 70, sy - 430), (sx + 130, sy),
               (sx - 130, sy)], fill=(16, 6, 40, 255))
    d.ellipse([sx - 55, sy - 490, sx + 55, sy - 380], fill=(16, 6, 40, 255))
    d.ellipse([sx - 38, sy - 460, sx + 38, sy - 400], fill=(4, 2, 14, 255))
    glow_shape(img, lambda dd: (
        dd.ellipse([sx - 26, sy - 440, sx - 12, sy - 426], fill=(190, 80, 255, 255)),
        dd.ellipse([sx + 12, sy - 440, sx + 26, sy - 426], fill=(190, 80, 255, 255))),
        blur=8)
    d.line([(sx - 70, sy - 430), (sx - 130, sy)], fill=(190, 80, 255, 255), width=5)
    # duel beams — wide, bright
    glow_shape(img, lambda dd: dd.polygon(
        [(280, 1230), (540, 960), (540, 1100), (280, 1370)], fill=PINK + (220,)),
        blur=18)
    glow_shape(img, lambda dd: dd.polygon(
        [(810, 1230), (540, 960), (540, 1100), (810, 1370)],
        fill=(170, 80, 255, 220)), blur=18)
    d.polygon([(300, 1250), (540, 990), (540, 1050), (300, 1310)],
              fill=(255, 140, 205, 255))
    d.polygon([(790, 1250), (540, 990), (540, 1050), (790, 1310)],
              fill=(190, 110, 255, 255))
    # clash burst
    soft_blob(img, 540, 1020, 170, 170, WHITE, 200, blur=30)
    d = ImageDraw.Draw(img)
    for k in range(12):
        a = k * math.pi / 6
        x2, y2 = 540 + 190 * math.cos(a), 1020 + 190 * math.sin(a)
        d.line([(540, 1020), (x2, y2)], fill=(255, 240, 255, 220), width=6)
    d.ellipse([540 - 60, 1020 - 60, 540 + 60, 1020 + 60], fill=WHITE + (255,))
    traveller(img, 250, 1600, 0.95, rim=PINK, facing=1)
    return img


def scene6():
    img = vgrad((12, 6, 46), (60, 20, 110), (18, 8, 46))
    soft_blob(img, 540, 800, 560, 420, PINK, 110, blur=130)
    soft_blob(img, 540, 400, 380, 260, CYAN, 80, blur=110)
    stars(img, 66, 260)
    cx, cy = 540, 950
    # halo rings
    d = ImageDraw.Draw(img)
    for r, col in [(330, CYAN), (260, PINK), (190, GOLD)]:
        glow_shape(img, lambda dd, r=r, col=col: dd.ellipse(
            [cx - r, cy - r, cx + r, cy + r], outline=col + (200,), width=8),
            blur=10)
    # starlight wings
    for side in (-1, 1):
        for k in range(5):
            wx = cx + side * (90 + k * 55)
            wy = cy - 40 + k * 38
            glow_shape(img, lambda dd, wx=wx, wy=wy, side=side, k=k: dd.polygon(
                [(cx + side * 60, cy - 60), (wx + side * 150, wy - 90),
                 (wx + side * 60, wy + 40)], fill=CYAN + (160,)), blur=12)
            d.polygon([(cx + side * 60, cy - 60), (wx + side * 150, wy - 90),
                       (wx + side * 60, wy + 40)], fill=(190, 240, 255, 220))
    # light column
    glow_shape(img, lambda dd: dd.polygon(
        [(cx - 40, cy), (cx + 40, cy), (cx + 130, H), (cx - 130, H)],
        fill=(255, 180, 220, 80)), blur=14)
    traveller(img, cx, cy + 330, 1.0, rim=WHITE, staff=False)
    return img


def scene7():
    img = vgrad((10, 6, 40), (48, 18, 92), (20, 10, 48))
    soft_blob(img, 540, 600, 480, 320, GOLD, 70, blur=120)
    soft_blob(img, 700, 900, 300, 240, PINK, 80, blur=100)
    stars(img, 77, 220)
    moon(img, 860, 300, 80, (255, 240, 205))
    ground(img, 1620)
    # kneeling traveller, left
    traveller(img, 330, 1620, 0.9, rim=GOLD, staff=False, facing=1)
    # companion hovering at face level
    star_creature(img, 700, 1050, 1.15)
    # sparkles between them
    d = ImageDraw.Draw(img)
    rnd = random.Random(9)
    for _ in range(30):
        sx = rnd.randint(420, 660)
        sy = rnd.randint(950, 1250)
        r = rnd.randint(2, 5)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 230, 150, 230))
    return img


def scene8():
    img = vgrad((8, 5, 34), (44, 16, 92), (14, 8, 42))
    soft_blob(img, 540, 420, 560, 340, PINK, 110, blur=120)
    soft_blob(img, 200, 700, 360, 260, (120, 80, 255), 90, blur=110)
    stars(img, 88, 280)
    moon(img, 300, 300, 95, (255, 238, 205))
    moon(img, 800, 210, 55, (200, 235, 255))
    # shooting star
    d = ImageDraw.Draw(img)
    glow_shape(img, lambda dd: dd.line(
        [(620, 500), (860, 380)], fill=WHITE + (255,), width=6), blur=6)
    d.line([(620, 500), (860, 380)], fill=WHITE + (255,), width=3)
    # crystal cliff
    d.polygon([(0, 1700), (420, 1500), (700, 1560), (W, 1480), (W, H), (0, H)],
              fill=(18, 10, 48, 255))
    crystal(img, 180, 1620, 200, 420, (110, 50, 180), CYAN)
    crystal(img, 920, 1580, 220, 480, (130, 55, 190), PINK)
    # traveller + companion on the cliff
    traveller(img, 540, 1560, 0.72, rim=PINK)
    star_creature(img, 660, 1330, 0.7)
    title_text(img, "ASTRAL AGE", 1640, size=88, sub="EPISODE ONE")
    return img


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8]

if __name__ == "__main__":
    for i, fn in enumerate(SCENES, 1):
        img = fn().convert("RGB")
        p = os.path.join(OUT, f"scene-{i}.png")
        img.save(p)
        print(p, img.size, os.path.getsize(p))
