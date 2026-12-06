#!/usr/bin/env python3
"""Build-time renderer for the 5 Dec 2026 world-news edition (PIL, build only)."""
import math, os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
NAVY = (18, 32, 56); NAVY2 = (24, 48, 78); CREAM = (246, 238, 220)
PAPER = (252, 248, 236); INK = (26, 28, 34); MUT = (96, 92, 82)
RED = (178, 34, 34); GOLD = (201, 154, 46); TEAL = (16, 110, 104)
GREEN = (28, 128, 74); AMBER = (176, 116, 18); LINE = (206, 194, 168)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = {}
def font(path, size):
    if (path, size) not in F: F[(path, size)] = ImageFont.truetype(path, size)
    return F[(path, size)]
def tw(d, s, f): return d.textlength(s, font=f)
def wrap(d, s, f, width):
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def text(d, xy, s, f, fill=INK, anchor=None):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
def block(d, x, y, s, f, width, fill=INK, lh=None, maxlines=9):
    lh = lh or int(f.size * 1.18)
    for i, ln in enumerate(wrap(d, s, f, width)[:maxlines]):
        text(d, (x, y + i * lh), ln, f, fill)
    return y + min(len(wrap(d, s, f, width)), maxlines) * lh
def pill(d, x_right, y, label):
    f = font(SANSB, 10); w = tw(d, label, f) + 14
    col = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED,
           "SCHEDULED": NAVY2}.get(label, MUT)
    d.rounded_rectangle([x_right - w, y, x_right, y + 16], 8, fill=col)
    text(d, (x_right - w / 2, y + 8), label, f, (255, 255, 255), "mm")
    return w
def numchip(d, x, y, n, col=RED, r=13):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=col, outline=(255, 255, 255), width=2)
    text(d, (x + r, y + r + 1), str(n), font(SANSB, 14 if n < 10 else 12),
         (255, 255, 255), "mm")
def sky(d, box, top, bot):
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, y1 - y0 - 1)
        d.line([x0, y0 + i, x1, y0 + i],
               fill=tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3)))
def person(d, x, y, s, col):
    d.ellipse([x - s * .32, y - s, x + s * .32, y - s * .36], fill=col)
    d.polygon([(x - s * .42, y), (x + s * .42, y), (x + s * .24, y - s * .42),
               (x - s * .24, y - s * .42)], fill=col)
def flame(d, x, y, s):
    d.polygon([(x, y - s), (x + s * .45, y), (x - s * .45, y)], fill=(232, 116, 24))
    d.polygon([(x, y - s * .62), (x + s * .26, y), (x - s * .26, y)], fill=(250, 196, 60))

def scene(d, box, kind):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    pal = {"ballot": ((250, 214, 140), (238, 168, 92)), "barrage": ((16, 24, 52), (64, 52, 84)),
           "court": ((196, 218, 238), (238, 232, 210)), "missile": ((24, 34, 70), (112, 92, 110)),
           "jet": ((150, 198, 228), (52, 110, 160)), "tunnel": ((70, 66, 70), (30, 28, 30)),
           "mine": ((226, 198, 150), (168, 128, 88)), "bitcoin": ((28, 30, 52), (70, 44, 92)),
           "power": ((40, 48, 78), (96, 96, 110)), "forum": ((210, 226, 232), (150, 178, 190)),
           "tanker": ((170, 210, 230), (40, 96, 140)), "sarov": ((188, 204, 214), (120, 134, 144)),
           "press": ((224, 228, 238), (170, 180, 204)), "protest": ((246, 214, 160), (222, 160, 110))}
    top, bot = pal.get(kind, ((200, 210, 220), (150, 160, 170)))
    sky(d, box, top, bot)
    gy = y1 - max(8, h // 9)
    if kind == "ballot":
        d.rectangle([x0, gy, x1, y1], fill=(150, 104, 62))
        cx, cy = x0 + w * .42, y0 + h * .52
        d.rounded_rectangle([cx - w * .2, cy - h * .3, cx + w * .2, cy + h * .34], 10,
                            fill=(240, 240, 234), outline=NAVY, width=3)
        d.rectangle([cx - w * .2, cy - h * .3, cx + w * .2, cy - h * .16], fill=TEAL)
        for i, c in enumerate([(206, 40, 40), (40, 90, 200), (240, 180, 40),
                               (40, 160, 90), (150, 60, 180), (240, 120, 40)]):
            mx = cx - w * .12 + (i % 3) * w * .12; my = cy + h * .02 + (i // 3) * h * .17
            d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=c, outline=(255, 255, 255), width=2)
        for i in range(4): person(d, x0 + w * (.7 + i * .075), gy + 4, min(46, h * .3), (52, 44, 60))
        d.polygon([(x0 + 8, y0 + 8), (x0 + w * .3, y0 + 8), (x0 + 8, y0 + h * .3)], fill=(206, 40, 40))
    elif kind == "barrage":
        for i in range(26):
            sx = x0 + (i * 53) % w; sy = y0 + (i * 29) % max(10, h // 2)
            d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 240, 200))
        for i in range(6):
            bx = x0 + i * w // 6; bh = h * (.3 + (i % 3) * .12)
            d.rectangle([bx + 3, gy - bh, bx + w // 6 - 4, gy], fill=(30, 34, 52))
            for r in range(3):
                for c in range(2):
                    if (i + r + c) % 2 == 0:
                        d.rectangle([bx + 9 + c * 14, gy - bh + 8 + r * 16,
                                     bx + 17 + c * 14, gy - bh + 16 + r * 16], fill=(250, 206, 110))
        d.rectangle([x0, gy, x1, y1], fill=(22, 24, 38))
        for i in range(5):
            sx, sy = x0 + w * (.12 + i * .18), y0 + h * .12
            d.line([sx, sy, sx + w * .16, sy + h * .34], fill=(250, 170, 80), width=3)
            d.ellipse([sx + w * .15, sy + h * .32, sx + w * .19, sy + h * .4], fill=(250, 220, 150))
        flame(d, x0 + w * .78, gy, h * .42)
    elif kind == "court":
        d.rectangle([x0, gy, x1, y1], fill=(120, 128, 120))
        d.polygon([(x0 + w * .12, y0 + h * .3), (x0 + w * .5, y0 + h * .1),
                   (x0 + w * .88, y0 + h * .3)], fill=(236, 230, 214), outline=NAVY)
        d.rectangle([x0 + w * .14, y0 + h * .3, x0 + w * .86, gy], fill=(244, 240, 226))
        for i in range(5):
            cx = x0 + w * (.22 + i * .14)
            d.rectangle([cx - 6, y0 + h * .36, cx + 6, gy - 6], fill=(210, 204, 188), outline=(150, 144, 128))
        cx, cy, r = x0 + w * .5, y0 + h * .24, min(w, h) * .11
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=NAVY, width=3)
        d.line([cx, cy, cx, cy - r * .8], fill=INK, width=3)
        d.line([cx, cy, cx + r * .55, cy], fill=RED, width=3)
        d.rectangle([x0 + w * .08, gy - 8, x0 + w * .92, gy], fill=(190, 184, 168))
    elif kind == "missile":
        for i in range(7):
            bx = x0 + i * w // 7; bh = h * (.34 + (i % 4) * .1)
            d.rectangle([bx + 2, gy - bh, bx + w // 7 - 3, gy], fill=(44, 46, 66))
            d.rectangle([bx + 8, gy - bh + 8, bx + 15, gy - bh + 15], fill=(250, 214, 130))
        d.rectangle([x0, gy, x1, y1], fill=(34, 34, 48))
        d.arc([x0 + w * .08, y0 + h * .05, x0 + w * .92, y0 + h * 1.1], 180, 330,
              fill=(250, 190, 90), width=4)
        bx, by = x0 + w * .62, y0 + h * .3
        for a in range(0, 360, 30):
            d.line([bx, by, bx + 26 * math.cos(math.radians(a)),
                    by + 26 * math.sin(math.radians(a))], fill=(255, 226, 150), width=3)
        d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 250, 230))
    elif kind == "jet":
        d.rectangle([x0, y0 + h * .62, x1, y1], fill=(34, 96, 142))
        for i in range(6):
            d.arc([x0 + i * w // 6, y0 + h * .66, x0 + (i + 1) * w // 6, y0 + h * .8],
                  0, 180, fill=(180, 220, 240), width=2)
        jx, jy = x0 + w * .34, y0 + h * .34
        d.polygon([(jx - 52, jy + 10), (jx + 46, jy - 6), (jx + 58, jy + 2),
                   (jx + 6, jy + 12), (jx - 8, jy + 30), (jx - 22, jy + 12)], fill=(52, 60, 74))
        d.polygon([(jx - 14, jy + 2), (jx + 8, jy - 26), (jx + 22, jy + 2)], fill=(70, 80, 96))
        px, py = x0 + w * .68, y0 + h * .3
        d.pieslice([px - 30, py - 22, px + 30, py + 22], 180, 360, fill=(240, 120, 40))
        d.line([px - 28, py, px, py + 30], fill=INK, width=2)
        d.line([px + 28, py, px, py + 30], fill=INK, width=2)
        person(d, px, py + 58, 26, INK)
        bx, by = x0 + w * .66, y0 + h * .8
        d.polygon([(bx - 44, by), (bx + 44, by), (bx + 30, by + 16), (bx - 30, by + 16)], fill=(236, 236, 230))
        d.rectangle([bx - 12, by - 16, bx + 14, by], fill=TEAL)
    elif kind == "tunnel":
        d.rectangle([x0, gy, x1, y1], fill=(24, 24, 26))
        d.pieslice([x0 + w * .14, y0 + h * .08, x0 + w * .86, y1 + h * .5], 180, 360,
                   fill=(16, 16, 18), outline=(150, 146, 140), width=5)
        tx, ty = x0 + w * .4, gy - h * .34
        d.rectangle([tx, ty, tx + w * .34, gy - 8], fill=(196, 120, 60))
        d.rectangle([tx + w * .34, ty + h * .1, tx + w * .46, gy - 8], fill=(90, 100, 116))
        for wx in (tx + 16, tx + w * .3, tx + w * .42):
            d.ellipse([wx - 10, gy - 18, wx + 10, gy + 2], fill=(18, 18, 20), outline=(160, 160, 160))
        flame(d, tx + w * .14, ty + 4, h * .5); flame(d, tx + w * .3, ty + 2, h * .38)
        for i in range(4):
            d.ellipse([x0 + w * (.3 + i * .1), y0 + h * .1, x0 + w * (.42 + i * .1),
                       y0 + h * .3], fill=(96, 94, 98))
    elif kind == "mine":
        d.polygon([(x0, gy), (x0 + w * .3, y0 + h * .22), (x0 + w * .55, gy)], fill=(146, 108, 74))
        d.polygon([(x0 + w * .4, gy), (x0 + w * .72, y0 + h * .3), (x1, gy)], fill=(120, 88, 60))
        d.rectangle([x0, gy, x1, y1], fill=(104, 78, 54))
        hx = x0 + w * .58
        d.line([hx - 26, gy, hx, y0 + h * .18], fill=(52, 48, 48), width=5)
        d.line([hx + 26, gy, hx, y0 + h * .18], fill=(52, 48, 48), width=5)
        d.line([hx - 18, gy - h * .22, hx + 18, gy - h * .22], fill=(52, 48, 48), width=4)
        d.ellipse([hx - 12, y0 + h * .14, hx + 12, y0 + h * .14 + 24], outline=(52, 48, 48), width=4)
        d.rectangle([x0 + w * .1, gy - h * .2, x0 + w * .34, gy - 6], fill=(70, 76, 88))
        d.rectangle([x0 + w * .34, gy - max(10, h * .14), x0 + w * .44, gy - 2], fill=(200, 160, 70))
    elif kind == "bitcoin":
        pts = [(x0 + w * .06, y0 + h * .26), (x0 + w * .3, y0 + h * .4),
               (x0 + w * .48, y0 + h * .34), (x0 + w * .68, y0 + h * .62),
               (x0 + w * .94, y0 + h * .82)]
        d.line(pts, fill=(250, 90, 80), width=5)
        for px, py in pts: d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 220, 200))
        cx, cy, r = x0 + w * .24, y0 + h * .68, min(w, h) * .24
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 178, 44), outline=(255, 230, 170), width=4)
        text(d, (cx, cy + 2), "B", font(SANSB, int(r * 1.1)), (90, 56, 8), "mm")
        d.polygon([(x0 + w * .9, y0 + h * .72), (x0 + w * .98, y0 + h * .9),
                   (x0 + w * .82, y0 + h * .9)], fill=(250, 90, 80))
    elif kind == "power":
        d.rectangle([x0, gy, x1, y1], fill=(30, 32, 44))
        px = x0 + w * .3
        d.line([px - 34, gy, px, y0 + h * .14], fill=(170, 176, 190), width=4)
        d.line([px + 34, gy, px, y0 + h * .14], fill=(170, 176, 190), width=4)
        d.line([px - 52, y0 + h * .24, px + 52, y0 + h * .24], fill=(170, 176, 190), width=4)
        d.line([px - 40, y0 + h * .42, px + 40, y0 + h * .42], fill=(170, 176, 190), width=3)
        d.line([px - 52, y0 + h * .24, x0, y0 + h * .4], fill=(120, 126, 140), width=2)
        d.line([px + 52, y0 + h * .24, x1, y0 + h * .44], fill=(120, 126, 140), width=2)
        for i in range(3):
            hx = x0 + w * (.56 + i * .15)
            d.rectangle([hx, gy - h * .3, hx + w * .12, gy], fill=(38, 40, 56))
            d.polygon([(hx - 4, gy - h * .3), (hx + w * .06, gy - h * .44),
                       (hx + w * .12 + 4, gy - h * .3)], fill=(52, 54, 70))
            d.rectangle([hx + 10, gy - h * .2, hx + 22, gy - h * .08], fill=(70, 72, 88))
        cx, cy, r = x0 + w * .84, y0 + h * .2, 17
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 230))
        d.ellipse([cx - r + 12, cy - r - 4, cx + r + 8, cy + r - 6], fill=top)
    elif kind == "forum":
        d.rectangle([x0, gy, x1, y1], fill=(104, 122, 130))
        d.ellipse([x0 + w * .14, y0 + h * .44, x0 + w * .86, y0 + h * .92],
                  fill=(236, 232, 220), outline=NAVY, width=3)
        d.ellipse([x0 + w * .3, y0 + h * .56, x0 + w * .7, y0 + h * .82], fill=(196, 210, 214))
        for i, c in enumerate([(206, 40, 40), (40, 90, 160), (40, 150, 90), (240, 180, 40)]):
            fx = x0 + w * (.16 + i * .22)
            d.line([fx, y0 + h * .14, fx, y0 + h * .5], fill=INK, width=3)
            d.rectangle([fx, y0 + h * .14, fx + 34, y0 + h * .14 + 20], fill=c)
        for i in range(5): person(d, x0 + w * (.24 + i * .13), y0 + h * .52, h * .3, (44, 52, 70))
    elif kind == "tanker":
        d.rectangle([x0, y0 + h * .6, x1, y1], fill=(30, 92, 138))
        for i in range(7):
            d.arc([x0 + i * w // 7, y0 + h * .68, x0 + (i + 1) * w // 7, y0 + h * .84],
                  0, 180, fill=(170, 216, 238), width=2)
        sx, sy = x0 + w * .1, y0 + h * .52
        d.polygon([(sx, sy), (sx + w * .8, sy), (sx + w * .7, sy + h * .2),
                   (sx + w * .12, sy + h * .2)], fill=(58, 62, 72))
        d.rectangle([sx + w * .08, sy - h * .2, sx + w * .24, sy], fill=(230, 230, 224))
        for i in range(3):
            d.rectangle([sx + w * (.3 + i * .16), sy - h * .14, sx + w * (.42 + i * .16), sy],
                        fill=(150, 90, 60) if i % 2 else (90, 120, 150))
        flame(d, sx + w * .56, sy - h * .12, h * .46)
        d.ellipse([sx + w * .48, y0 + h * .06, sx + w * .72, y0 + h * .3], fill=(88, 88, 94))
    elif kind == "sarov":
        d.rectangle([x0, gy, x1, y1], fill=(96, 104, 104))
        d.rectangle([x0 + w * .18, y0 + h * .34, x0 + w * .72, gy], fill=(176, 182, 186), outline=(90, 98, 104))
        for r in range(3):
            for c in range(5):
                d.rectangle([x0 + w * (.23 + c * .09), y0 + h * (.42 + r * .14),
                             x0 + w * (.28 + c * .09), y0 + h * (.5 + r * .14)], fill=(84, 104, 124))
        d.rectangle([x0 + w * .76, y0 + h * .18, x0 + w * .84, gy], fill=(150, 150, 152))
        for i in range(3):
            d.ellipse([x0 + w * (.68 + i * .08), y0 + h * (.04 + i * .05),
                       x0 + w * (.84 + i * .08), y0 + h * (.22 + i * .05)], fill=(110, 112, 116))
        cx, cy = x0 + w * .45, y0 + h * .2
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(240, 196, 40))
        for a in (90, 210, 330):
            d.pieslice([cx - 30, cy - 30, cx + 30, cy + 30], a - 28, a + 28, fill=(240, 196, 40))
    elif kind == "press":
        d.rectangle([x0, gy, x1, y1], fill=(120, 128, 150))
        for i, c in enumerate([(206, 40, 40), (40, 70, 160)]):
            fx = x0 + w * (.2 + i * .52)
            d.line([fx, y0 + h * .1, fx, gy], fill=INK, width=3)
            d.rectangle([fx, y0 + h * .1, fx + 52, y0 + h * .1 + 30], fill=c)
            d.rectangle([fx, y0 + h * .1 + 10, fx + 52, y0 + h * .1 + 20], fill=(255, 255, 255))
        px = x0 + w * .5
        person(d, px, gy - h * .18, h * .52, (36, 44, 66))
        d.polygon([(px - 44, gy), (px + 44, gy), (px + 32, gy - h * .34), (px - 32, gy - h * .34)],
                  fill=(84, 58, 40))
        d.ellipse([px - 15, gy - h * .26, px + 15, gy - h * .26 + 30], outline=GOLD, width=3)
        d.line([px + 20, gy - h * .34, px + 34, gy - h * .52], fill=INK, width=3)
        d.ellipse([px + 28, gy - h * .58, px + 42, gy - h * .58 + 14], fill=INK)
    elif kind == "protest":
        d.rectangle([x0, gy, x1, y1], fill=(140, 96, 70))
        for i in range(4):
            bx = x0 + w * (.08 + i * .24)
            d.line([bx + 26, y0 + h * .34, bx + 26, gy], fill=INK, width=3)
            d.rectangle([bx, y0 + h * .12, bx + 54, y0 + h * .34],
                        fill=[(240, 236, 220), (250, 214, 90), (220, 80, 60), (240, 236, 220)][i],
                        outline=INK, width=2)
            d.line([bx + 8, y0 + h * .2, bx + 46, y0 + h * .2], fill=INK, width=3)
            d.line([bx + 8, y0 + h * .27, bx + 38, y0 + h * .27], fill=INK, width=3)
        for i in range(9):
            person(d, x0 + w * (.08 + i * .105), y1 - 4, h * (.34 + (i % 3) * .05), (48, 42, 52))

HEROES = [
 (1, "AFRICA · ELECTION", "Gambia votes as Barrow seeks a third term",
  "1.15M voters, marbles, 7 candidates.",
  "WHY IT MATTERS: a rare marble ballot tests a young democracy.",
  "CONFIRMED", "Reuters", "ballot"),
 (2, "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv",
  "123 drones, 25 cruise missiles; 4 killed.",
  "WHY: cities and grid targeted again.",
  "CONFIRMED", "AP", "barrage"),
 (3, "AMERICAS · JUSTICE", "Fort Hood execution set for 1pm CST",
  "Hasan; first since 1961. 2009 attack killed 13.",
  "WHY: scheduled first in 65 years.",
  "SCHEDULED", "AP", "court"),
]
SMALL = [
 (4, "MIDEAST · DEFENCE", "Houthi missile downed over Riyadh, 3rd night", "REPORTED", "Reuters", "missile"),
 (5, "MIDEAST · AVIATION", "US F-16 down near Hormuz; pilot rescued by drone boat", "CLAIM", "AP", "jet"),
 (6, "ASIA · DISASTER", "Fujian tunnel truck fire kills 26", "CONFIRMED", "Xinhua", "tunnel"),
 (7, "ASIA · SECURITY", "Reko Diq mine attack: 5 killed, ~24–30 hostages", "REPORTED", "AFP", "mine"),
 (8, "MARKETS · CRYPTO", "Bitcoin below $50k on quantum and AI fears", "REPORTED", "Bloomberg", "bitcoin"),
 (9, "EUROPE · ENERGY", "Ukraine faces all-day power cuts after grid strikes", "CONFIRMED", "Reuters", "power"),
 (10, "MIDEAST · DIPLOMACY", "Doha Forum opens amid Iran–US stalemate", "REPORTED", "Al Jazeera", "forum"),
 (11, "MIDEAST · SHIPPING", "Tankers hit, on fire off Fujairah near Hormuz", "REPORTED", "Reuters", "tanker"),
 (12, "EUROPE · INCIDENT", "Sarov explosion kills 5; radiation normal", "REPORTED", "TASS", "sarov"),
 (13, "AMERICAS · POLITICS", "Waltz named White House press secretary", "REPORTED", "AP", "press"),
 (14, "MIDEAST · POLITICS", "Hezbollah's Qassem launches protest campaign", "REPORTED", "AFP", "protest"),
]
ALSO = [
 (15, "Artex hack claim; China denies", "CLAIM", "Reuters"),
 (16, "Farasan pier hit, limited damage", "REPORTED", "SPA"),
 (17, "Kaniv dam hit claim; traffic closed", "CLAIM", "Ukrinform"),
 (18, "Marble voting: how Gambia casts ballots", "CONFIRMED", "BBC"),
 (19, "Seven candidates challenge Barrow", "CONFIRMED", "AFP"),
 (20, "1.15M Gambian voters eligible", "CONFIRMED", "Reuters"),
 (21, "25 cruise missiles in Kyiv wave", "CONFIRMED", "AP"),
 (22, "123 drones launched overnight", "CONFIRMED", "Reuters"),
 (23, "2009 Fort Hood attack killed 13", "CONFIRMED", "AP"),
 (24, "First since 1961 — scheduled, 1pm CST", "SCHEDULED", "AP"),
 (25, "Hormuz cause disputed: rival claims", "CLAIM", "AP"),
 (26, "Pilot ejected; drone-boat rescue", "REPORTED", "Reuters"),
 (27, "Reko Diq: 950+ people secured", "REPORTED", "AFP"),
 (28, "Hostages include foreigners", "REPORTED", "AFP"),
 (29, "Bitcoin intraday about $41–45k", "REPORTED", "Bloomberg"),
 (30, "Quantum, AI fears hit crypto", "REPORTED", "Bloomberg"),
 (31, "Grid strikes deepen Ukraine cuts", "CONFIRMED", "Reuters"),
 (32, "Araghchi at Doha amid stalemate", "REPORTED", "Al Jazeera"),
 (33, "Fujairah tanker fires reported", "REPORTED", "Reuters"),
 (34, "Sarov radiation readings normal", "REPORTED", "TASS"),
 (35, "Riyadh interceptions, third night", "REPORTED", "SPA"),
 (36, "Waltz takes press-secretary role", "REPORTED", "AP"),
]
KPIS = [("1.15M", "Gambia voters"), ("4", "killed, Kyiv/Kaniv"),
        ("123", "drones overnight"), ("26", "dead, Fujian fire"),
        ("5 + ~30", "Reko Diq killed/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]
PINS = {1: (.45, .56), 2: (.53, .25), 3: (.14, .44), 4: (.62, .52), 5: (.77, .38),
        6: (.87, .42), 7: (.7, .3), 8: (.27, .68), 9: (.48, .35), 10: (.68, .58),
        11: (.74, .49), 12: (.63, .17), 13: (.22, .31), 14: (.56, .45)}

def scene_clip(img, box, kind):
    x0, y0, x1, y1 = [int(v) for v in box]
    tmp = Image.new("RGB", (x1 - x0, y1 - y0), CREAM)
    scene(ImageDraw.Draw(tmp), [0, 0, x1 - x0, y1 - y0], kind)
    img.paste(tmp, (x0, y0))

def card(d, box, fill=PAPER):
    d.rounded_rectangle(box, 8, fill=fill, outline=LINE, width=1)

def draw_map(d, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    card(d, box, (222, 234, 238))
    text(d, (x0 + 10, y0 + 6), "WHERE IT HAPPENED · pins = story numbers",
         font(SANSB, 11), NAVY)
    land = (168, 190, 160); land2 = (196, 204, 170)
    def poly(pts, col):
        d.polygon([(x0 + px * w, y0 + 24 + py * (h - 30)) for px, py in pts], fill=col)
    poly([(.03,.3),(.14,.14),(.26,.16),(.3,.3),(.24,.44),(.17,.5),(.12,.42),(.05,.42)], land)
    poly([(.17,.52),(.26,.52),(.28,.68),(.22,.92),(.17,.8),(.15,.62)], land2)
    poly([(.44,.2),(.54,.14),(.58,.26),(.52,.34),(.45,.32)], land2)
    poly([(.44,.38),(.56,.36),(.6,.52),(.54,.78),(.47,.72),(.43,.52)], land)
    poly([(.56,.14),(.78,.1),(.9,.2),(.86,.36),(.74,.4),(.66,.52),(.6,.36),(.55,.26)], land)
    poly([(.78,.66),(.9,.64),(.92,.8),(.8,.82)], land2)
    for n, (px, py) in PINS.items():
        cx, cy = x0 + px * w, y0 + 24 + py * (h - 30)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED, outline=(255,255,255), width=2)
        text(d, (cx, cy + 1), str(n), font(SANSB, 10 if n < 10 else 8), (255,255,255), "mm")

def main():
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    # masthead (dark, asymmetric: title left, giant date right)
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.rectangle([0, 88, W, 92], fill=GOLD)
    text(d, (16, 10), "THE WORLD TODAY", font(SERIF, 34), (255, 248, 230))
    text(d, (18, 52), "Global edition · verified wires · status on every story",
         font(SANS, 13), (196, 208, 226))
    text(d, (1008, 12), "Saturday", font(SERIF, 30), GOLD, "ra")
    text(d, (1008, 44), "5 December 2026", font(SERIF, 34), (255, 248, 230), "ra")
    # ticker
    d.rectangle([0, 92, W, 118], fill=RED)
    text(d, (14, 97), "LIVE", font(SANSB, 14), (255, 255, 255))
    text(d, (62, 98), "GAMBIA VOTES  •  KYIV BARRAGE: 4 KILLED  •  FORT HOOD 1PM CST SCHEDULED  •  "
         "BITCOIN BELOW $50K  •  REKO DIQ HOSTAGES", font(SANSB, 13), (255, 238, 220))
    # hero 1 wide
    card(d, [12, 126, 668, 344])
    scene_clip(img, [18, 132, 318, 338], HEROES[0][7]); numchip(d, 26, 140, 1)
    n, kick, title, sub, why, st, src, _ = HEROES[0]
    text(d, (330, 136), kick, font(SANSB, 12), TEAL)
    y = block(d, 330, 154, title, font(SERIF, 29), 326, lh=33, maxlines=3)
    y = block(d, 330, y + 4, sub, font(SANS, 16), 326, MUT, lh=20)
    d.rounded_rectangle([330, 272, 656, 306], 6, fill=(238, 244, 240))
    block(d, 338, 277, why, font(SANSB, 13), 312, TEAL, lh=16, maxlines=2)
    text(d, (330, 316), src, font(SANSB, 12), MUT); pill(d, 656, 314, st)
    # heroes 2-3
    for i, hero in enumerate(HEROES[1:]):
        x0 = 12 + i * 334; x1 = x0 + 326
        card(d, [x0, 352, x1, 536])
        scene_clip(img, [x0 + 6, 358, x1 - 6, 434], hero[7]); numchip(d, x0 + 12, 364, hero[0])
        text(d, (x0 + 10, 438), hero[1], font(SANSB, 11), TEAL)
        y = block(d, x0 + 10, 452, hero[2], font(SERIF, 18), 306, lh=21, maxlines=2)
        block(d, x0 + 10, y + 1, hero[3], font(SANS, 12), 306, MUT, lh=14, maxlines=1)
        block(d, x0 + 10, 514, hero[4], font(SANSB, 10.5), 216, TEAL, lh=12, maxlines=1)
        text(d, (x1 - 10, 438), hero[6], font(SANSB, 10), MUT, "ra")
        pill(d, x1 - 8, 512, hero[5])
    # small pictured cards 4-14, 3 cols x 4 rows, last slot = explainer
    for i, s in enumerate(SMALL):
        col, row = i % 3, i // 3
        x0 = 12 + col * 221; y0 = 544 + row * 108; x1, y1 = x0 + 214, y0 + 102
        card(d, [x0, y0, x1, y1])
        scene_clip(img, [x0 + 5, y0 + 5, x1 - 5, y0 + 44], s[5])
        numchip(d, x0 + 8, y0 + 8, s[0], r=11)
        text(d, (x0 + 8, y0 + 47), s[1], font(SANSB, 9.5), TEAL)
        block(d, x0 + 8, y0 + 59, s[2], font(SANSB, 11.5), 198, lh=13, maxlines=2)
        text(d, (x0 + 8, y1 - 15), s[4], font(SANS, 10), MUT)
        pill(d, x1 - 7, y1 - 17, s[3])
    x0, y0 = 12 + 2 * 221, 544 + 3 * 108
    card(d, [x0, y0, x0 + 214, y0 + 102], NAVY)
    text(d, (x0 + 10, y0 + 8), "HOW TO READ THIS PAGE", font(SANSB, 12), GOLD)
    block(d, x0 + 10, y0 + 28, "Numbers match map pins. Pills show status: confirmed, "
          "reported, or claim. Sources sit beside every story.",
          font(SANS, 12), 194, (240, 238, 228), lh=15)
    # right rail: KPI stack
    card(d, [676, 126, 1012, 300], (255, 252, 242))
    text(d, (688, 132), "THE DAY IN NUMBERS", font(SANSB, 13), RED)
    yy = 154
    for val, lab in KPIS:
        text(d, (688, yy), val, font(SERIF, 19), NAVY)
        text(d, (792, yy + 4), lab, font(SANS, 12.5), MUT)
        yy += 20
    draw_map(d, [676, 308, 1012, 478])
    # ALSO panel (dark)
    d.rounded_rectangle([676, 486, 1012, 884], 8, fill=(30, 40, 58))
    text(d, (688, 493), "ALSO TODAY · 15–36", font(SANSB, 14), GOLD)
    yy = 516
    for n, title, st, src in ALSO:
        text(d, (688, yy), str(n), font(SANSB, 11), GOLD)
        text(d, (714, yy), title, font(SANS, 11.5), (242, 240, 232))
        text(d, (1002, yy), src, font(SANS, 9.5), (170, 184, 204), "ra")
        yy += 16.5
    # date check
    card(d, [676, 892, 1012, 976], (250, 240, 214))
    text(d, (688, 898), "DATE CHECK", font(SANSB, 13), RED)
    block(d, 688, 917, "Bolton 6 months, US jobs −6,000 and Tunisia 23 dead are "
          "4 Dec finals — left out of the leads.", font(SANS, 12), 312, INK, lh=15)
    block(d, 688, 949, "Hormuz cause + Kaniv dam: CLAIM only.",
          font(SANSB, 12), 312, RED, lh=15)
    # footer legend
    d.rectangle([0, 984, W, H], fill=NAVY)
    text(d, (14, 996), "LEGEND", font(SANSB, 12), GOLD)
    xx = 84
    for lab in ("CONFIRMED", "REPORTED", "CLAIM", "SCHEDULED"):
        wdt = tw(d, lab, font(SANSB, 10)) + 14
        pill(d, xx + wdt, 994, lab); xx += wdt + 12
    text(d, (1010, 998), "Pins match story numbers · 36 stories · 14 pictured",
         font(SANS, 12), (220, 228, 240), "ra")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out); print("wrote", out, img.size)

if __name__ == "__main__":
    main()
