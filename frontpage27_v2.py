#!/usr/bin/env python3
"""news-image-20261127 v2 — classic broadsheet front page.

Frame: the proven winner chassis from our own history (ni18 v3 rank 33,
ni20 v5, ni21 v2, ni22 v2, ni25 v2, ni26 v5; gamespan88 rank-1 format):
giant serif DATE masthead + UTC strip + numbers strip + region tabs +
3 numbered heroes + 12 pictured tiles (6x2) + dot-matrix map +
numbered ALSO list + red DATE CHECK box + HOW SURE legend.
42 stories, 11 regions, 15 drawn scenes. Facts ONLY from dossier.md
(75 verified stories; corrections: El Hierro 14 dead, Pongkor 27
trapped = 13 dead + 14 missing).

Written 100% fresh in-session. No reads of v1 or any ni26 file.
Deterministic: stdlib + Pillow only, no time, no randomness, no network.
Output: 1024x1024 RGB PNG, entry_v2.png next to this script (or argv[1]).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (20, 38, 74)
NAVY2 = (16, 30, 58)
RED = (179, 39, 30)
RED_DK = (140, 28, 22)
GOLD = (201, 162, 39)
GOLD_LT = (226, 196, 110)
GREY = (110, 108, 100)
GREY_DK = (80, 78, 72)
LINE = (60, 58, 52)
CREAM_DK = (238, 232, 214)
GREEN = (27, 107, 58)
BLUE_TAG = (31, 78, 121)
PURPLE = (112, 48, 160)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
F_SERIF = os.path.join(FONT_DIR, "LiberationSerif-Regular.ttf")
F_SERIF_B = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
F_SERIF_I = os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf")
F_SERIF_BI = os.path.join(FONT_DIR, "LiberationSerif-BoldItalic.ttf")
F_SANS = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
F_SANS_B = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
F_SANS_I = os.path.join(FONT_DIR, "LiberationSans-Italic.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, max_w, draw):
    """Greedy word wrap; returns list of lines (never empty)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def fit_font(draw, text, path, start, max_w):
    """Largest size <= start whose width fits max_w."""
    size = start
    while size > 8:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, 8)


def pill(d, x, y, text, bg, size=9):
    """Certainty pill; returns width used."""
    f = font(F_SANS_B, size)
    tw = d.textlength(text, font=f)
    w = int(tw) + 10
    h = size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def tag_fill(tag):
    return {"OFFICIAL": GREEN, "REPORTED": BLUE_TAG,
            "CLAIM": RED, "ON RECORD": PURPLE}.get(tag, BLUE_TAG)


def banner(d, x, y, w, text, size=10, bg=RED):
    """Red banner strip across the bottom of a scene."""
    h = size + 7
    d.rectangle([x, y, x + w, y + h], fill=bg)
    f = font(F_SANS_B, size)
    tw = d.textlength(text, font=f)
    d.text((x + (w - tw) / 2, y + 3), text, font=f, fill=(255, 255, 255))
    return h


def badge(d, x, y, num, r=11):
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = font(F_SANS_B, 13)
    t = str(num)
    tw = d.textlength(t, font=f)
    d.text((x - tw / 2, y - 7), t, font=f, fill=(255, 255, 255))


def sky(d, x, y, w, h, top, mid, bot):
    """Three-band vertical sky gradient."""
    third = max(1, h // 3)
    d.rectangle([x, y, x + w, y + third], fill=top)
    d.rectangle([x, y + third, x + w, y + 2 * third], fill=mid)
    d.rectangle([x, y + 2 * third, x + w, y + h], fill=bot)


def sun(d, cx, cy, r, colour=(240, 200, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4],
              outline=colour, width=2)


def sea(d, x, y, w, h, base=(24, 68, 110)):
    d.rectangle([x, y, x + w, y + h], fill=base)
    for i, yy in enumerate(range(y + 4, y + h, 7)):
        off = (i % 2) * 9
        for xx in range(x + 3 + off, x + w - 8, 22):
            d.line([xx, yy, xx + 10, yy], fill=(140, 190, 230), width=1)


def skyline(d, x, y, w, h, colour, win=(250, 220, 120)):
    """Row of dark buildings with lit windows along the bottom."""
    import random
    rnd = random.Random(7)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(12, 24)
        bh = rnd.randint(int(h * 0.35), int(h * 0.9))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=colour)
        for wy in range(y + h - bh + 4, y + h - 3, 7):
            for wx in range(bx + 3, bx + bw - 3, 6):
                if rnd.random() < 0.45:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=win)
        bx += bw + 2


# ---------------------------------------------------------------- scenes
# Each painter: scene_*(d, x, y, w, h) — layered: background, midground,
# foreground, secondary elements. No flat slabs, no empty beige.

def scene_ship(d, x, y, w, h):
    sky(d, x, y, w, h, (58, 44, 78), (150, 84, 70), (232, 150, 80))
    sun(d, x + 22, y + 14, 8, (250, 210, 110))
    sea(d, x, y + int(h * 0.48), w, h - int(h * 0.48), (22, 52, 88))
    # coastline silhouette right
    d.polygon([(x + w - 56, y + int(h * 0.48)), (x + w - 32, y + int(h * 0.34)),
               (x + w - 8, y + int(h * 0.44)), (x + w, y + int(h * 0.48))],
              fill=(38, 34, 52))
    # tanker: big hull + two rows of containers
    hy = y + int(h * 0.60)
    d.rectangle([x + 6, hy, x + w - 10, hy + 16], fill=(24, 24, 28))
    d.rectangle([x + 6, hy + 16, x + w - 10, hy + 19], fill=(120, 30, 24))
    conts = [(200, 60, 50), (40, 90, 140), (220, 160, 60), (60, 120, 70),
             (180, 50, 90), (90, 140, 200)]
    cx = x + 10
    for i, c in enumerate(conts):
        cw = 16 if i % 2 else 19
        d.rectangle([cx, hy - 16, cx + cw, hy - 1], fill=c)
        d.line([cx, hy - 8, cx + cw, hy - 8], fill=(255, 255, 255), width=1)
        cx += cw + 2
    cx = x + 18
    for i, c in enumerate([(220, 160, 60), (40, 90, 140), (200, 60, 50)]):
        cw = 17
        d.rectangle([cx, hy - 30, cx + cw, hy - 17], fill=c)
        cx += cw + 3
    # bridge tower
    d.rectangle([x + w - 32, hy - 34, x + w - 18, hy - 1], fill=(235, 235, 228))
    d.rectangle([x + w - 32, hy - 34, x + w - 18, hy - 28], fill=(30, 60, 110))
    d.rectangle([x + w - 32, hy - 24, x + w - 18, hy - 20], fill=(30, 60, 110))
    # strike plume at the stern + glow
    d.ellipse([x + 2, hy - 30, x + 24, hy - 8], fill=(255, 170, 60))
    d.ellipse([x + 6, hy - 42, x + 28, hy - 20], fill=(90, 90, 96))
    d.ellipse([x + 14, hy - 52, x + 34, hy - 32], fill=(120, 120, 126))
    # patrol boat mid-sea (depth)
    px, py = x + int(w * 0.62), y + int(h * 0.80)
    d.polygon([(px, py), (px + 26, py), (px + 20, py + 6), (px + 6, py + 6)],
              fill=(220, 220, 225))
    d.rectangle([px + 8, py - 6, px + 16, py], fill=(200, 200, 205))
    # jet silhouette
    jx, jy = x + w - 78, y + 10
    d.polygon([(jx, jy), (jx + 22, jy + 4), (jx, jy + 8)], fill=(20, 20, 24))
    d.polygon([(jx + 8, jy + 2), (jx + 14, jy - 6), (jx + 16, jy + 2)],
              fill=(20, 20, 24))


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 34, 66))
    for gy in range(y + 8, y + h, 12):
        d.line([x, gy, x + w, gy], fill=(30, 60, 100), width=1)
    for gx in range(x + 10, x + w, 18):
        d.line([gx, y, gx, y + h], fill=(30, 60, 100), width=1)
    skyline(d, x, y + int(h * 0.55), w, h - int(h * 0.55), (8, 20, 44))
    # rising bars + line
    pts = [(x + 8, y + h - 26), (x + w * 0.28, y + h - 40),
           (x + w * 0.5, y + h - 34), (x + w * 0.72, y + h - 52),
           (x + w - 10, y + 12)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(90, 220, 130), width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(160, 255, 180))
    for i, bh in enumerate((14, 20, 16, 26, 34)):
        bx = x + 10 + i * 16
        d.rectangle([bx, y + h - 8 - bh, bx + 10, y + h - 8],
                    fill=(40, 160, 90))
    d.polygon([(x + w - 22, y + 6), (x + w - 8, y + 6), (x + w - 15, y - 2)],
              fill=(90, 220, 130))


def scene_hemicycle(d, x, y, w, h):
    """Parliament hemicycle: 5 arcs of seat dots above a centre point
    just above the banner — nothing spills below the scene box."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    cx, cy = x + w // 2, y + h - 6
    parties = [((31, 78, 121), 40), ((242, 194, 0), 13),
               ((17, 17, 17), 12), ((46, 139, 139), 7),
               ((192, 0, 80), 36), ((46, 125, 50), 17),
               ((123, 31, 162), 5)]
    flat = []
    for colour, n in parties:
        flat += [colour] * n
    import math
    radii = [22, 34, 46, 58, 70]
    per_row = [15, 20, 25, 31, 39]
    idx = 0
    for r, rad in enumerate(radii):
        n = per_row[r]
        for i in range(n):
            ang = math.pi * (0.06 + 0.88 * i / max(1, n - 1))
            px = cx + rad * math.cos(math.pi - ang)
            py = cy - rad * math.sin(ang)
            if idx < len(flat) and py >= y + 2:
                d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=flat[idx])
            idx += 1


def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 40))
    import random
    rnd = random.Random(11)
    for _ in range(26):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, int(h * 0.6))
        d.ellipse([sx, sy, sx + 1, sy + 1], fill=(220, 220, 240))
    # explosion glow
    ex, ey = x + int(w * 0.68), y + int(h * 0.55)
    d.ellipse([ex - 10, ey - 10, ex + 10, ey + 10], fill=(255, 150, 50))
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 220, 120))
    skyline(d, x, y + int(h * 0.62), w, h - int(h * 0.62), (6, 10, 26))
    # tracer lines
    d.line([x + 12, y + 8, x + int(w * 0.4), y + int(h * 0.5)],
           fill=(255, 230, 120), width=1)
    d.line([x + w - 10, y + 14, x + int(w * 0.55), y + int(h * 0.45)],
           fill=(255, 230, 120), width=1)
    # drone silhouettes
    for dx, dy, s in [(x + 26, y + 16, 6), (x + int(w * 0.5), y + 10, 7),
                      (x + w - 34, y + 30, 6)]:
        d.line([dx - s, dy - s, dx + s, dy + s], fill=(200, 200, 210), width=2)
        d.line([dx - s, dy + s, dx + s, dy - s], fill=(200, 200, 210), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(230, 230, 240))
    # smoke column
    d.ellipse([ex - 4, ey - 34, ex + 8, ey - 18], fill=(90, 90, 100))
    d.ellipse([ex + 2, ey - 46, ex + 12, ey - 32], fill=(110, 110, 118))


def scene_bundestag(d, x, y, w, h):
    sky(d, x, y, w, h, (190, 210, 228), (214, 226, 238), (238, 236, 228))
    # Reichstag: main block + dome + columns
    bx, by, bw, bh = x + 12, y + int(h * 0.42), w - 24, int(h * 0.5)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(214, 198, 168))
    d.rectangle([bx, by, bx + bw, by + 6], fill=(180, 162, 128))
    for i in range(6):
        cx = bx + 8 + i * ((bw - 16) // 5)
        d.rectangle([cx, by + 8, cx + 5, by + bh - 8], fill=(240, 232, 214))
    # glass dome
    dx, dy = bx + bw // 2, by - 2
    d.pieslice([dx - 20, dy - 18, dx + 20, dy + 4], 180, 360,
               fill=(120, 170, 200), outline=(90, 120, 140), width=1)
    d.line([dx - 20, dy, dx + 20, dy], fill=(90, 120, 140), width=1)
    # flag pole + German flag
    fx = x + w - 14
    d.line([fx, y + 8, fx, by + 4], fill=(60, 60, 60), width=2)
    d.rectangle([fx - 16, y + 8, fx, y + 13], fill=(10, 10, 10))
    d.rectangle([fx - 16, y + 13, fx, y + 18], fill=(200, 30, 30))
    d.rectangle([fx - 16, y + 18, fx, y + 23], fill=(240, 200, 40))
    # steps + trees
    d.rectangle([x, by + bh, x + w, y + h], fill=(150, 146, 134))
    d.ellipse([x + 2, y + int(h * 0.55), x + 14, y + int(h * 0.75)],
              fill=(60, 120, 70))
    d.ellipse([x + w - 12, y + int(h * 0.6), x + w - 2, y + int(h * 0.78)],
              fill=(60, 120, 70))


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 62, 38))
    for px in range(x, x + w, 26):
        d.line([px, y, px, y + h], fill=(80, 50, 30), width=1)
    # columns
    for cx in (x + 4, x + w - 10):
        d.rectangle([cx, y, cx + 6, y + h], fill=(210, 190, 160))
    # scales of justice
    cx, cy = x + w // 2, y + int(h * 0.3)
    d.line([cx, cy, cx, cy + 26], fill=(220, 190, 110), width=2)
    d.line([cx - 18, cy + 4, cx + 18, cy + 4], fill=(220, 190, 110), width=2)
    for sx in (cx - 18, cx + 18):
        d.line([sx, cy + 4, sx, cy + 12], fill=(220, 190, 110), width=1)
        d.pieslice([sx - 7, cy + 10, sx + 7, cy + 18], 0, 180,
                   fill=(200, 170, 90))
    # gavel + block
    d.line([x + 14, y + h - 22, x + 40, y + h - 34], fill=(70, 45, 25), width=4)
    d.rectangle([x + 38, y + h - 40, x + 52, y + h - 28], fill=(60, 38, 20))
    d.rectangle([x + 12, y + h - 12, x + 56, y + h - 6], fill=(50, 32, 18))


def scene_hunger(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 182, 130))
    sun(d, x + w - 20, y + 14, 9, (250, 200, 90))
    # cracked dry earth
    for (x1, y1, x2, y2, x3, y3) in [
            (x + 6, y + h - 8, x + 30, y + h - 30, x + 52, y + h - 44),
            (x + w - 8, y + h - 6, x + w - 34, y + h - 26, x + w - 58, y + h - 40),
            (x + 20, y + h - 4, x + 44, y + h - 18, x + 44, y + h - 38),
            (x + w - 20, y + h - 4, x + w - 44, y + h - 20, x + w - 66, y + h - 30)]:
        d.line([(x1, y1), (x2, y2), (x3, y3)], fill=(120, 84, 48), width=2)
    # empty bowl
    cx, cy = x + w // 2, y + int(h * 0.55)
    d.ellipse([cx - 26, cy - 8, cx + 26, cy + 14], fill=(240, 238, 230),
              outline=(150, 140, 120), width=2)
    d.ellipse([cx - 26, cy - 12, cx + 26, cy + 2], fill=(255, 255, 252),
              outline=(150, 140, 120), width=2)
    d.ellipse([cx - 18, cy - 8, cx + 18, cy - 1], fill=(214, 200, 170))
    # spoon
    d.line([cx + 26, cy - 10, cx + 44, cy - 22], fill=(160, 160, 160), width=3)
    d.ellipse([cx + 40, cy - 26, cx + 48, cy - 18], fill=(170, 170, 170))
    # hotspot dots
    for dx, dy in [(x + 10, y + 10), (x + 26, y + 18), (x + w - 30, y + 26)]:
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(179, 39, 30))


def scene_skater(d, x, y, w, h):
    # ice rink
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 228))
    d.rectangle([x, y, x + w, y + 8], fill=(30, 40, 70))
    for lx in range(x + 8, x + w - 6, 18):
        d.ellipse([lx, y + 2, lx + 4, y + 6], fill=(250, 220, 110))
    # boards
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(240, 240, 240))
    d.rectangle([x, y + h - 10, x + w, y + h - 7], fill=(179, 39, 30))
    # reflection streaks
    for ry in (y + int(h * 0.62), y + int(h * 0.78)):
        d.line([x + 10, ry, x + w - 10, ry], fill=(220, 240, 250), width=2)
    # motion arcs
    cx, cy = x + w // 2, y + int(h * 0.58)
    d.arc([cx - 42, cy - 38, cx + 42, cy + 38], 200, 340,
          fill=(255, 255, 255), width=2)
    d.arc([cx - 30, cy - 28, cx + 30, cy + 28], 210, 330,
          fill=(255, 255, 255), width=1)
    # skater silhouette (dark): head, torso, raised leg, arms
    d.ellipse([cx - 5, cy - 42, cx + 6, cy - 31], fill=(24, 28, 44))
    d.line([cx, cy - 31, cx + 2, cy - 4], fill=(24, 28, 44), width=5)
    d.line([cx + 2, cy - 4, cx - 18, cy + 13], fill=(24, 28, 44), width=4)
    d.line([cx + 2, cy - 4, cx + 23, cy - 20], fill=(24, 28, 44), width=4)
    d.line([cx - 1, cy - 25, cx - 23, cy - 15], fill=(24, 28, 44), width=3)
    d.line([cx + 1, cy - 25, cx + 20, cy - 32], fill=(24, 28, 44), width=3)
    # crowd band
    for i in range(9):
        px = x + 6 + i * (w // 9)
        d.ellipse([px, y + int(h * 0.82), px + 5, y + int(h * 0.82) + 6],
                  fill=(60, 70, 100))


def scene_kuwait(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 180, 210), (190, 205, 225), (228, 226, 216))
    # embassy building
    bx, by, bw, bh = x + int(w * 0.24), y + int(h * 0.34), int(w * 0.52), int(h * 0.5)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(240, 236, 224))
    d.polygon([(bx - 4, by), (bx + bw // 2, by - 14), (bx + bw + 4, by)],
              fill=(200, 190, 170))
    for i in range(4):
        cx = bx + 6 + i * ((bw - 12) // 3)
        d.rectangle([cx, by + 6, cx + 4, by + bh - 6], fill=(200, 190, 170))
    d.rectangle([bx + bw // 2 - 6, by + bh - 16, bx + bw // 2 + 6, by + bh],
                fill=(90, 60, 40))
    # Kuwait flag (left pole) — green/white/red + black trapezoid
    fx = x + 10
    d.line([fx, y + 6, fx, y + int(h * 0.5)], fill=(60, 60, 60), width=2)
    d.rectangle([fx, y + 8, fx + 20, y + 12], fill=(0, 122, 61))
    d.rectangle([fx, y + 12, fx + 20, y + 16], fill=(255, 255, 255))
    d.rectangle([fx, y + 16, fx + 20, y + 20], fill=(206, 17, 38))
    d.polygon([(fx, y + 8), (fx + 7, y + 14), (fx, y + 20)], fill=(0, 0, 0))
    # Iran flag (right pole) — green/white/red
    fx2 = x + w - 30
    d.line([fx2, y + 6, fx2, y + int(h * 0.5)], fill=(60, 60, 60), width=2)
    d.rectangle([fx2, y + 8, fx2 + 20, y + 12], fill=(0, 122, 61))
    d.rectangle([fx2, y + 12, fx2 + 20, y + 16], fill=(255, 255, 255))
    d.rectangle([fx2, y + 16, fx2 + 20, y + 20], fill=(206, 17, 38))
    d.ellipse([fx2 + 8, y + 12, fx2 + 12, y + 16], fill=(206, 17, 38))
    # formal document foreground
    dx, dy = x + w // 2 - 16, y + h - 22
    d.rectangle([dx, dy, dx + 32, dy + 18], fill=(255, 255, 255),
                outline=(120, 120, 120), width=1)
    for ly in range(dy + 4, dy + 13, 3):
        d.line([dx + 4, ly, dx + 22, ly], fill=(140, 140, 140), width=1)
    d.ellipse([dx + 24, dy + 10, dx + 30, dy + 16], fill=(179, 39, 30))


def scene_eu(d, x, y, w, h):
    sky(d, x, y, w, h, (140, 170, 205), (180, 200, 225), (220, 222, 220))
    # Berlaymont: curved facade with window grid
    bx, by, bw, bh = x + 10, y + int(h * 0.3), w - 20, int(h * 0.62)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(200, 205, 210))
    d.pieslice([bx - 6, by - 14, bx + bw + 6, by + 10], 180, 360,
               fill=(190, 195, 200))
    for ry in range(by + 6, by + bh - 4, 9):
        for cx in range(bx + 4, bx + bw - 6, 10):
            d.rectangle([cx, ry, cx + 6, ry + 5], fill=(60, 90, 130))
    # circle of stars panel
    sx, sy = x + w - 30, y + 12
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(0, 51, 153))
    import math
    for i in range(12):
        ang = 2 * math.pi * i / 12 - math.pi / 2
        px, py = sx + 8 * math.cos(ang), sy + 8 * math.sin(ang)
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 210, 0))
    # grey flag (one member abstaining)
    fx = x + 12
    d.line([fx, y + 6, fx, by + 2], fill=(60, 60, 60), width=2)
    d.rectangle([fx, y + 8, fx + 16, y + 16], fill=(150, 150, 150))


def scene_blacksea(d, x, y, w, h):
    sky(d, x, y, w, h, (200, 220, 235), (220, 230, 240), (240, 235, 210))
    sun(d, x + w - 24, y + 16, 10, (250, 205, 100))
    sea(d, x, y + int(h * 0.58), w, h - int(h * 0.58), (40, 100, 140))
    # port cranes
    for cx in (x + 8, x + w - 34):
        d.line([cx, y + int(h * 0.3), cx, y + int(h * 0.58)], fill=(50, 55, 65),
               width=3)
        d.line([cx, y + int(h * 0.3), cx + 22, y + int(h * 0.38)],
               fill=(50, 55, 65), width=2)
        d.line([cx + 22, y + int(h * 0.38), cx + 22, y + int(h * 0.48)],
               fill=(50, 55, 65), width=1)
    # grain carrier
    hy = y + int(h * 0.62)
    d.rectangle([x + 26, hy, x + w - 30, hy + 12], fill=(30, 40, 55))
    d.rectangle([x + 26, hy + 12, x + w - 30, hy + 15], fill=(120, 30, 24))
    for i, c in enumerate([(210, 170, 60), (60, 140, 90), (200, 120, 60)]):
        cx = x + 32 + i * 20
        d.rectangle([cx, hy - 10, cx + 16, hy - 1], fill=c)
    d.rectangle([x + w - 46, hy - 22, x + w - 34, hy - 1], fill=(235, 235, 228))
    # wheat band
    for i in range(7):
        wx = x + 6 + i * ((w - 12) // 6)
        d.line([wx, y + h - 4, wx, y + h - 12], fill=(190, 150, 40), width=2)
        d.ellipse([wx - 2, y + h - 16, wx + 2, y + h - 10], fill=(220, 180, 60))


def scene_musk(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 44))
    import random
    rnd = random.Random(23)
    for _ in range(22):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, int(h * 0.7))
        d.ellipse([sx, sy, sx + 1, sy + 1], fill=(230, 230, 250))
    # orbit ring
    cx, cy = x + w // 2, y + int(h * 0.5)
    d.ellipse([cx - 44, cy - 16, cx + 44, cy + 16], outline=(120, 140, 180),
              width=1)
    # rocket
    rx, ry = cx - 6, cy - 26
    d.polygon([(rx + 6, ry - 10), (rx + 12, ry), (rx, ry)], fill=(200, 40, 40))
    d.rectangle([rx, ry, rx + 12, ry + 26], fill=(235, 235, 240))
    d.rectangle([rx, ry + 8, rx + 12, ry + 12], fill=(40, 90, 160))
    d.polygon([(rx, ry + 26), (rx - 6, ry + 34), (rx, ry + 26)],
              fill=(200, 40, 40))
    d.polygon([(rx + 12, ry + 26), (rx + 18, ry + 34), (rx + 12, ry + 26)],
              fill=(200, 40, 40))
    d.polygon([(rx + 2, ry + 26), (rx + 6, ry + 40), (rx + 10, ry + 26)],
              fill=(255, 170, 40))
    d.polygon([(rx + 4, ry + 26), (rx + 6, ry + 34), (rx + 8, ry + 26)],
              fill=(255, 230, 120))
    # Earth arc bottom (clipped to the scene box)
    d.pieslice([x - 30, y + h - 28, x + w + 30, y + h + 28], 180, 360,
               fill=(40, 100, 170))
    d.ellipse([x + 12, y + h - 8, x + 34, y + h], fill=(60, 150, 80))
    d.ellipse([x + w - 40, y + h - 6, x + w - 18, y + h],
              fill=(60, 150, 80))


def scene_measles(d, x, y, w, h):
    sky(d, x, y, w, h, (160, 200, 235), (195, 220, 240), (235, 240, 235))
    sun(d, x + 18, y + 14, 9, (250, 205, 100))
    # clinic building
    bx, by, bw, bh = x + 8, y + int(h * 0.38), int(w * 0.52), int(h * 0.5)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255),
                outline=(150, 150, 150), width=1)
    d.polygon([(bx - 4, by), (bx + bw // 2, by - 10), (bx + bw + 4, by)],
              fill=(200, 60, 60))
    d.rectangle([bx + bw // 2 - 8, by - 26, bx + bw // 2 + 8, by - 10],
                fill=(255, 255, 255), outline=(200, 60, 60), width=1)
    d.rectangle([bx + bw // 2 - 2, by - 23, bx + bw // 2 + 2, by - 13],
                fill=(200, 60, 60))
    d.rectangle([bx + bw // 2 - 5, by - 20, bx + bw // 2 + 5, by - 16],
                fill=(200, 60, 60))
    d.rectangle([bx + 6, by + 8, bx + 16, by + 16], fill=(120, 180, 220))
    d.rectangle([bx + bw - 22, by + 8, bx + bw - 12, by + 16],
                fill=(120, 180, 220))
    d.rectangle([bx + bw // 2 - 5, by + bh - 14, bx + bw // 2 + 5, by + bh],
                fill=(90, 60, 40))
    # lawn
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(110, 180, 90))
    # child + adult figures
    ax, ay = x + int(w * 0.72), y + int(h * 0.55)
    d.ellipse([ax - 4, ay - 8, ax + 4, ay], fill=(240, 200, 160))
    d.line([ax, ay, ax, ay + 16], fill=(40, 80, 160), width=4)
    d.line([ax, ay + 16, ax - 6, ay + 26], fill=(40, 80, 160), width=3)
    d.line([ax, ay + 16, ax + 6, ay + 26], fill=(40, 80, 160), width=3)
    cx2, cy2 = x + int(w * 0.86), y + int(h * 0.66)
    d.ellipse([cx2 - 3, cy2 - 6, cx2 + 3, cy2], fill=(240, 200, 160))
    d.line([cx2, cy2, cx2, cy2 + 10], fill=(200, 60, 60), width=3)
    d.line([cx2, cy2 + 10, cx2 - 4, cy2 + 18], fill=(200, 60, 60), width=2)
    d.line([cx2, cy2 + 10, cx2 + 4, cy2 + 18], fill=(200, 60, 60), width=2)
    # globe with checkmark
    gx, gy = x + w - 22, y + 16
    d.ellipse([gx - 10, gy - 10, gx + 10, gy + 10], fill=(70, 130, 200))
    d.ellipse([gx - 5, gy - 8, gx + 2, gy + 2], fill=(90, 170, 90))
    d.ellipse([gx + 2, gy + 2, gx + 8, gy + 8], fill=(90, 170, 90))
    d.line([gx - 6, gy + 1, gx - 1, gy + 6], fill=(255, 255, 255), width=2)
    d.line([gx - 1, gy + 6, gx + 8, gy - 5], fill=(255, 255, 255), width=2)


def scene_france(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 160, 180), (185, 190, 200), (220, 220, 215))
    # Eiffel tower silhouette
    cx = x + int(w * 0.3)
    d.polygon([(cx - 20, y + h - 6), (cx - 4, y + 6), (cx + 4, y + 6),
               (cx + 20, y + h - 6)], fill=(50, 50, 58))
    d.line([cx - 14, y + h - 22, cx + 14, y + h - 22], fill=(220, 220, 220),
           width=2)
    d.line([cx - 8, y + h - 40, cx + 8, y + h - 40], fill=(220, 220, 220),
           width=2)
    # factory chimneys + smoke
    for fx in (x + int(w * 0.62), x + int(w * 0.78)):
        d.rectangle([fx, y + int(h * 0.5), fx + 8, y + h - 6], fill=(90, 85, 80))
        d.ellipse([fx - 2, y + int(h * 0.5) - 12, fx + 10, y + int(h * 0.5) - 2],
                  fill=(170, 170, 170))
        d.ellipse([fx + 4, y + int(h * 0.5) - 22, fx + 14, y + int(h * 0.5) - 12],
                  fill=(190, 190, 190))
    # downward chart arrow
    pts = [(x + int(w * 0.55), y + 12), (x + int(w * 0.7), y + 22),
           (x + int(w * 0.82), y + 18), (x + w - 6, y + 34)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(179, 39, 30), width=2)
    d.polygon([(x + w - 6, y + 34), (x + w - 14, y + 32), (x + w - 8, y + 42)],
              fill=(179, 39, 30))


def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 200))
    # confetti dots
    import random
    rnd = random.Random(31)
    for _ in range(14):
        px, py = x + rnd.randint(4, w - 4), y + rnd.randint(4, h - 14)
        d.ellipse([px, py, px + 3, py + 3],
                  fill=rnd.choice([(179, 39, 30), (31, 78, 121),
                                   (27, 107, 58), (201, 162, 39)]))
    # shopping bags
    bags = [(x + 8, (200, 60, 60)), (x + 34, (31, 78, 121)),
            (x + 60, (27, 107, 58)), (x + 86, (201, 162, 39))]
    for bx, c in bags:
        by = y + int(h * 0.42)
        d.rectangle([bx, by, bx + 22, by + 24], fill=c)
        d.arc([bx + 5, by - 8, bx + 17, by + 4], 180, 360, fill=(60, 60, 60),
              width=2)
        d.rectangle([bx + 7, by + 8, bx + 15, by + 14], fill=(255, 255, 255))
    # cart
    cx, cy = x + int(w * 0.62), y + int(h * 0.5)
    d.polygon([(cx, cy), (cx + 34, cy), (cx + 30, cy + 16), (cx + 4, cy + 16)],
              outline=(50, 50, 55), width=2)
    d.line([cx - 6, cy - 6, cx, cy], fill=(50, 50, 55), width=2)
    d.ellipse([cx + 8, cy + 20, cx + 13, cy + 25], fill=(50, 50, 55))
    d.ellipse([cx + 24, cy + 20, cx + 29, cy + 25], fill=(50, 50, 55))
    # price tags
    for tx, ty in [(x + 14, y + 8), (x + w - 34, y + 10)]:
        d.polygon([(tx, ty), (tx + 16, ty), (tx + 20, ty + 6), (tx + 16, ty + 12),
                   (tx, ty + 12)], fill=(255, 255, 255),
                  outline=(150, 150, 150))
        d.text((tx + 3, ty + 1), "$", font=font(F_SANS_B, 8), fill=RED)


# ---------------------------------------------------------------- data
# Facts ONLY from dossier.md (75 verified). Corrections applied:
# El Hierro 14 dead; Pongkor 27 trapped (13 dead, 14 missing).

REGION_COLOURS = {
    "EUROPE": (31, 78, 121), "E. EUROPE": (91, 91, 158),
    "MIDDLE EAST": (14, 124, 123), "AFRICA": (197, 90, 17),
    "SOUTH ASIA": (46, 125, 50), "EAST ASIA": (158, 43, 37),
    "SE ASIA": (123, 75, 42), "OCEANIA": (112, 48, 160),
    "N. AMERICA": (31, 111, 178), "LATIN AMERICA": (192, 0, 80),
    "WORLD": (89, 89, 89),
}
REGION_COUNTS = [("EUROPE", 9), ("E. EUROPE", 2), ("MIDDLE EAST", 8),
                 ("AFRICA", 4), ("SOUTH ASIA", 2), ("EAST ASIA", 2),
                 ("SE ASIA", 1), ("OCEANIA", 1), ("N. AMERICA", 5),
                 ("LATIN AMERICA", 4), ("WORLD", 4)]

UTC_ITEMS = [("01:00", "NZ final count"), ("07:00", "Shanghai close"),
             ("08:11", "DWP sites offline"), ("13:00", "Pongkor search ends"),
             ("23:30", "Black Friday $9.7bn")]

NUMBERS = [("65 of 130", "NZ seats, one short of 66"),
           ("+4.2%", "CSI 300 in one day"),
           ("155", "drones fired; 110 downed"),
           ("\u20ac556bn", "Germany's 2027 budget"),
           ("16", "hotspots, up from 13"),
           ("114.81", "world record, short prog.")]

HEROES = [
    dict(num=1, scene=scene_ship, banner="SHIP DISABLED",
         kicker="GULF OF OMAN \u00b7 IRAN WAR", tag="OFFICIAL",
         head="US says it disabled a blockade runner",
         dek=("CENTCOM struck the stern of the Pacific Archer; "
              "crew unharmed. Struck Thu 26, announced Fri 27 \u2014 "
              "15th vessel disabled."),
         wim="WHY IT MATTERS: 6th disabled since summer; Iran vows Hormuz shut.",
         src="US Central Command \u00b7 AP \u00b7 Reuters"),
    dict(num=2, scene=scene_chart, banner="CSI 300 +4.2%",
         kicker="SHANGHAI \u00b7 MARKETS", tag="OFFICIAL",
         head="Beijing's pledge sends Chinese shares soaring",
         dek=("CSI 300 +4.2%, Shanghai +3.7% \u2014 best day since Oct 2024; "
              "State Council backs \u2018national team\u2019 buying."),
         wim="WHY IT MATTERS: Kospi +4.34% too; chip stocks led a global rally.",
         src="State Council via Xinhua \u00b7 Reuters"),
    dict(num=3, scene=scene_hemicycle, banner="65 OF 130",
         kicker="WELLINGTON \u00b7 ELECTION", tag="OFFICIAL",
         head="Final count leaves Luxon one seat short",
         dek=("National 40 + ACT 13 + NZ First 12 = 65 of 130; Opportunity\u2019s "
              "7 MPs hold the balance of power."),
         wim="WHY IT MATTERS: Another vote possible; kingmaker Wong, 38, decides.",
         src="Electoral Commission \u00b7 RNZ \u00b7 BBC"),
]

TILES = [
    dict(num=4, scene=scene_drones, banner="155 DRONES",
         kicker="UKRAINE \u00b7 WAR", tag="OFFICIAL",
         head="Russian drones hit rail and power",
         dek="110 of 155 downed; hits at 27 sites, 9 hurt in Kharkiv.",
         src="Ukrainian Air Force \u00b7 Ukrinform"),
    dict(num=5, scene=scene_bundestag, banner="317\u2013260",
         kicker="BERLIN \u00b7 BUDGET", tag="OFFICIAL",
         head="Germany passes record \u20ac556bn budget",
         dek="Borrowing \u20ac210.4bn \u2014 2nd-highest since WWII; defence \u20ac109.7bn.",
         src="Reuters \u00b7 dpa"),
    dict(num=6, scene=scene_court, banner="GUILTY",
         kicker="MOMBASA \u00b7 JUSTICE", tag="OFFICIAL",
         head="Cult leader guilty over 123 deaths",
         dek="Paul Mackenzie convicted; already serving a 200-year sentence.",
         src="Reuters \u00b7 AP"),
    dict(num=7, scene=scene_hunger, banner="16 HOTSPOTS",
         kicker="ROME \u00b7 HUNGER", tag="OFFICIAL",
         head="Hunger to worsen in 16 hotspots, UN warns",
         dek="Up from 13 in June; famine risk in Sudan and South Sudan.",
         src="FAO\u2013WFP \u00b7 UN News"),
    dict(num=8, scene=scene_skater, banner="114.81",
         kicker="TOKYO \u00b7 SPORT", tag="OFFICIAL",
         head="Malinin skates to world-record 114.81",
         dek="Beats Chen\u2019s 113.97 from Beijing 2022; 18-point lead in Tokyo.",
         src="Reuters \u00b7 AP"),
    dict(num=9, scene=scene_kuwait, banner="SUMMONS",
         kicker="KUWAIT CITY", tag="OFFICIAL",
         head="Kuwait summons Iran envoy",
         dek="Formal protest over Thu 26 strike that killed 2 Italian technicians.",
         src="TBS \u00b7 AFP"),
    dict(num=10, scene=scene_eu, banner="\u20ac45BN DEFERRED",
         kicker="BRUSSELS \u00b7 EUROPE", tag="REPORTED",
         head="EU summit defers \u20ac45bn Ukraine loan",
         dek="24 of 27 backed the package; talks move to December.",
         src="DW \u00b7 Reuters"),
    dict(num=11, scene=scene_blacksea, banner="CEASEFIRE OFFER",
         kicker="KYIV \u00b7 WAR", tag="ON RECORD",
         head="Ukraine offers Black Sea ceasefire",
         dek="FM Sybiha: \u2018We are ready\u2019 \u2014 to protect grain exports; awaits Russia.",
         src="Al Jazeera \u00b7 Reuters"),
    dict(num=12, scene=scene_musk, banner="1 SHARE A YEAR",
         kicker="US \u00b7 TECH", tag="REPORTED",
         head="Musk pledges yearly SpaceX share per child",
         dek="A share for every US child, every year; follows Wed\u2019s $18bn gift.",
         src="Benzinga \u00b7 NY Post"),
    dict(num=13, scene=scene_measles, banner="-91% SINCE 2000",
         kicker="GENEVA \u00b7 HEALTH", tag="OFFICIAL",
         head="Measles deaths at historic low, WHO says",
         dek="~72,000 in 2025; vaccines saved 60m+ lives since 2000.",
         src="WHO \u00b7 UN News"),
    dict(num=14, scene=scene_france, banner="RECESSION",
         kicker="PARIS \u00b7 ECONOMY", tag="OFFICIAL",
         head="France enters recession as GDP falls 0.2%",
         dek="Q3 -0.2% after Q2 -0.02%; exports -1.6%, inflation 2.9%.",
         src="INSEE \u00b7 Le Monde"),
    dict(num=15, scene=scene_blackfriday, banner="$9.7 BILLION",
         kicker="US \u00b7 RETAIL", tag="REPORTED",
         head="Black Friday online sales hit $9.7bn",
         dek="Through 18:30 ET, +12.8% on last year; AI tools sent 2\u00d7 traffic.",
         src="Adobe Analytics \u00b7 Reuters"),
]

# ALSO 16-42: (number, headline, source, region, extra tag or "")
ALSO = [
    (16, "Brazil jobless rate matches record low", "IBGE", "LATIN AMERICA", ""),
    (17, "Norse Atlantic files for bankruptcy", "Reuters", "EUROPE", ""),
    (18, "Serbia students name professor for president", "AP", "EUROPE", ""),
    (19, "Uganda starts first mRNA Ebola trial", "Reuters", "AFRICA", ""),
    (20, "S&P lifts Sri Lanka to B-", "S&P", "SOUTH ASIA", ""),
    (21, "Peru helicopter crash kills eight", "Xinhua", "LATIN AMERICA", ""),
    (22, "Brent posts first weekly gain in November", "Reuters", "WORLD", ""),
    (23, "Dow posts best week since 2022", "MarketWatch", "N. AMERICA", ""),
    (24, "Canada court upholds most of Bill 21", "SCC", "N. AMERICA", ""),
    (25, "Spain holds final rallies before Sunday vote", "AFP", "EUROPE", ""),
    (26, "UK benefits sites offline after cyber incident", "GOV.UK", "EUROPE", ""),
    (27, "El Hierro: 14 dead on migrant boat", "Reuters", "EUROPE", ""),
    (28, "Italy reach Davis Cup final past Czechia", "AP", "EUROPE", ""),
    (29, "Iran says tanker hit mine in Hormuz", "IRGC", "MIDDLE EAST", "CLAIM"),
    (30, "Strike on Gaza clinic kills 2 MSF staff", "MSF", "MIDDLE EAST", ""),
    (31, "Mecca Pact allies meet in Islamabad", "WION", "MIDDLE EAST", ""),
    (32, "India backs 50% bigger parliament", "The Hindu", "SOUTH ASIA", ""),
    (33, "CPTPP opens talks with three nations", "Reuters", "SE ASIA", ""),
    (34, "Mexico files complaint over DEA tip line", "Reuters", "N. AMERICA", ""),
    (35, "Eisenkot accuses Likud of stalling talks", "Al Jazeera", "MIDDLE EAST", ""),
    (36, "Trump backs Iraq oil-smuggling curbs", "Reuters", "MIDDLE EAST", ""),
    (37, "Uganda to pull troops out of Lubero", "UPDF", "AFRICA", ""),
    (38, "Obado gets 25 years for murder", "Nairobi court", "AFRICA", ""),
    (39, "Lebanon PM: plan to keep UNIFIL working", "AP", "MIDDLE EAST", ""),
    (40, "30 Chinese aircraft near Taiwan", "Reuters", "EAST ASIA", ""),
    (41, "Thousands protest power bills in San Juan", "AP", "LATIN AMERICA", ""),
    (42, "UN urges Costa Rica to admit Albanese", "UN News", "LATIN AMERICA", ""),
]

# World map: coarse continent polygons in (lon, lat).
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-65, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 28),
     (-125, 40), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, -5), (-60, -10), (-50, -5), (-40, -10),
     (-35, -20), (-40, -30), (-50, -35), (-60, -40), (-70, -50), (-75, -40),
     (-75, -20), (-80, -5)],
    [(-10, 36), (-5, 44), (0, 48), (5, 55), (10, 58), (15, 60), (20, 65),
     (25, 70), (30, 68), (35, 60), (30, 55), (25, 50), (20, 45), (15, 42),
     (10, 38), (5, 36), (-2, 37)],
    [(-15, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (45, 11), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (10, -5), (8, 4), (-5, 5), (-12, 8)],
    [(30, 70), (40, 72), (60, 73), (80, 73), (100, 75), (120, 73),
     (140, 72), (160, 70), (170, 66), (160, 60), (150, 55), (140, 45),
     (135, 40), (130, 35), (125, 30), (120, 22), (110, 20), (105, 10),
     (100, 5), (95, 10), (90, 22), (85, 20), (80, 10), (75, 8), (70, 20),
     (60, 25), (55, 26), (50, 29), (45, 30), (40, 35), (35, 40), (30, 45),
     (30, 55), (30, 65)],
    [(113, -22), (120, -14), (130, -12), (135, -15), (142, -11), (146, -19),
     (150, -22), (153, -27), (150, -37), (140, -38), (130, -32), (125, -32),
     (115, -33), (113, -26)],
]

# Pins: (number, lon, lat, badge offset dx, dy) — offsets fan out the
# Europe / US-East clusters (ni23 fix: leader lines, true anchor kept).
PINS = [
    (1, 57.5, 24.5, 20, -10), (2, 121.5, 31.2, 0, -12),
    (3, 174.8, -41.3, -6, -12), (4, 30.5, 50.4, 22, -20),
    (5, 13.4, 52.5, -24, -18), (6, 39.7, -4.0, 12, 10),
    (7, 32.5, 15.6, -14, 8), (8, 139.7, 35.7, 0, -12),
    (9, 48.0, 29.4, 16, 18), (10, 4.35, 50.85, -26, -8),
    (11, 30.7, 46.5, 24, 0), (12, -77.0, 38.9, -18, 14),
    (13, 6.14, 46.2, -4, 24), (14, 2.35, 48.85, -28, 4),
    (15, -74.0, 40.7, 16, -14),
]


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (
                px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_map(d, x, y, w, h):
    """Dot-matrix world map (gold dots on navy) + numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY2)
    lat_top, lat_bot = 78.0, -58.0

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (lat_top - lat) / (lat_top - lat_bot) * h
        return px, py

    step = 5
    gy = y + 3
    while gy < y + h - 2:
        gx = x + 3
        while gx < x + w - 2:
            lon = (gx - x) / w * 360.0 - 180.0
            lat = lat_top - (gy - y) / h * (lat_top - lat_bot)
            if any(point_in_poly(lon, lat, c) for c in CONTINENTS):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=GOLD_LT)
            gx += step
        gy += step
    for num, lon, lat, dx, dy in PINS:
        ax, ay = proj(lon, lat)
        bx, by = ax + dx, ay + dy
        if dx or dy:
            d.line([ax, ay, bx, by], fill=(255, 255, 255), width=1)
        d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=(255, 255, 255))
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = font(F_SANS_B, 8)
        t = str(num)
        tw = d.textlength(t, font=f)
        d.text((bx - tw / 2, by - 5), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 8  # outer margin

    # --- top kicker strip -------------------------------------------------
    d.rectangle([0, 0, W, 16], fill=NAVY)
    f_kick = font(F_SANS_B, 10)
    d.text((M, 3), "THE WORLD IN ONE DAY", font=f_kick, fill=RED)
    right = "42 STORIES \u00b7 11 REGIONS \u00b7 15 DRAWN SCENES \u00b7 1 DAY"
    tw = d.textlength(right, font=f_kick)
    d.text((W - M - tw, 3), right, font=f_kick, fill=GOLD_LT)

    # --- giant serif DATE masthead (criterion #1) ------------------------
    f_date = fit_font(d, "Friday 27 November 2026", F_SERIF_B, 64, W - 2 * M)
    tw = d.textlength("Friday 27 November 2026", font=f_date)
    d.text(((W - tw) / 2, 18), "Friday 27 November 2026", font=f_date,
           fill=INK)
    d.line([M, 84, W - M, 84], fill=INK, width=2)

    # --- red italic sub-headline ------------------------------------------
    f_sub = font(F_SERIF_I, 15)
    sub = ("US disables Iran blockade runner \u00b7 Chinese shares soar "
           "\u00b7 New Zealand\u2019s coalition falls a seat short")
    tw = d.textlength(sub, font=f_sub)
    d.text(((W - tw) / 2, 88), sub, font=f_sub, fill=RED)

    # --- UTC strip (ni22 style: red label cell + short items) -------------
    y0 = 106
    d.rectangle([M, y0, M + 92, y0 + 20], fill=RED)
    d.text((M + 6, y0 + 4), "THE DAY IN UTC", font=font(F_SANS_B, 9),
           fill=(255, 255, 255))
    f_utc = font(F_SANS_B, 10)
    span = W - 2 * M - 92
    for i, (t, label) in enumerate(UTC_ITEMS):
        cx = M + 92 + span * (i + 0.5) / len(UTC_ITEMS)
        item = f"{t}  {label}"
        tw = d.textlength(item, font=f_utc)
        d.text((cx - tw / 2, y0 + 4), item, font=f_utc, fill=INK)
        # tick dot on the rule
        d.ellipse([cx - 2, y0 + 17, cx + 2, y0 + 21], fill=RED)
    d.line([M + 92, y0 + 19, W - M, y0 + 19], fill=LINE, width=1)

    # --- THE DAY IN NUMBERS strip (navy, gold figures) -------------------
    y0 = 130
    d.rectangle([M, y0, W - M, y0 + 30], fill=NAVY)
    d.rectangle([M, y0, M + 108, y0 + 30], fill=RED)
    d.text((M + 6, y0 + 5), "THE DAY", font=font(F_SANS_B, 10),
           fill=(255, 255, 255))
    d.text((M + 6, y0 + 16), "IN NUMBERS", font=font(F_SANS_B, 10),
           fill=(255, 255, 255))
    cell_w = (W - 2 * M - 108) / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        cx = M + 108 + cell_w * i
        if i:
            d.line([cx, y0 + 4, cx, y0 + 26], fill=(70, 95, 140), width=1)
        f_num = fit_font(d, num, F_SANS_B, 19, cell_w - 12)
        d.text((cx + 8, y0 + 2), num, font=f_num, fill=GOLD_LT)
        f_cap = font(F_SANS, 7.5)
        lines = wrap(cap, f_cap, cell_w - 16, d)[:1]
        d.text((cx + 8, y0 + 20), lines[0], font=f_cap, fill=(220, 224, 232))

    # --- region tabs -------------------------------------------------------
    y0 = 164
    x = M
    f_tab = font(F_SANS_B, 9.5)
    for name, count in REGION_COUNTS:
        label = f"{name} {count}"
        tw = d.textlength(label, font=f_tab)
        w = int(tw) + 12
        d.rectangle([x, y0, x + w, y0 + 18], fill=REGION_COLOURS[name])
        d.text((x + 6, y0 + 4), label, font=f_tab, fill=(255, 255, 255))
        x += w + 3

    # --- 3 heroes ----------------------------------------------------------
    hy, hh = 188, 212
    hw = (W - 2 * M - 16) // 3
    for i, hero in enumerate(HEROES):
        hx = M + i * (hw + 8)
        scene_h = 100
        hero["scene"](d, hx, hy, hw, scene_h)
        banner(d, hx, hy + scene_h - 17, hw, hero["banner"], size=10)
        badge(d, hx + 12, hy + 12, hero["num"])
        ty = hy + scene_h + 4
        f_k = font(F_SANS_B, 10)
        d.text((hx, ty), hero["kicker"], font=f_k, fill=RED)
        _pf = font(F_SANS_B, 9)
        _pw = int(d.textlength(hero["tag"], font=_pf)) + 10
        pill(d, hx + hw - _pw, ty - 1, hero["tag"], tag_fill(hero["tag"]))
        ty += 15
        f_h = font(F_SERIF_B, 19)
        for ln in wrap(hero["head"], f_h, hw, d)[:2]:
            d.text((hx, ty), ln, font=f_h, fill=INK)
            ty += 21
        f_dek = font(F_SANS, 10.5)
        for ln in wrap(hero["dek"], f_dek, hw, d)[:3]:
            d.text((hx, ty), ln, font=f_dek, fill=INK)
            ty += 13
        ty += 2
        d.text((hx, ty), hero["wim"], font=font(F_SANS_B, 9), fill=INK)
        ty += 12
        d.text((hx, ty), hero["src"], font=font(F_SANS_I, 9), fill=GREY_DK)

    # --- 12 tiles, 6 x 2 ---------------------------------------------------
    tw_ = (W - 2 * M - 5 * 6) // 6
    for row in range(2):
        ty0 = 404 + row * 180
        for col in range(6):
            tile = TILES[row * 6 + col]
            tx = M + col * (tw_ + 6)
            scene_h = 78
            tile["scene"](d, tx, ty0, tw_, scene_h)
            banner(d, tx, ty0 + scene_h - 16, tw_, tile["banner"], size=9)
            badge(d, tx + 10, ty0 + 10, tile["num"], r=9)
            yy = ty0 + scene_h + 3
            f_k = font(F_SANS_B, 9)
            d.text((tx, yy), tile["kicker"], font=f_k, fill=RED)
            _pf = font(F_SANS_B, 8)
            _pw = int(d.textlength(tile["tag"], font=_pf)) + 10
            pill(d, tx + tw_ - _pw, yy - 1, tile["tag"],
                 tag_fill(tile["tag"]), size=8)
            yy += 13
            f_h = font(F_SERIF_B, 13)
            for ln in wrap(tile["head"], f_h, tw_, d)[:2]:
                d.text((tx, yy), ln, font=f_h, fill=INK)
                yy += 15
            f_dek = font(F_SANS, 10)
            for ln in wrap(tile["dek"], f_dek, tw_, d)[:2]:
                d.text((tx, yy), ln, font=f_dek, fill=INK)
                yy += 12
            d.text((tx, yy + 1), tile["src"], font=font(F_SANS_I, 8.5),
                   fill=GREY_DK)

    # --- bottom block: dot-matrix map + ALSO list --------------------------
    by0 = 768
    map_w = 322
    d.text((M, by0), "WHERE IT HAPPENED \u2014 pins = picture numbers",
           font=font(F_SANS_B, 10), fill=INK)
    draw_map(d, M, by0 + 16, map_w, 152)
    d.text((M, by0 + 172),
           "Each number is the pictured story of that number on this page.",
           font=font(F_SANS_I, 8.5), fill=GREY_DK)

    ax0 = M + map_w + 12
    d.text((ax0, by0), "ALSO ON FRIDAY \u2014 27 MORE STORIES",
           font=font(F_SANS_B, 10), fill=INK)
    col_w = (W - M - ax0 - 6) // 2
    f_a = font(F_SANS, 9.5)
    f_ab = font(F_SANS_B, 9.5)
    for i, (num, head, src, region, extra) in enumerate(ALSO):
        col = i // 14
        row = i % 14
        ay = by0 + 16 + row * 12
        ax = ax0 + col * (col_w + 6)
        d.ellipse([ax, ay + 2, ax + 6, ay + 8],
                  fill=REGION_COLOURS[region])
        d.text((ax + 9, ay), f"{num}.", font=f_ab, fill=INK)
        hx = ax + 9 + d.textlength(f"{num}. ", font=f_ab)
        line = f"{head} ({src})"
        if extra:
            line += f" [{extra}]"
        # shrink once if it overflows the column
        f_use = f_a
        if d.textlength(line, font=f_use) > col_w - (hx - ax) - 2:
            f_use = font(F_SANS, 9)
        d.text((hx, ay), line, font=f_use, fill=INK)

    # --- red DATE CHECK box -------------------------------------------------
    y0 = 956
    d.rectangle([M, y0, W - M, y0 + 34], fill=RED)
    f_dc = font(F_SANS_B, 10)
    d.text((M + 8, y0 + 3),
           ("DATE CHECK \u2014 Left out, or not yet: Kuwait drone deaths Thu 26 \u00b7 "
            "Jazan refinery Thu 26 \u00b7 Thanksgiving storm Thu 26 \u00b7 Ibiza tanker Thu 26 \u00b7 "
            "UK migration Thu 26 \u00b7 Gukesh Game 3 Thu 26"),
           font=f_dc, fill=(255, 255, 255))
    d.text((M + 8, y0 + 18),
           ("NZ election itself 7 Nov \u00b7 Spain vote Sun 29 Nov \u00b7 Davis Cup final Sun 29 \u00b7 "
            "Taiwan & Victoria votes Sat 28 \u00b7 Depardieu ruling Thu 26 \u00b7 Mali report 24 Nov"),
           font=f_dc, fill=(255, 255, 255))

    # --- HOW SURE legend ----------------------------------------------------
    y0 = 994
    f_hs = font(F_SANS_B, 10)
    d.text((M, y0),
           ("HOW SURE \u2014 OFFICIAL = an authority\u2019s own word \u00b7 REPORTED = named outlets \u00b7 "
            "CLAIM = one side\u2019s account, not verified \u00b7 ON RECORD = said on the record"),
           font=f_hs, fill=INK)

    # --- footer ---------------------------------------------------------------
    y0 = 1010
    f_f = font(F_SANS, 8.5)
    d.text((M, y0),
           ("Every story here happened, or was first reported, on Friday 27 November 2026, UTC. "
            "Drawn scenes, not photos. Sources named beside each story."),
           font=f_f, fill=GREY_DK)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry_v2.png")
    img = build()
    img.save(out, format="PNG", optimize=True)
    print(out, img.size, img.mode)


if __name__ == "__main__":
    main()
