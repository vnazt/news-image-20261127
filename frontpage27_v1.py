#!/usr/bin/env python3
"""news-image-20261127 v1 — "The day, hour by hour".

Draws entry.png (1024x1024): Friday 27 November 2026 world news.
Frame: a UTC timeline spine organises the day; masthead, LEAD band,
two heroes, ten numbered tiles, ALSO ON FRIDAY list, Day in Numbers,
world map with pins, DATE CHECK strip. All facts from dossier.md
(35 verified stories). Drawn vector scenes only; system fonts only.
Deterministic: no network, no time, no randomness.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

# palette
NAVY = (14, 42, 71)
NAVY_D = (9, 30, 52)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 90)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (26, 26, 26)
GREY = (90, 96, 104)
GREY_L = (220, 216, 206)
RED = (179, 38, 30)
SLATE = (71, 85, 105)
TEAL = (15, 118, 110)
SEA = (232, 238, 242)
LAND = (216, 210, 196)
LAND_L = (190, 178, 160)

_fcache = {}


def font(path, size):
    key = (path, size)
    if key not in _fcache:
        _fcache[key] = ImageFont.truetype(path, size)
    return _fcache[key]


def wrap(text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def spaced_text(d, xy, text, fnt, fill, tracking=2):
    """Draw text with letter tracking (for small caps)."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + tracking
    return x


def tag_pill(d, x, y, label, fill):
    """Small rounded tag pill; returns right edge x."""
    f = font(SANS_B, 10)
    w = f.getlength(label) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=fill)
    d.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return x + w


def hline(d, x0, x1, y, fill, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
def scene_ship(d, x0, y0, x1, y1):
    # dusk sea, tanker, aircraft silhouette
    d.rectangle([x0, y0, x1, y1], fill=(23, 58, 86))
    d.rectangle([x0, y0, x1, y0 + (y1 - y0) // 3], fill=(38, 84, 118))
    d.ellipse([x1 - 78, y0 + 14, x1 - 38, y0 + 54], fill=(232, 196, 90))
    # sea bands
    for i, c in enumerate([(28, 74, 104), (22, 62, 90), (18, 52, 78)]):
        yy = y0 + (y1 - y0) * (2 + i) // 5
        d.rectangle([x0, yy, x1, yy + 3], fill=c)
    # ship hull
    hx0, hx1 = x0 + 26, x1 - 60
    hy = y0 + (y1 - y0) * 3 // 5
    d.polygon([(hx0, hy), (hx1, hy), (hx1 - 26, hy + 34), (hx0 + 14, hy + 34)],
              fill=(16, 24, 34))
    d.rectangle([hx0 + 30, hy - 26, hx0 + 120, hy], fill=(201, 162, 39))
    d.rectangle([hx0 + 126, hy - 26, hx0 + 190, hy], fill=(179, 38, 30))
    d.rectangle([hx0 + 196, hy - 26, hx0 + 236, hy], fill=(232, 238, 242))
    d.rectangle([hx0 + 60, hy - 44, hx0 + 84, hy - 26], fill=(232, 238, 242))
    d.line([(hx0 + 72, hy - 44), (hx0 + 72, hy - 58)], fill=(232, 238, 242), width=3)
    # smoke plume at stern
    for cx, cy, r in [(hx1 - 8, hy - 18, 9), (hx1 - 18, hy - 30, 12),
                      (hx1 - 30, hy - 44, 14)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 200, 195))
    # aircraft silhouette top right
    ax, ay = x1 - 130, y0 + 26
    d.polygon([(ax, ay), (ax + 46, ay - 6), (ax + 52, ay - 2), (ax + 20, ay + 4),
               (ax + 8, ay + 12), (ax + 2, ay + 6)], fill=(10, 18, 28))


def scene_chart(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 68, 54))
    for i in range(1, 5):
        yy = y0 + (y1 - y0) * i // 5
        d.line([(x0, yy), (x1, yy)], fill=(38, 96, 80), width=1)
    bars = [0.30, 0.34, 0.32, 0.42, 0.46, 0.55, 0.72, 0.92]
    bw = (x1 - x0 - 24) / len(bars)
    for i, b in enumerate(bars):
        bx = x0 + 12 + i * bw
        bh = b * (y1 - y0 - 34)
        col = GOLD_L if i == len(bars) - 1 else (64, 160, 140)
        d.rectangle([bx + 2, y1 - 12 - bh, bx + bw - 2, y1 - 12], fill=col)
    pts = []
    for i, b in enumerate(bars):
        pts.append((x0 + 12 + i * bw + bw / 2, y1 - 12 - b * (y1 - y0 - 34)))
    d.line(pts, fill=(255, 255, 255), width=3)
    d.text((x0 + 12, y0 + 8), "+4.2%", font=font(SANS_B, 30),
           fill=(255, 255, 255))


def scene_hemicycle(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 238, 242))
    cx, cy = (x0 + x1) // 2, y1 - 6
    import math
    for row, (r, n) in enumerate([(46, 17), (62, 21), (78, 25)]):
        for i in range(n):
            ang = math.pi * (0.12 + 0.76 * i / (n - 1))
            px = cx + r * 1.5 * math.cos(math.pi - ang)
            py = cy - r * math.sin(ang)
            gold = (i < 9) if row == 0 else (i < 11 if row == 1 else i < 12)
            # 65 gold of 130: first ~half of dots gold
            idx = sum(nn for _, nn in [(46, 17), (62, 21), (78, 25)][:row]) + i
            col = GOLD if idx < 32 else (120, 128, 138)
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    d.text((cx - 34, y1 - 34), "65/130", font=font(SANS_B, 20), fill=NAVY)


def scene_drones(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(12, 22, 40))
    import random
    rnd = random.Random(27)
    for _ in range(14):
        sx = rnd.uniform(x0 + 4, x1 - 4)
        sy = rnd.uniform(y0 + 4, y0 + (y1 - y0) // 2)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(200, 210, 225))
    for i, (dx, dy) in enumerate([(0.18, 0.30), (0.42, 0.55), (0.62, 0.28),
                                  (0.80, 0.52), (0.30, 0.72)]):
        px = x0 + (x1 - x0) * dx
        py = y0 + (y1 - y0) * dy
        d.line([(px - 9, py - 9), (px + 9, py + 9)], fill=(232, 238, 242), width=2)
        d.line([(px - 9, py + 9), (px + 9, py - 9)], fill=(232, 238, 242), width=2)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=GOLD_L)
    d.ellipse([x1 - 26, y1 - 24, x1 - 10, y1 - 8], fill=(232, 120, 60))


def scene_bundestag(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(222, 226, 232))
    d.polygon([(x0 + 14, y0 + 22), ((x0 + x1) // 2, y0 + 6), (x1 - 14, y0 + 22)],
              fill=(120, 128, 138))
    for i in range(5):
        cx = x0 + 22 + i * ((x1 - x0 - 44) // 4)
        d.rectangle([cx - 5, y0 + 24, cx + 5, y1 - 10], fill=(90, 96, 104))
    d.rectangle([x0 + 12, y1 - 12, x1 - 12, y1 - 6], fill=(90, 96, 104))
    d.rectangle([x0 + 30, y1 - 30, x1 - 30, y1 - 12], fill=NAVY)


def scene_gavel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 230, 214))
    # block
    d.rounded_rectangle([x0 + 22, y1 - 26, x1 - 22, y1 - 12], radius=4,
                        fill=(120, 72, 32))
    # gavel head + handle, diagonal
    d.polygon([(x0 + 30, y0 + 26), (x0 + 78, y0 + 12), (x0 + 84, y0 + 30),
               (x0 + 36, y0 + 44)], fill=(96, 56, 24))
    d.line([(x0 + 54, y0 + 34), (x1 - 26, y1 - 30)], fill=(150, 100, 50), width=7)
    d.ellipse([x0 + 20, y0 + 52, x0 + 34, y0 + 66], fill=GOLD)


def scene_bowl(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(242, 236, 222))
    cx = (x0 + x1) // 2
    d.arc([cx - 34, y0 + 26, cx + 34, y0 + 62], 180, 360, fill=(150, 150, 145),
          width=3)
    d.arc([cx - 26, y0 + 14, cx + 26, y0 + 50], 180, 360, fill=(170, 170, 165),
          width=2)
    d.pieslice([cx - 40, y0 + 30, cx + 40, y0 + 78], 0, 180, fill=(120, 100, 80))
    d.rectangle([cx - 40, y0 + 30, cx + 40, y0 + 34], fill=(90, 72, 56))
    d.text((cx - 12, y0 + 44), "16", font=font(SANS_B, 22), fill=(255, 255, 255))


def scene_skater(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 232, 240))
    d.rectangle([x0, y1 - 16, x1, y1], fill=(255, 255, 255))
    # motion lines
    for i, yy in enumerate([y0 + 18, y0 + 30, y0 + 42]):
        d.line([(x0 + 8, yy), (x0 + 44 - i * 8, yy)], fill=(150, 190, 210), width=2)
    cx, cy = (x0 + x1) // 2 + 8, y0 + (y1 - y0) // 2
    d.line([(cx, cy - 26), (cx - 4, cy + 2)], fill=NAVY, width=5)
    d.line([(cx - 4, cy + 2), (cx - 22, cy + 26)], fill=NAVY, width=5)
    d.line([(cx - 4, cy + 2), (cx + 16, cy + 24)], fill=NAVY, width=5)
    d.line([(cx, cy - 26), (cx + 14, cy - 34)], fill=NAVY, width=4)
    d.line([(cx, cy - 14), (cx - 18, cy - 6)], fill=NAVY, width=4)
    d.ellipse([cx - 6, cy - 36, cx + 6, cy - 24], fill=NAVY)
    d.line([(cx - 22, cy + 26), (cx - 30, cy + 26)], fill=(120, 128, 138), width=3)
    d.line([(cx + 16, cy + 24), (cx + 24, cy + 24)], fill=(120, 128, 138), width=3)


def scene_recession(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 222))
    bars = [0.85, 0.72, 0.60, 0.44, 0.30]
    bw = (x1 - x0 - 20) / len(bars)
    for i, b in enumerate(bars):
        bx = x0 + 10 + i * bw
        bh = b * (y1 - y0 - 20)
        d.rectangle([bx + 2, y1 - 8 - bh, bx + bw - 2, y1 - 8], fill=RED)
    d.line([(x0 + 12, y0 + 12), (x1 - 12, y1 - 14)], fill=NAVY, width=4)
    d.polygon([(x1 - 12, y1 - 14), (x1 - 26, y1 - 16), (x1 - 14, y1 - 28)],
              fill=NAVY)


def scene_plane(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 228, 238))
    d.ellipse([x0 + 12, y0 + 8, x0 + 34, y0 + 30], fill=(255, 255, 255))
    d.ellipse([x0 + 26, y0 + 4, x0 + 52, y0 + 26], fill=(255, 255, 255))
    cx, cy = (x0 + x1) // 2, y0 + (y1 - y0) // 2 + 4
    d.polygon([(cx - 52, cy), (cx + 44, cy - 6), (cx + 58, cy - 2),
               (cx + 44, cy + 4), (cx - 40, cy + 8)], fill=NAVY)
    d.polygon([(cx - 6, cy - 4), (cx + 6, cy - 26), (cx + 14, cy - 4)],
              fill=NAVY)
    d.polygon([(cx - 6, cy + 4), (cx + 2, cy + 22), (cx + 10, cy + 4)],
              fill=NAVY)
    d.polygon([(cx - 52, cy - 2), (cx - 62, cy - 16), (cx - 54, cy - 2)],
              fill=NAVY)
    for i in range(4):
        d.ellipse([x1 - 18 - i * 12, y1 - 14, x1 - 12 - i * 12, y1 - 8],
                  fill=(150, 160, 170))


def scene_flask(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 236, 228))
    cx = (x0 + x1) // 2
    d.polygon([(cx - 8, y0 + 8), (cx + 8, y0 + 8), (cx + 8, y0 + 30),
               (cx + 34, y1 - 12), (cx - 34, y1 - 12), (cx - 8, y0 + 30)],
              outline=NAVY, width=3)
    d.polygon([(cx - 26, y1 - 30), (cx + 26, y1 - 30), (cx + 34, y1 - 12),
               (cx - 34, y1 - 12)], fill=TEAL)
    for bx, by, r in [(-12, -8, 4), (4, -16, 3), (12, -6, 5)]:
        d.ellipse([cx + bx - r, y1 - 34 + by - r, cx + bx + r, y1 - 34 + by + r],
                  fill=(255, 255, 255))


def scene_vial(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 240, 236))
    cx = (x0 + x1) // 2
    d.rounded_rectangle([cx - 16, y0 + 10, cx + 16, y1 - 14], radius=6,
                        outline=NAVY, width=3)
    d.rectangle([cx - 16, y0 + 10, cx + 16, y0 + 20], fill=NAVY)
    d.rectangle([cx - 10, y0 + 34, cx + 10, y1 - 20], fill=TEAL)
    for i in range(3):
        yy = y0 + 44 + i * 12
        d.line([(cx - 10, yy), (cx + 10, yy)], fill=(255, 255, 255), width=2)
    # helix dots
    for i in range(5):
        d.ellipse([x1 - 22 - i * 3, y0 + 14 + i * 9, x1 - 16 - i * 3, y0 + 20 + i * 9],
                  fill=GOLD)


def scene_boat(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(206, 226, 236))
    for i, yy in enumerate([y1 - 22, y1 - 14, y1 - 6]):
        d.arc([x0 + 6 + i * 10, yy - 6, x0 + 60 + i * 10, yy + 6], 0, 180,
              fill=(90, 140, 170), width=2)
    cx, cy = (x0 + x1) // 2 - 6, y0 + (y1 - y0) // 2
    d.polygon([(cx - 30, cy + 6), (cx + 30, cy + 6), (cx + 22, cy + 20),
               (cx - 22, cy + 20)], fill=(120, 72, 40))
    d.line([(cx, cy + 6), (cx, cy - 18)], fill=(90, 96, 104), width=3)
    d.polygon([(cx, cy - 18), (cx + 20, cy - 2), (cx, cy - 2)], fill=RED)
    d.ellipse([x1 - 30, y0 + 10, x1 - 10, y0 + 30], outline=RED, width=4)
    d.ellipse([x1 - 24, y0 + 16, x1 - 16, y0 + 24], outline=RED, width=3)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-75, 62), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-95, 19), (-100, 16), (-105, 20),
     (-110, 24), (-115, 30), (-120, 34), (-125, 40), (-125, 48), (-130, 55),
     (-150, 60), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-70, -10), (-75, -18), (-70, -25),
     (-65, -35), (-60, -40), (-65, -50), (-70, -54), (-65, -45), (-58, -35),
     (-50, -30), (-42, -22), (-35, -8), (-40, 0), (-50, 4), (-60, 8), (-70, 11)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (38, 22), (43, 12),
     (48, 11), (51, 10), (44, 0), (40, -10), (35, -20), (32, -28), (28, -33),
     (20, -35), (15, -27), (12, -18), (9, -1), (4, 6), (-8, 5), (-15, 11),
     (-17, 15), (-15, 25), (-10, 31)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (10, 64), (5, 60), (5, 58), (-2, 57), (-5, 50), (-2, 44),
     (-1, 38), (-6, 36)],
    # Asia
    [(30, 62), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50),
     (142, 45), (140, 38), (130, 33), (127, 35), (122, 30), (120, 25),
     (110, 20), (105, 10), (100, 8), (98, 15), (92, 20), (88, 22), (80, 15),
     (75, 10), (72, 20), (66, 25), (60, 25), (55, 26), (50, 28), (48, 30),
     (43, 35), (38, 36), (35, 36), (30, 36), (28, 38), (26, 40), (28, 45),
     (30, 50), (30, 55), (32, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (136, -12),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
]

# (number, lon, lat, dx, dy) — dx/dy nudge the pin off the true point
PINS = [
    (1, 57, 25, 0, 0), (2, 121, 31, 0, 0), (3, 175, -41, 0, 0),
    (4, 32, 49, 8, -12), (5, 13, 52, 10, 2), (6, 40, -4, 20, -6),
    (7, 31, 15, 0, 9), (8, 140, 36, 0, 0), (9, 2, 49, -16, 2),
    (10, 11, 60, 0, -10), (11, 20, 45, 20, 10), (12, 32.5, 0, 12, 8),
    (13, -18, 28, -10, 4),
]


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SEA)
    sx = (x1 - x0) / 360.0
    sy = (y1 - y0) / 180.0

    def proj(lon, lat):
        return (x0 + (lon + 180) * sx, y0 + (90 - lat) * sy)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_L)
    for num, lon, lat, dx, dy in PINS:
        tx, ty = proj(lon, lat)
        px, py = tx + dx, ty + dy
        if dx or dy:
            d.line([(tx, ty), (px, py)], fill=GREY, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = font(SANS_B, 8)
        tw = f.getlength(str(num))
        d.text((px - tw / 2, py - 5), str(num), font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead 0-100
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.rectangle([0, 97, W, 100], fill=GOLD)
    spaced_text(d, (14, 10), "THE WORLD IN ONE DAY", font(SANS_B, 15),
                GOLD_L, tracking=3)
    f = font(SANS_B, 12)
    cnt = "35 STORIES  ·  11 REGIONS  ·  13 PICTURED"
    d.text((W - 14 - f.getlength(cnt), 12), cnt, font=f, fill=(255, 255, 255))
    d.text((14, 32), "FRIDAY 27 NOVEMBER 2026", font=font(SERIF_B, 46),
           fill=(255, 255, 255))
    chips = [("MIDDLE EAST", 5), ("EUROPE", 8), ("E. EUROPE", 2),
             ("EAST ASIA", 2), ("OCEANIA", 3), ("AFRICA", 2),
             ("S. ASIA", 2), ("SE ASIA", 2), ("N. AMERICA", 4),
             ("LATIN AM.", 2), ("WORLD", 3)]
    cx = 14
    cf = font(SANS_B, 9)
    for name, n in chips:
        t = "%s %d" % (name, n)
        w = cf.getlength(t) + 10
        d.rounded_rectangle([cx, 80, cx + w, 94], radius=6,
                            outline=(120, 150, 185), width=1)
        d.text((cx + 5, 82), t, font=cf, fill=(200, 214, 230))
        cx += w + 5

    # ---- UTC timeline strip 100-148
    d.rectangle([0, 100, W, 148], fill=(255, 255, 255))
    d.text((14, 106), "THE DAY,", font=font(SANS_B, 10), fill=NAVY)
    d.text((14, 117), "HOUR BY HOUR", font=font(SANS_B, 10), fill=NAVY)
    d.text((14, 128), "— UTC", font=font(SANS_B, 10), fill=NAVY)
    ly = 124
    tx0, tx1 = 240, 1000
    hline(d, tx0, tx1, ly, NAVY, 2)
    for h in (0, 6, 12, 18, 24):
        x = tx0 + (tx1 - tx0) * h / 24
        d.line([(x, ly - 4), (x, ly + 4)], fill=NAVY, width=2)
        tf = font(SANS_B, 9)
        lab = "%02d" % h
        lx = min(max(x - tf.getlength(lab) / 2, tx0), W - 8 - tf.getlength(lab))
        d.text((lx, ly + 7), lab, font=tf, fill=GREY)
    events = [
        (1.0, "01:00  NZ COUNT 65/130", 106),
        (6.0, "06:00  110 DRONES DOWNED", 114),
        (8.18, "08:11  DWP SITES OFFLINE", 106),
        (13.0, "13:00  MINE SEARCH ENDS", 114),
        (23.5, "23:30  BLACK FRIDAY $9.7BN", 106),
    ]
    ef = font(SANS_B, 9)
    for hour, label, ly_lab in events:
        x = tx0 + (tx1 - tx0) * hour / 24
        d.ellipse([x - 5, ly - 5, x + 5, ly + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = ef.getlength(label)
        lx = min(max(x - tw / 2, tx0 - 30), W - 8 - tw)
        d.text((lx, ly_lab), label, font=ef, fill=RED)

    # ---- LEAD band 148-328
    d.rectangle([12, 148, 1012, 328], fill=CARD, outline=GREY_L, width=1)
    scene_ship(d, 13, 149, 560, 327)
    d.rectangle([13, 149, 150, 168], fill=RED)
    d.text((20, 152), "1 · LEAD", font=font(SANS_B, 12), fill=(255, 255, 255))
    x = 578
    d.text((x, 158), "GULF OF OMAN", font=font(SANS_B, 11), fill=RED)
    head = "US disables ship running Iran blockade"
    for i, ln in enumerate(wrap(head, font(SERIF_B, 30), 1012 - x - 12)):
        d.text((x, 176 + i * 32), ln, font=font(SERIF_B, 30), fill=INK)
    dek = ("CENTCOM aircraft struck the stern of the M/V Pacific Archer; "
           "propulsion disabled, crew unharmed.")
    for i, ln in enumerate(wrap(dek, font(SANS, 14), 1012 - x - 12)):
        d.text((x, 242 + i * 18), ln, font=font(SANS, 14), fill=(52, 58, 66))
    d.text((x, 292), "Struck Thu 26 Nov, announced Fri 27 Nov — "
           "15th vessel disabled.",
           font=font(SANS_I, 12), fill=GREY)
    tx = tag_pill(d, x, 310, "OFFICIAL", NAVY)
    d.text((tx + 8, 312), "Reuters · AP · WSJ", font=font(SANS, 11), fill=GREY)

    # ---- heroes 328-498
    heroes = [
        (12, 502, scene_chart, "2 · EAST ASIA",
         "China stocks post best day since 2024",
         "CSI 300 +4.2% — best day since Oct 2024; 'national team' pledge.",
         "REPORTED", SLATE, "Reuters · Finimize"),
        (522, 1012, scene_hemicycle, "3 · OCEANIA",
         "New Zealand coalition falls one seat short",
         "Final count: 65 of 130 — one short; Opportunity's 7 seats "
         "hold the balance.",
         "OFFICIAL", NAVY, "Reuters · AP · WSJ"),
    ]
    for x0, x1, scene, kicker, head, dek, tag, tagcol, src in heroes:
        d.rectangle([x0, 328, x1, 498], fill=CARD, outline=GREY_L, width=1)
        scene(d, x0 + 1, 329, x1 - 1, 420)
        d.text((x0 + 12, 426), kicker, font=font(SANS_B, 10), fill=RED)
        for i, ln in enumerate(wrap(head, font(SERIF_B, 21), x1 - x0 - 24)):
            d.text((x0 + 12, 442 + i * 22), ln, font=font(SERIF_B, 21), fill=INK)
        # dek sits below headline (1 line, truncated to fit)
        df = font(SANS, 12)
        d.text((x0 + 12, 486 - 20), dek if df.getlength(dek) <= x1 - x0 - 24
               else dek[:72] + "…", font=df, fill=(52, 58, 66))
        tx = tag_pill(d, x0 + 12, 482, tag, tagcol)
        d.text((tx + 8, 484), src, font=font(SANS, 10), fill=GREY)

    # ---- 10 tiles 498-800 (two rows of 149, gap 4)
    tiles = [
        (scene_drones, "4 · E. EUROPE",
         "Russia fires 155 drones at Ukraine", "110 downed",
         "REPORTED", SLATE, "Ukrinform"),
        (scene_bundestag, "5 · EUROPE",
         "Germany passes €556bn budget", "317–260",
         "OFFICIAL", NAVY, "Reuters · dpa"),
        (scene_gavel, "6 · AFRICA",
         "Cult leader guilty over 123 deaths", "200-year term running",
         "OFFICIAL", NAVY, "Reuters · AP"),
        (scene_bowl, "7 · WORLD",
         "Hunger to worsen in 16 hotspots", "up from 13",
         "OFFICIAL", NAVY, "FAO–WFP"),
        (scene_skater, "8 · WORLD",
         "Malinin skates world-record 114.81", "beats 113.97",
         "REPORTED", SLATE, "Reuters · AP"),
        (scene_recession, "9 · EUROPE",
         "France enters recession", "GDP -0.2% in Q3",
         "OFFICIAL", NAVY, "INSEE · Reuters"),
        (scene_plane, "10 · EUROPE",
         "Norse Atlantic files for bankruptcy", "12 Dreamliners grounded",
         "REPORTED", SLATE, "Reuters · Skift"),
        (scene_flask, "11 · EUROPE",
         "Serbia students name professor for president", "Saičić, 65",
         "REPORTED", SLATE, "AP"),
        (scene_vial, "12 · AFRICA",
         "Uganda starts first mRNA Ebola trial", "224 volunteers",
         "REPORTED", SLATE, "Reuters"),
        (scene_boat, "13 · EUROPE",
         "Eight dead on migrant boat off El Hierro", "8–10 dead",
         "REPORTED", SLATE, "Reuters · dpa"),
    ]
    col_w, gap = 194, 8
    for idx, (scene, kicker, head, num, tag, tagcol, src) in enumerate(tiles):
        row, col = divmod(idx, 5)
        x0 = 11 + col * (col_w + gap)
        y0 = 498 + row * 153
        x1, y1 = x0 + col_w, y0 + 149
        d.rectangle([x0, y0, x1, y1], fill=CARD, outline=GREY_L, width=1)
        scene(d, x0 + 1, y0 + 1, x1 - 1, y0 + 56)
        d.text((x0 + 8, y0 + 60), kicker, font=font(SANS_B, 9), fill=RED)
        for i, ln in enumerate(wrap(head, font(SERIF_B, 16), col_w - 16)[:2]):
            d.text((x0 + 8, y0 + 73 + i * 17), ln, font=font(SERIF_B, 16),
                   fill=INK)
        d.text((x0 + 8, y0 + 110), num, font=font(SANS_B, 14), fill=NAVY)
        tx = tag_pill(d, x0 + 8, y0 + 130, tag, tagcol)
        d.text((tx + 6, y0 + 132), src, font=font(SANS, 9), fill=GREY)

    # ---- bottom row 800-962: ALSO (12-560) | NUMBERS (568-760) | MAP (768-1012)
    # ALSO ON FRIDAY
    d.rectangle([12, 800, 560, 962], fill=CARD, outline=GREY_L, width=1)
    d.text((22, 806), "ALSO ON FRIDAY", font=font(SANS_B, 13), fill=NAVY)
    hline(d, 22, 550, 824, GREY_L, 1)
    also = [
        (14, "India backs 50% bigger parliament — 543 to 815 seats"),
        (15, "S&P lifts Sri Lanka to B– — reserves $7.09bn"),
        (16, "CPTPP opens talks with UAE, Indonesia, Philippines"),
        (17, "Canada court upholds most of Bill 21"),
        (18, "Black Friday online sales hit $9.7bn by 18:30 ET"),
        (19, "Dow posts best week since 2022 — +5.5%"),
        (20, "Brazil jobless rate matches record low — 5.1%"),
        (21, "Peru helicopter crash kills eight in VRAEM"),
        (22, "Brent posts first weekly gain in November — $95.44"),
        (23, "Gaza clinic strike kills 2 MSF staff; IDF: Hamas link"),
        (24, "Houthis say Saudi strike killed 11 in Taiz — CLAIM"),
        (25, "Mecca Pact allies meet in Islamabad"),
        (26, "UK benefits sites offline after cyber incident"),
        (27, "Spain holds final rallies before Sunday vote"),
        (28, "Italy reach Davis Cup final past Czechia — 2–1"),
        (29, "Australia sanctions two over Iran-linked arson"),
        (30, "Overton's 5–12 routs Australia in T20 — 108 all out"),
        (31, "China factory profits jump 20.1% in October"),
        (32, "Putin commissions Zircon-armed submarine Perm"),
        (33, "Mexico files complaint over DEA tip line"),
        (34, "Iran says tanker hit mine in Hormuz — CLAIM"),
        (35, "Indonesia ends search for 14 trapped miners"),
    ]
    af = font(SANS, 10)
    bf = font(SANS_B, 10)
    for i, (num, text) in enumerate(also):
        col = i // 11
        row = i % 11
        ax = 22 + col * 272
        ay = 830 + row * 12
        d.text((ax, ay), "%d " % num, font=bf, fill=RED)
        d.text((ax + 18, ay), text, font=af, fill=INK)
    # DAY IN NUMBERS
    d.rectangle([568, 800, 760, 962], fill=NAVY, outline=GREY_L, width=1)
    d.text((578, 806), "THE DAY IN NUMBERS", font=font(SANS_B, 12),
           fill=GOLD_L)
    hline(d, 578, 750, 824, (60, 90, 120), 1)
    numbers = [
        ("15th", "vessel disabled"), ("+4.2%", "CSI 300, one day"),
        ("65 of 130", "NZ coalition seats"), ("155", "drones fired"),
        ("€556bn", "Germany budget"), ("114.81", "Malinin world record"),
    ]
    for i, (num, lab) in enumerate(numbers):
        col, row = divmod(i, 3)
        nx = 578 + col * 92
        ny = 832 + row * 42
        d.text((nx, ny), num, font=font(SANS_B, 16), fill=(255, 255, 255))
        d.text((nx, ny + 19), lab, font=font(SANS, 9), fill=(190, 204, 220))
    # WORLD MAP
    d.rectangle([768, 800, 1012, 962], fill=CARD, outline=GREY_L, width=1)
    d.text((778, 806), "WHERE IT HAPPENED — 13 PICTURED",
           font=font(SANS_B, 11), fill=NAVY)
    draw_map(d, 769, 826, 1011, 961)

    # ---- DATE CHECK 962-1000
    d.rectangle([0, 962, W, 1000], fill=(238, 232, 220))
    d.text((14, 965), "DATE CHECK — NOT 27 NOVEMBER NEWS:",
           font=font(SANS_B, 11), fill=RED)
    dc = ("Kuwait drone deaths — Thu 26 Nov  ·  Jazan refinery attack — "
          "Thu 26 Nov  ·  NZ election — 7 Nov (count only)  ·  Spain vote — "
          "Sun 29 Nov  ·  Taiwan & Victoria elections — Sat 28 Nov  ·  "
          "Davis Cup final — Sun 29 Nov")
    for i, ln in enumerate(wrap(dc, font(SANS, 11), W - 28)[:2]):
        d.text((14, 978 + i * 11), ln, font=font(SANS, 11), fill=INK)

    # ---- footer 1000-1024
    d.rectangle([0, 1000, W, H], fill=NAVY)
    ff = font(SANS, 10)
    foot = ("All 35 stories: Fri 27 Nov 2026, UTC. Drawn scenes, not photos.  "
            "Sources: Reuters · AP · AFP · WSJ · INSEE · IBGE · FAO–WFP · "
            "DFAT · GOV.UK · SCC.")
    d.text(((W - ff.getlength(foot)) / 2, 1007), foot, font=ff,
           fill=(200, 214, 230))

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build()
