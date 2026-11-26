#!/usr/bin/env python3
"""Render the Nov 25 2026 front page (1024x1024) from stories.json.
Second-generation layout vs the Nov 24 edition: far fewer, larger type —
lead headlines 29px (was 24), medium headlines 18px (was 14), briefs
13-14px (was 11), date 64px. Original flat drawings; no external
images; deterministic output (no clock, no randomness)."""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "stories.json"), encoding="utf-8"))

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (164, 31, 31)
DARKRED = (122, 20, 20)
NAVY = (27, 42, 74)
GREY = (90, 86, 78)

def find_font(names):
    for n in names:
        if os.path.exists(n):
            return n
    raise SystemExit("no font found: %s" % names)

SERIF_B = find_font(["/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"])
SERIF_I = find_font(["/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"])
SANS_B = find_font(["/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])
SANS = find_font(["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])

_cache = {}
def F(path, size):
    k = (path, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(path, size)
    return _cache[k]

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def para(d, x, y, text, font, maxw, fill=INK, lh=None, max_lines=None):
    if lh is None:
        lh = int(font.size * 1.22)
    lines = wrap(d, text, font, maxw)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while d.textlength(last + "...", font=font) > maxw and len(last) > 8:
            last = last[:-1]
        lines[-1] = last + "..."
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

def one_line(d, text, font, maxw):
    if d.textlength(text, font=font) <= maxw:
        return text
    t = text
    while d.textlength(t + "...", font=font) > maxw and len(t) > 8:
        t = t[:-1]
    return t + "..."

REGION_COLOR = {r[0]: r[2] for r in DATA["edition"]["regions"]}
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------- flat illustrations ----------------
def sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)

def ship(d, x, y, w, h):
    sky(d, x, y, w, h, (196, 214, 226), (120, 160, 190))
    sea = y + h - 26
    d.rectangle([x, sea, x + w, y + h], fill=(38, 84, 124))
    for i in range(5):
        wy = sea + 5 + i * 5
        d.line([(x + 8 + (i % 2) * 22, wy), (x + 60 + (i % 2) * 22, wy)], fill=(120, 180, 215), width=2)
        d.line([(x + w - 90 + (i % 2) * 18, wy), (x + w - 30 + (i % 2) * 18, wy)], fill=(120, 180, 215), width=2)
    hx = x + w // 2 - 105
    d.polygon([(hx, sea + 2), (hx + 210, sea + 2), (hx + 192, sea + 16), (hx + 18, sea + 16)], fill=(30, 30, 34))
    cols = [(198, 60, 44), (44, 92, 164), (52, 140, 74), (222, 164, 40), (198, 60, 44), (44, 92, 164)]
    for i, c in enumerate(cols):
        cx = hx + 22 + i * 28
        d.rectangle([cx, sea - 16, cx + 25, sea + 1], fill=c)
        d.rectangle([cx, sea - 30, cx + 25, sea - 17], fill=c)
    d.rectangle([hx + 196, sea - 40, hx + 210, sea + 1], fill=(235, 232, 224))
    d.rectangle([hx + 199, sea - 36, hx + 207, sea - 30], fill=(40, 90, 140))
    ex, ey = hx + 60, sea - 44
    for r, col in [(13, (255, 140, 30)), (8, (255, 200, 60)), (4, (255, 255, 220))]:
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    d.ellipse([ex + 16, ey - 16, ex + 34, ey - 4], fill=(110, 110, 110))
    d.ellipse([ex + 26, ey - 24, ex + 42, ey - 12], fill=(140, 140, 140))

def chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 33, 61))
    for gy in range(y + 12, y + h, 20):
        d.line([(x + 4, gy), (x + w - 4, gy)], fill=(48, 66, 102))
    pts = [(x + 10, y + 26), (x + 60, y + 40), (x + 110, y + 62), (x + 160, y + h - 14),
           (x + 210, y + h - 22), (x + 260, y + 44), (x + w - 12, y + 30)]
    d.line(pts, fill=(239, 68, 68), width=3)
    d.line(pts[3:], fill=(74, 222, 128), width=3)
    for i, (px, py) in enumerate(pts):
        if i in (3, 6):
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 255, 255))
    d.polygon([(x + 148, y + h - 26), (x + 160, y + h - 10), (x + 172, y + h - 26)], fill=(239, 68, 68))

def blast(d, x, y, w, h):
    sky(d, x, y, w, h, (214, 202, 182), (168, 158, 142))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(74, 70, 64))
    tx, ty = x + 30, y + h - 40
    d.rounded_rectangle([tx, ty, tx + 96, ty + 18], radius=8, fill=(206, 200, 188), outline=(120, 116, 108))
    d.polygon([(tx + 96, ty + 4), (tx + 116, ty + 10), (tx + 116, ty + 18), (tx + 96, ty + 18)], fill=(66, 66, 72))
    d.rectangle([tx + 100, ty + 6, tx + 110, ty + 12], fill=(170, 210, 235))
    d.ellipse([tx + 14, ty + 14, tx + 28, ty + 28], fill=(15, 15, 15))
    d.ellipse([tx + 84, ty + 14, tx + 98, ty + 28], fill=(15, 15, 15))
    cx, cy = x + w - 66, y + 24
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([(cx + 9 * math.cos(a), cy + 9 * math.sin(a)),
                (cx + 24 * math.cos(a), cy + 24 * math.sin(a))], fill=(255, 140, 30), width=4)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 200, 60))
    d.ellipse([cx - 20, cy + 14, cx + 26, cy + 34], fill=(120, 116, 108))
    d.ellipse([cx - 8, cy + 26, cx + 34, cy + 44], fill=(150, 146, 138))

def refinery(d, x, y, w, h):
    sky(d, x, y, w, h, (240, 200, 140), (214, 150, 96))
    base = y + h
    for i, (tx, tw, th) in enumerate([(8, 30, 30), (44, 24, 38), (74, 30, 26)]):
        d.rectangle([x + tx, base - th, x + tx + tw, base], fill=(226, 222, 214), outline=(150, 146, 138))
        d.line([(x + tx, base - th + 8), (x + tx + tw, base - th + 8)], fill=(198, 60, 44), width=2)
    sx = x + w - 34
    d.rectangle([sx, base - 42, sx + 8, base], fill=(120, 116, 110))
    d.polygon([(sx + 1, base - 56), (sx + 7, base - 56), (sx + 4, base - 42)], fill=(255, 160, 40))
    d.ellipse([sx + 2, base - 52, sx + 6, base - 46], fill=(255, 230, 150))
    d.line([(x + 4, base - 4), (x + w - 4, base - 4)], fill=(90, 86, 80), width=2)

def smoke(d, x, y, w, h):
    sky(d, x, y, w, h, (226, 214, 186), (190, 170, 140))
    for bx, bw, bh in [(6, 34, 20), (46, 30, 28), (82, 36, 17), (124, 30, 23)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(107, 90, 74))
        for wy in range(y + h - bh + 3, y + h - 3, 7):
            d.rectangle([x + bx + 4, wy, x + bx + 9, wy + 3], fill=(60, 50, 40))
    cx = x + w // 2 + 22
    d.ellipse([cx - 13, y + 1, cx + 6, y + 16], fill=(120, 118, 112))
    d.ellipse([cx - 5, y + 10, cx + 14, y + 25], fill=(150, 148, 142))
    d.ellipse([cx - 2, y + 20, cx + 13, y + 33], fill=(255, 122, 26))

def flats(d, x, y, w, h):
    sky(d, x, y, w, h, (60, 70, 92), (140, 130, 120))
    d.rectangle([x + 14, y + 4, x + w - 14, y + h], fill=(122, 106, 88))
    for r in range(2):
        for c in range(6):
            wx, wy = x + 22 + c * 25, y + 9 + r * 12
            col = (40, 34, 28) if (r * 6 + c) in (2, 9) else (255, 209, 102)
            d.rectangle([wx, wy, wx + 13, wy + 7], fill=col)
    d.ellipse([x + w - 36, y + 10, x + w - 18, y + 26], fill=(255, 122, 26))
    d.ellipse([x + w - 42, y + 2, x + w - 24, y + 16], fill=(110, 108, 102))

def tariff(d, x, y, w, h):
    sky(d, x, y, w, h, (206, 220, 232), (170, 188, 204))
    base = y + h
    d.line([(x + 6, base - 34), (x + w - 30, base - 34)], fill=(90, 96, 104), width=3)
    d.line([(x + 20, base - 34), (x + 20, base)], fill=(90, 96, 104), width=3)
    d.line([(x + w - 44, base - 34), (x + w - 44, base)], fill=(90, 96, 104), width=3)
    d.line([(x + w - 30, base - 34), (x + w - 62, base - 20)], fill=(90, 96, 104), width=2)
    cols = [(198, 60, 44), (44, 92, 164), (52, 140, 74)]
    for i, c in enumerate(cols):
        d.rectangle([x + 26 + i * 30, base - 14, x + 52 + i * 30, base - 2], fill=c)
    d.rectangle([x + w - 66, base - 20, x + w - 40, base - 8], fill=(222, 164, 40))
    d.text((x + w - 30, y + 2), "%", font=F(SANS_B, 20), fill=(164, 31, 31))

def treaty(d, x, y, w, h):
    sky(d, x, y, w, h, (214, 228, 238), (188, 208, 220))
    base = y + h
    d.rectangle([x + 26, y + 6, x + 29, base], fill=(110, 100, 84))
    d.rectangle([x + 29, y + 6, x + 71, y + 26], fill=(0, 44, 110))
    d.ellipse([x + 36, y + 10, x + 44, y + 18], fill=(255, 205, 0))
    for sx, sy in [(54, 10), (62, 14), (52, 19), (62, 21)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    d.rectangle([x + w - 70, y + 6, x + w - 67, base], fill=(110, 100, 84))
    d.rectangle([x + w - 67, y + 6, x + w - 29, y + 26], fill=(0, 110, 62))
    d.polygon([(x + w - 58, y + 9), (x + w - 52, y + 21), (x + w - 46, y + 9)], fill=(255, 213, 0))
    d.ellipse([x + w // 2 - 9, base - 20, x + w // 2 + 9, base - 6], fill=(250, 244, 224), outline=(150, 130, 95), width=2)
    d.line([(x + w // 2 - 20, base - 12), (x + w // 2 - 9, base - 12)], fill=(150, 130, 95), width=3)
    d.line([(x + w // 2 + 9, base - 12), (x + w // 2 + 20, base - 12)], fill=(150, 130, 95), width=3)

def football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 50))
    d.line([(x, y + h // 2), (x + w, y + h // 2)], fill=(255, 255, 255), width=2)
    d.ellipse([x + w // 2 - 10, y + h // 2 - 10, x + w // 2 + 10, y + h // 2 + 10], outline=(255, 255, 255), width=2)
    d.rectangle([x + 6, y + 4, x + 28, y + h - 4], outline=(255, 255, 255), width=2)
    bx, by = x + w - 28, y + h // 2
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(255, 255, 255), outline=(20, 20, 20))
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(20, 20, 20))

def drone(d, x, y, w, h):
    sky(d, x, y, w, h, (120, 132, 150), (168, 158, 140))
    base = y + h
    for bx, bw, bh in [(4, 30, 12), (40, 26, 16), (72, 34, 10), (112, 28, 14), (146, 24, 11)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(96, 84, 70))
    cx, cy = x + w // 2, y + 12
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(30, 30, 34))
    for dx in (-20, 20):
        d.line([(cx + dx - 7, cy - 6), (cx + dx + 7, cy - 6)], fill=(30, 30, 34), width=2)
        d.line([(cx, cy), (cx + dx, cy - 5)], fill=(30, 30, 34), width=2)
    d.line([(cx, cy + 3), (cx + 8, base - 18)], fill=(255, 140, 30), width=1)
    d.ellipse([cx + 5, base - 22, cx + 13, base - 14], fill=(255, 170, 50))

def factory(d, x, y, w, h):
    sky(d, x, y, w, h, (232, 226, 208), (206, 196, 172))
    base = y + h
    d.rectangle([x + 6, base - 26, x + w - 6, base], fill=(176, 148, 116))
    for wx in range(x + 12, x + w - 14, 16):
        d.rectangle([wx, base - 22, wx + 10, base - 14], fill=(250, 244, 224))
    mx, my = x + w // 2, base - 8
    d.rectangle([mx - 16, my - 8, mx + 16, my], fill=(60, 60, 66))
    d.rectangle([mx - 3, my - 16, mx + 3, my - 8], fill=(60, 60, 66))
    d.line([(mx, my - 16), (mx + 10, my - 6)], fill=(60, 60, 66), width=2)
    d.polygon([(mx - 26, base), (mx - 8, base), (mx - 17, base - 10)], fill=(198, 60, 44))
    d.polygon([(mx + 8, base), (mx + 26, base), (mx + 17, base - 10)], fill=(44, 92, 164))

ART = {"ship": ship, "chart": chart, "blast": blast, "refinery": refinery,
       "smoke": smoke, "flats": flats, "tariff": tariff, "treaty": treaty,
       "football": football, "drone": drone, "factory": factory}

# ---------------- simplified world map ----------------
CONTINENTS = [
    [(-168,66),(-140,70),(-125,72),(-110,73),(-95,80),(-85,70),(-75,72),(-60,60),(-55,47),(-70,42),(-75,35),(-80,25),(-85,20),(-90,15),(-95,18),(-105,20),(-115,28),(-125,40),(-125,48),(-140,60),(-155,58),(-165,60)],
    [(-80,10),(-75,5),(-60,0),(-50,-5),(-35,-8),(-40,-20),(-48,-28),(-55,-35),(-65,-40),(-70,-50),(-73,-53),(-70,-40),(-70,-20),(-80,-5),(-80,5)],
    [(-10,36),(0,36),(10,38),(20,40),(28,36),(30,42),(28,45),(20,45),(12,44),(5,43),(-2,43),(-9,43),(-9,48),(-5,50),(0,51),(5,53),(8,57),(10,59),(18,56),(21,55),(24,58),(28,60),(30,62),(25,65),(20,70),(15,70),(10,68),(5,60),(0,58),(-5,55),(-10,50),(-10,43)],
    [(-17,15),(-15,25),(-10,30),(-5,35),(10,37),(20,32),(30,31),(35,28),(40,20),(43,12),(48,11),(51,10),(45,0),(40,-10),(35,-20),(32,-28),(25,-33),(18,-35),(15,-27),(12,-18),(10,-5),(8,4),(0,5),(-8,5),(-13,8),(-17,12)],
    [(30,42),(35,36),(40,38),(45,40),(50,38),(55,40),(60,25),(62,25),(58,22),(55,17),(50,25),(48,30),(55,30),(58,25),(60,20),(65,25),(70,20),(75,10),(78,8),(80,15),(85,20),(90,22),(92,18),(95,15),(100,8),(103,2),(105,10),(108,15),(110,20),(115,25),(120,30),(122,38),(127,40),(130,42),(135,45),(140,50),(142,55),(140,60),(135,65),(130,70),(120,72),(110,73),(100,75),(90,75),(80,72),(70,70),(60,68),(50,68),(40,65),(35,60),(30,55),(30,48),(30,45)],
    [(113,-22),(114,-30),(115,-35),(120,-34),(125,-32),(130,-32),(135,-35),(140,-38),(145,-38),(150,-37),(153,-32),(150,-25),(146,-19),(142,-15),(142,-11),(137,-12),(135,-15),(130,-12),(126,-14),(122,-17),(118,-20),(113,-22)],
]

# ---------------- layout ----------------
def tag_chip(d, x, y, tag):
    colors = {"CONFIRMED": (46, 107, 52), "OFFICIAL": (164, 132, 20),
              "CLAIM": (164, 31, 31), "REPORTED": (31, 78, 121)}
    f = F(SANS_B, 11)
    tw = d.textlength(tag, font=f) + 12
    d.rounded_rectangle([x, y, x + tw, y + 16], radius=2, outline=colors[tag], width=1)
    d.text((x + 6, y + 2), tag, font=f, fill=colors[tag])
    return tw

def num_badge(d, x, y, n, color, r=10, fsize=12):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=color)
    t = str(n)
    f = F(SANS_B, fsize)
    d.text((x + r - d.textlength(t, font=f) / 2, y + r - fsize / 2 - 1), t, font=f, fill=(255, 255, 255))

def draw_masthead(d, ed):
    f_small = F(SANS_B, 15)
    d.text((10, 6), ed["masthead_left"], font=f_small, fill=RED)
    r = ed["masthead_right"]
    d.text((W - 10 - d.textlength(r, font=f_small), 6), r, font=f_small, fill=INK)
    d.line([(10, 30), (W - 10, 30)], fill=INK, width=2)
    f_date = F(SERIF_B, 64)
    t = ed["date_label"]
    d.text(((W - d.textlength(t, font=f_date)) / 2, 36), t, font=f_date, fill=INK)
    f_sub = F(SERIF_I, 21)
    s = ed["subhead"]
    d.text(((W - d.textlength(s, font=f_sub)) / 2, 110), s, font=f_sub, fill=DARKRED)
    d.line([(10, 140), (W - 10, 140)], fill=INK, width=1)

def draw_stats(d, ed):
    stats = ed["stats"]
    cw = (W - 20) // len(stats)
    f_n = F(SERIF_B, 34)
    f_l = F(SANS_B, 11)
    for i, (num, lab) in enumerate(stats):
        x0 = 10 + i * cw
        d.text((x0 + (cw - d.textlength(num, font=f_n)) / 2, 148), num, font=f_n, fill=INK)
        for j, ln in enumerate(wrap(d, lab, f_l, cw - 6)):
            d.text((x0 + (cw - d.textlength(ln, font=f_l)) / 2, 190 + j * 13), ln, font=f_l, fill=GREY)
        if i:
            d.line([(x0, 150), (x0, 196)], fill=(200, 192, 172), width=1)
    d.line([(10, 218), (W - 10, 218)], fill=INK, width=1)

def draw_regions(d, ed):
    y = 224
    x = 10
    avail = W - 20
    total = sum(n for _, n, _ in ed["regions"])
    f = F(SANS_B, 14)
    # every label gets at least its text width; the rest is split by count
    mins = [d.textlength("%s %d" % (name, n), font=f) + 14 for name, n, _ in ed["regions"]]
    rest = avail - sum(mins)
    widths = []
    for i, (name, n, col) in enumerate(ed["regions"]):
        if i == len(ed["regions"]) - 1:
            wseg = avail - sum(widths)
        else:
            wseg = int(mins[i] + rest * n / total)
        widths.append(wseg)
    for (name, n, col), wseg in zip(ed["regions"], widths):
        d.rectangle([x, y, x + wseg - 1, y + 22], fill=hex2rgb(col))
        t = "%s %d" % (name, n)
        if d.textlength(t, font=f) > wseg - 6:
            t = name
        d.text((x + (wseg - d.textlength(t, font=f)) / 2, y + 3), t, font=f, fill=(255, 255, 255))
        x += wseg
    d.line([(10, 252), (W - 10, 252)], fill=INK, width=1)

def draw_timeline(d, ed):
    y = 258
    d.rectangle([10, y, 118, y + 20], fill=RED)
    d.text((15, y + 3), "THE DAY IN UTC", font=F(SANS_B, 12), fill=(255, 255, 255))
    f_t = F(SANS_B, 13)
    f_x = F(SANS, 13)
    x = 138
    for t, txt in ed["timeline"]:
        tw = d.textlength(t, font=f_t)
        d.text((x, y + 3), t, font=f_t, fill=RED)
        x += tw + 5
        xw = d.textlength(txt, font=f_x)
        d.text((x, y + 3), txt, font=f_x, fill=INK)
        x += xw + 16
        d.line([(x - 9, y + 4), (x - 9, y + 16)], fill=(200, 192, 172), width=1)
    d.line([(10, 284), (W - 10, 284)], fill=INK, width=1)

def draw_leads(d):
    y0, ah = 292, 92
    cols = [(10, 330), (347, 330), (684, 330)]
    for (x, w), lead in zip(cols, DATA["leads"]):
        ART[lead["art"]](d, x, y0, w, ah)
        d.rectangle([x, y0, x + 118, y0 + 20], fill=RED)
        d.text((x + 5, y0 + 3), lead["kicker"], font=F(SANS_B, 12), fill=(255, 255, 255))
        ly = y0 + ah + 7
        col = hex2rgb(REGION_COLOR[lead["region"]])
        num_badge(d, x, ly, lead["n"], col, r=10, fsize=12)
        d.text((x + 25, ly + 3), lead["place"], font=F(SANS_B, 13), fill=col)
        tag_chip(d, x + w - 84, ly + 2, lead["tag"])
        hy = ly + 26
        hy = para(d, x, hy, lead["headline"], F(SERIF_B, 29), w, lh=31, max_lines=2)
        para(d, x, hy + 3, lead["brief"], F(SANS, 15), w, lh=18, max_lines=2)
    d.line([(10, 524), (W - 10, 524)], fill=INK, width=1)

def draw_mediums(d):
    items = DATA["medium"]
    for ri, y0 in enumerate((532, 658)):
        for ci in range(4):
            it = items[ri * 4 + ci]
            x = 10 + ci * 252
            w = 244
            ART[it["art"]](d, x, y0, w, 38)
            ly = y0 + 42
            col = hex2rgb(REGION_COLOR[it["region"]])
            num_badge(d, x, ly, it["n"], col, r=8, fsize=10)
            d.text((x + 20, ly + 1), it["place"], font=F(SANS_B, 12), fill=col)
            tag_chip(d, x + w - 82, ly, it["tag"])
            hy = ly + 21
            hy = para(d, x, hy, it["headline"], F(SANS_B, 18), w, lh=21, max_lines=2)
            d.text((x, hy + 2), one_line(d, it["brief"], F(SANS, 13), w), font=F(SANS, 13), fill=INK)
    d.line([(10, 782), (W - 10, 782)], fill=INK, width=1)

def draw_map(d, ed):
    x0, y0, mw, mh = 10, 814, 250, 136
    d.rectangle([x0, y0, x0 + mw, y0 + mh], fill=(215, 229, 234))
    def proj(lon, lat):
        px = x0 + (lon + 170) / 360.0 * mw
        py = y0 + (75 - lat) / 130.0 * mh
        return px, py
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(234, 223, 198), outline=(180, 168, 140))
    f_n = F(SANS_B, 9)
    for n, lat, lon in DATA["pins"]:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(164, 31, 31), outline=(255, 255, 255), width=1)
        t = str(n)
        d.text((px - d.textlength(t, font=f_n) / 2, py - 6), t, font=f_n, fill=(255, 255, 255))

def draw_bottom(d, ed):
    d.text((10, 788), "WHERE IT HAPPENED", font=F(SANS_B, 14), fill=RED)
    x0 = 276
    d.text((x0, 788), "ALSO ON WEDNESDAY 25 NOVEMBER 2026", font=F(SANS_B, 14), fill=RED)
    d.line([(x0, 808), (W - 10, 808)], fill=(200, 192, 172), width=1)
    draw_map(d, ed)
    cols = [(x0, 362), (x0 + 372, 352)]
    f_n = F(SANS_B, 11)
    f_b = F(SANS_B, 13)
    f_t = F(SANS, 13)
    for ci, (cx, cw) in enumerate(cols):
        for ri in range(8):
            b = DATA["briefs"][ci * 8 + ri]
            n, place, text = b
            y = 814 + ri * 17
            num_badge(d, cx, y, n, NAVY, r=7, fsize=9)
            tx = cx + 18
            head = place + ": "
            hw = d.textlength(head, font=f_b)
            d.text((tx, y + 1), head, font=f_b, fill=INK)
            d.text((tx + hw, y + 1), one_line(d, text, f_t, cw - 18 - hw), font=f_t, fill=INK)

def draw_datecheck(d, ed):
    y0 = 956
    d.rectangle([10, y0, W - 10, y0 + 34], outline=RED, width=2)
    f_l = F(SANS_B, 12)
    d.text((16, y0 + 4), "DATE CHECK", font=f_l, fill=RED)
    lw = d.textlength("DATE CHECK", font=f_l) + 12
    f_t = F(SANS, 12)
    lines = wrap(d, ed["date_check"], f_t, W - 20 - lw - 10)
    yy = y0 + 4
    for ln in lines[:2]:
        d.text((16 + lw, yy), ln, font=f_t, fill=INK)
        yy += 14

def draw_footer(d, ed):
    f = F(SANS, 11)
    d.text((10, 1000), ed["legend"], font=f, fill=GREY)
    s = ed["sources"]
    d.text((W - 10 - d.textlength(s, font=f), 1000), s, font=f, fill=GREY)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    ed = DATA["edition"]
    draw_masthead(d, ed)
    draw_stats(d, ed)
    draw_regions(d, ed)
    draw_timeline(d, ed)
    draw_leads(d)
    draw_mediums(d)
    draw_bottom(d, ed)
    draw_datecheck(d, ed)
    draw_footer(d, ed)
    out = os.path.join(HERE, "news.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
