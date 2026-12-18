#!/usr/bin/env python3
"""Render the four judge screenshots for THE DUNE POST.

One rule readable in two seconds, WRONGFOOT-style: GUARDS HUNT YOUR
FOOTPRINTS, NOT YOU. WIND ERASES THEM. Everything else is VM64 grammar
drawn in-scene, not annotated: one hero cone hunting the belief ghost,
a gust band erasing prints, tent-flap peek, three priced signs, near
miss recovery band, giant scale strip. No wall of timers.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 640
FD = "/usr/share/fonts/truetype/dejavu/"
def F(sz, bold=True):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)

INK = (38, 32, 54); CREAM = (255, 246, 224); GOLD = (255, 197, 61)
RED = (200, 34, 42); INDIGO = (43, 42, 85); TEAL = (14, 124, 134)
SAND = (242, 216, 167); SAND_D = (226, 196, 143); SKIN = (244, 194, 150)
LEAF = (46, 125, 79)

def rr(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def text(d, xy, s, font, fill=CREAM, anchor="la", stroke=0):
    d.text(xy, s, font=font, fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=INK)

def chip(d, cx, cy, s, fill=(255, 252, 240), fg=INK, sz=17):
    f = F(sz); w = d.textlength(s, font=f) + 28
    rr(d, [cx - w / 2, cy - sz * 0.9, cx + w / 2, cy + sz * 0.9], 15, fill, INK, 2)
    text(d, (cx, cy), s, f, fg, "mm")
    return w

def sky_and_sand(d, rng):
    for y in range(54, 300):  # dawn sky, indigo to amber
        t = (y - 54) / 246
        d.line([(0, y), (W, y)], fill=(int(88 + 160 * t), int(80 + 120 * t), int(140 - 40 * t)))
    d.ellipse([770, 78, 890, 198], fill=(255, 226, 150))     # low sun
    d.ellipse([790, 98, 870, 178], fill=(255, 244, 200))
    for i in range(46):                                      # fading stars
        x, y = rng.uniform(0, W), rng.uniform(60, 170)
        d.ellipse([x, y, x + 3, y + 3], fill=(255, 250, 225))
    # distant dune ridges
    d.polygon([(0, 300), (240, 238), (520, 292), (760, 244), (1024, 296), (1024, 330), (0, 330)],
              fill=(214, 172, 112))
    d.rectangle([0, 300, W, 566], fill=SAND)                  # empty sand floor
    for cx, cy, rx in [(180, 560, 360), (720, 596, 440), (500, 330, 320)]:
        d.ellipse([cx - rx, cy - 46, cx + rx, cy + 46], fill=(238, 206, 150))
    for _ in range(500):
        x, y = rng.uniform(0, W), rng.uniform(308, 560)
        d.ellipse([x, y, x + rng.uniform(3, 8), y + rng.uniform(2, 4)],
                  fill=rng.choice([SAND_D, (248, 228, 182), (232, 202, 148)]))

def palm(d, x, y, s=1.0):
    d.line([(x, y + 66 * s), (x + 10 * s, y - 54 * s)], fill=(122, 82, 52), width=int(11 * s))
    for i in range(7):
        a = -0.25 - i * 0.42
        ex, ey = x + 10 * s + math.cos(a) * 98 * s, y - 26 * s + math.sin(a) * 72 * s
        mx, my = x + 10 * s + math.cos(a) * 58 * s, y - 54 * s + math.sin(a) * 58 * s
        d.line([(x + 10 * s, y - 54 * s), (mx, my), (ex, ey)], fill=LEAF, width=int(8 * s))
    for dx, dy in [(-12, -38), (16, -34), (2, -26)]:
        d.ellipse([x + dx * s - 8, y + dy * s - 8, x + dx * s + 8, y + dy * s + 8],
                  fill=(230, 140, 40))

def tent(d, x, y, s=1.0, flap_open=True):
    d.polygon([(x - 78 * s, y + 52 * s), (x, y - 78 * s), (x + 78 * s, y + 52 * s)],
              fill=(146, 64, 54), outline=INK)
    d.polygon([(x - 30 * s, y + 52 * s), (x, y - 34 * s), (x + 30 * s, y + 52 * s)],
              fill=(70, 36, 44))
    if flap_open:  # bright slit with the watching eye
        d.polygon([(x - 6 * s, y + 52 * s), (x + 4 * s, y - 30 * s), (x + 22 * s, y + 52 * s)],
                  fill=(255, 240, 200))
        d.ellipse([x - 2, y - 2, x + 16, y + 12], fill=CREAM, outline=INK, width=2)
        d.ellipse([x + 4, y + 2, x + 11, y + 9], fill=INK)
    d.line([(x, y - 78 * s), (x, y - 104 * s)], fill=INK, width=4)
    d.polygon([(x, y - 104 * s), (x + 34 * s, y - 94 * s), (x, y - 84 * s)], fill=GOLD)

def cone_overlay(x, y, facing, length, half=0.42, alpha=150):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    pts = [(x, y)]
    for i in range(25):
        a = facing - half + 2 * half * i / 24
        pts.append((x + math.cos(a) * length, y + math.sin(a) * length))
    od.polygon(pts, fill=(220, 38, 38, alpha))
    od.line(pts[1:] + [pts[1]], fill=(255, 255, 255, 255), width=6)
    return overlay

def person(d, x, y, s, coat, hat, label=None, label_sz=17):
    d.polygon([(x - 27 * s, y + 54 * s), (x - 18 * s, y - 6 * s),
               (x + 18 * s, y - 6 * s), (x + 27 * s, y + 54 * s)], fill=coat, outline=INK)
    d.ellipse([x - 20 * s, y - 46 * s, x + 20 * s, y - 6 * s], fill=SKIN, outline=INK)
    d.rectangle([x - 25 * s, y - 54 * s, x + 25 * s, y - 42 * s], fill=hat)
    d.rectangle([x - 14 * s, y - 72 * s, x + 14 * s, y - 52 * s], fill=hat)
    d.rectangle([x - 19 * s, y - 9 * s, x + 19 * s, y + 3 * s], fill=GOLD)
    for ex in (-7, 7):
        d.ellipse([x + ex * s - 3, y - 29 * s, x + ex * s + 3, y - 22 * s], fill=INK)
    d.arc([x - 8 * s, y - 25 * s, x + 8 * s, y - 11 * s], 15, 165, fill=INK, width=3)
    if label:
        chip(d, x, y - 92 * s, label, sz=label_sz)

def ghost(d, x, y, s=1.0):
    for i in range(30):
        a = i / 30 * math.pi * 2
        px, py = x + math.cos(a) * 32 * s, y + math.sin(a) * 46 * s
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 255, 255))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(160, 20, 35))
    text(d, (x, y), "?", F(int(46 * s)), (160, 20, 35), "mm", stroke=2)

def prints(d, pts, erased_until=0):
    curve = []
    for i in range(64):
        t = i / 63
        x = (1 - t) ** 2 * pts[0][0] + 2 * (1 - t) * t * pts[1][0] + t * t * pts[2][0]
        y = (1 - t) ** 2 * pts[0][1] + 2 * (1 - t) * t * pts[1][1] + t * t * pts[2][1]
        curve.append((x, y))
    for i in range(0, 62, 5):
        x, y = curve[i]; nx, ny = curve[i + 2]
        ang = math.atan2(ny - y, nx - x)
        erased = i < erased_until
        col = (224, 192, 140) if erased else (74, 40, 16)
        for side in (-9, 9):
            px, py = x + math.cos(ang + 1.57) * side, y + math.sin(ang + 1.57) * side
            d.ellipse([px - 14, py - 7, px + 14, py + 7], fill=col,
                      outline=None if erased else (70, 40, 18))

def gust_band(img, cx):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.polygon([(cx - 120, 566), (cx - 30, 120), (cx + 90, 120), (cx + 10, 566)],
               fill=(255, 252, 238, 165))
    rng = random.Random(5)
    for _ in range(70):  # sand streaks flying with the gust
        y = rng.uniform(150, 550); x = cx + rng.uniform(-90, 40)
        od.line([(x, y), (x + rng.uniform(46, 110), y - rng.uniform(4, 16))],
                fill=(255, 250, 230, 220), width=4)
    img.alpha_composite(overlay)

def sign(d, cx, y, lines, sz=19):
    w = max(d.textlength(s, font=F(sz)) for s in lines) + 30
    cx = max(w / 2 + 6, min(W - w / 2 - 6, cx))
    d.rectangle([cx - 5, y + 30 * len(lines), cx + 5, y + 30 * len(lines) + 26], fill=(122, 82, 52))
    rr(d, [cx - w / 2, y, cx + w / 2, y + 30 * len(lines)], 10, (255, 252, 240), INK, 3)
    for i, s in enumerate(lines):
        text(d, (cx, y + 16 + i * 30), s, F(sz), INK, "mm")

def post_box(d, x, y):
    rr(d, [x - 36, y - 84, x + 36, y + 42], 14, (196, 30, 42), INK, 3)
    d.rectangle([x - 23, y - 62, x + 23, y - 47], fill=INK)
    text(d, (x, y - 34), "POST", F(20), CREAM, "ma")
    text(d, (x, y + 2), "12 letters", F(15), GOLD, "ma")

def exit_gate(d, x, y):
    rr(d, [x - 54, y - 100, x + 54, y + 42], 12, (24, 130, 76), GOLD, 6)
    text(d, (x, y - 82), "EXIT", F(35), CREAM, "ma")
    text(d, (x, y - 40), "post gate", F(17), CREAM, "ma")
    text(d, (x, y - 8), "->", F(30), GOLD, "ma")

def top_bar(d, level_line, wary=76, clock="0:38"):
    d.rectangle([0, 0, W, 54], fill=INDIGO)
    text(d, (16, 4), "THE DUNE POST", F(26), CREAM)
    text(d, (16, 34), level_line, F(14), (196, 200, 240))
    chip(d, 512, 27, "1 Lift satchel  ->  2 Post unseen", sz=15)
    text(d, (726, 8), "WARY", F(16), GOLD)
    rr(d, [726, 28, 856, 44], 7, (80, 80, 120))
    rr(d, [726, 28, 726 + 130 * wary / 100, 44], 7, RED)
    text(d, (791, 27), f"{wary}%", F(15), CREAM, "ma")
    text(d, (1006, 4), clock, F(27), CREAM, "ra")
    text(d, (1006, 33), "par 0:47", F(14), (196, 200, 240), "ra")

def rule_banner(d):
    # THE one clean rule, giant, top-left like WRONGFOOT. Nothing else up here.
    text(d, (22, 66), "GUARDS HUNT YOUR FOOTPRINTS, NOT YOU.", F(33), (255, 255, 255), stroke=3)
    text(d, (22, 108), "WIND ERASES THEM. CROSS BEHIND IT.", F(33), GOLD, stroke=3)

def bottom_bands(d, near_miss):
    d.rectangle([0, 566, W, 606], fill=(255, 252, 240))
    d.line([(0, 566), (W, 566)], fill=INK, width=3)
    text(d, (W / 2, 586), near_miss, F(21), INK, "mm")
    d.rectangle([0, 606, W, 640], fill=INDIGO)
    text(d, (W / 2, 623),
         "48 OASES x 8 NIGHTS = 384 LEVELS · 1,152 MEDALS · BOT 384/384 UNSEEN",
         F(20), GOLD, "mm")

def shot_cover():
    rng = random.Random(164)
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    sky_and_sand(d, rng)
    palm(d, 92, 330, 1.05); palm(d, 952, 318, 0.95)
    tent(d, 300, 392, 1.0)
    # SARA's one hero cone hunts the ghost at the live trail end
    img.alpha_composite(cone_overlay(828, 268, 2.62, 410, alpha=178))
    d = ImageDraw.Draw(img)
    gust_band(img, 392); d = ImageDraw.Draw(img)
    prints(d, [(150, 462), (350, 536), (560, 428)], erased_until=16)
    ghost(d, 560, 400)
    for i in range(14):  # SARA's memory: dashed route she already checked
        t = i / 13
        x = 560 + (372 - 560) * t; y = 372 + (330 - 372) * t - 34 * math.sin(t * math.pi)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(160, 20, 35))
    chip(d, 572, 290, "SARA remembers · route changed", sz=15)
    chip(d, 648, 344, "SARA thinks: HERE ✗", sz=19)
    chip(d, 512, 196, "gust erases prints · masks footsteps · 2.6 s", fill=(224, 242, 250), sz=16)
    post_box(d, 112, 420)
    person(d, 828, 268, 1.25, RED, INDIGO, "SARA 76% · hunts prints", 18)
    person(d, 196, 268, 0.85, (49, 87, 44), INDIGO, "OMAR 34%")
    person(d, 646, 252, 0.85, (109, 76, 159), INDIGO, "LINA hears steps")
    person(d, 716, 492, 0.85, (138, 90, 43), INDIGO, "YUSUF 28%")
    person(d, 404, 462, 1.0, TEAL, INDIGO, "YOU · in tent shade", 17)
    chip(d, 258, 306, "E peek · flap falls 3.4 s", sz=15)
    exit_gate(d, 948, 428)
    sign(d, 128, 492, ["1 BANK 6 · seen 0%", "$180 safe"])
    sign(d, 512, 506, ["3 WAIT gust · toll -$20"], sz=17)
    sign(d, 876, 492, ["2 CARRY 12 · seen 18%", "$360 · caught = lose all"])
    top_bar(d, "LEVEL 164 OF 384 · Salt Palm · Gust Hour")
    rule_banner(d)
    bottom_bands(d, "NEAR MISS — gust erased your trail · SARA WARY cools 76% -> 18% in 6 s")
    return img.convert("RGB")

def shot_gust():
    rng = random.Random(88)
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    sky_and_sand(d, rng)
    palm(d, 120, 322, 1.0); palm(d, 900, 330, 1.05)
    tent(d, 760, 400, 0.95, flap_open=False)
    img.alpha_composite(cone_overlay(300, 240, 0.72, 380))
    d = ImageDraw.Draw(img)
    gust_band(img, 560); d = ImageDraw.Draw(img)
    prints(d, [(180, 500), (430, 430), (660, 486)], erased_until=34)
    ghost(d, 452, 392)
    chip(d, 452, 316, "SARA follows prints THERE in 2.1 s", sz=18)
    # tossed pebble drags the ghost the wrong way
    d.arc([620, 300, 820, 470], 180, 330, fill=INK, width=4)
    d.ellipse([806, 452, 830, 476], fill=(90, 90, 100), outline=INK, width=3)
    text(d, (846, 452), "THUD!", F(26), RED, stroke=2)
    chip(d, 730, 286, "T toss pebble -$15 · ghost follows sound", sz=16)
    person(d, 300, 240, 1.2, RED, INDIGO, "SARA 58% · hunts prints", 18)
    person(d, 640, 470, 1.05, TEAL, INDIGO, "YOU · crossing in gust", 17)
    person(d, 150, 300, 0.85, (49, 87, 44), INDIGO, "OMAR 34%")
    exit_gate(d, 948, 428)
    post_box(d, 84, 430)
    sign(d, 210, 500, ["1 BANK 6 · seen 0%", "$180 safe"])
    sign(d, 856, 500, ["2 CARRY 12 · seen 18%", "$360 · caught = lose all"])
    top_bar(d, "LEVEL 164 OF 384 · Salt Palm · Gust Hour", wary=58, clock="0:29")
    rule_banner(d)
    bottom_bands(d, "RECOVERY — trail dead behind you · wary cools while SARA checks the pebble")
    return img.convert("RGB")

def shot_almanac():
    img = Image.new("RGB", (W, H), (255, 248, 230)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 64], fill=INDIGO)
    text(d, (W / 2, 32), "THE DUNE ALMANAC", F(32), GOLD, "mm")
    stats = [("384", "LEVELS"), ("48", "OASES"), ("8", "NIGHTS"), ("20", "DUNE KINDS"), ("1,152", "MEDALS")]
    for i, (n, label) in enumerate(stats):
        x = 36 + i * 196
        rr(d, [x, 82, x + 172, 172], 14, (255, 252, 240), INK, 3)
        text(d, (x + 86, 116), n, F(44), RED if i in (0, 4) else INK, "mm")
        text(d, (x + 86, 152), label, F(17), INK, "mm")
    # route planner: dune map with gust band, ghost, exit
    rr(d, [36, 196, 560, 470], 14, SAND, INK, 3)
    text(d, (56, 214), "ROUTE PLANNER — Salt Palm, Gust Hour", F(19), INK)
    d.polygon([(60, 430), (220, 330), (390, 400), (540, 320), (540, 450), (60, 450)], fill=SAND_D)
    d.polygon([(250, 450), (300, 250), (380, 250), (340, 450)], fill=(255, 252, 238))
    text(d, (315, 268), "GUST", F(17), TEAL, "ma")
    prints(d, [(90, 420), (260, 450), (420, 360)], erased_until=30)
    ghost(d, 420, 336, 0.7)
    d.polygon([(120, 380), (150, 330), (180, 380)], fill=(146, 64, 54), outline=INK)
    text(d, (150, 392), "tent", F(15), INK, "ma")
    rr(d, [478, 300, 536, 366], 8, (24, 130, 76), GOLD, 4)
    text(d, (507, 322), "EXIT", F(18), CREAM, "ma")
    text(d, (56, 452), "cross behind the gust · bank 6 or carry 12", F(16), INK)
    # nights + wardens + codex
    rr(d, [584, 196, 988, 470], 14, (255, 252, 240), INK, 3)
    text(d, (606, 214), "THE EIGHT NIGHTS, IN ORDER", F(18), INK)
    nights = ["1 First Dark · gust 7.2 s", "2 Pale Moon · gust 6.8 s", "3 Wind Rising · gust 6.4 s",
              "4 Deep Night · gust 6.0 s", "5 Gust Hour · gust 5.6 s", "6 Star Fall · gust 5.2 s",
              "7 Cold Sand · gust 4.8 s", "8 Last Dark · gust 4.4 s"]
    for i, s in enumerate(nights):
        text(d, (606, 242 + i * 24), s, F(16, False), INK)
    text(d, (606, 442), "SARA hunts prints · OMAR turns · LINA hears · YUSUF low lane", F(15), RED)
    d.rectangle([0, 486, W, 566], fill=(255, 252, 240))
    text(d, (36, 502), "CODEX — what the nights taught", F(19), INK)
    text(d, (36, 530), "Guards hunt footprints, not you. Wind erases them. A pebble drags the ghost. Shade cools wary.", F(17, False), INK)
    bottom_bands(d, "Patience pays: wait for the gust, cross unseen, post 12")
    return img

def shot_grade():
    rng = random.Random(41)
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    sky_and_sand(d, rng)
    palm(d, 110, 330, 1.0); palm(d, 620, 320, 0.9)
    tent(d, 330, 400, 0.95, flap_open=False)
    prints(d, [(150, 500), (420, 520), (700, 470)], erased_until=58)
    person(d, 790, 452, 1.1, TEAL, INDIGO, "YOU · posting 12", 17)
    person(d, 470, 252, 0.95, RED, INDIGO, "SARA 18% · trail dead", 17)
    exit_gate(d, 930, 430)
    # grade card
    rr(d, [56, 150, 430, 440], 16, (255, 252, 240), INK, 3)
    text(d, (84, 172), "UNSEEN — GRADE", F(24), INK)
    d.ellipse([300, 164, 396, 260], fill=GOLD, outline=INK, width=4)
    text(d, (348, 212), "S", F(58), INK, "mm")
    rows = ["12 letters posted · $360 kept", "worst wary peak 76% -> cooled 18%",
            "prints erased 41 of 44 · ghost fooled", "time 0:38 · par 0:47 · no toss"]
    for i, s in enumerate(rows):
        text(d, (84, 282 + i * 34), s, F(18, False), INK)
    rr(d, [560, 150, 968, 330], 16, (255, 252, 240), INK, 3)
    text(d, (586, 170), "BEST RUNS — Salt Palm", F(20), INK)
    runs = ["1  0:38 · grade S · wary 76%", "2  0:41 · grade S · wary 64%",
            "3  0:44 · grade A · wary 58%", "4  0:47 · grade A · banked 6"]
    for i, s in enumerate(runs):
        text(d, (586, 204 + i * 30), s, F(17, False), INK)
    top_bar(d, "LEVEL 164 OF 384 · Salt Palm · Gust Hour", wary=18, clock="0:38")
    rule_banner(d)
    bottom_bands(d, "384/384 BOT UNSEEN — worst wary peak 76% · every level proven")
    return img.convert("RGB")

SHOTS = [("1-the-dune-post.jpg", shot_cover),
         ("2-gust-crossing.jpg", shot_gust),
         ("3-dune-almanac.jpg", shot_almanac),
         ("4-unseen-grade-s.jpg", shot_grade)]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "screenshots")
    os.makedirs(out, exist_ok=True)
    for name, fn in SHOTS:
        path = os.path.join(out, name)
        fn().save(path, quality=88)
        print(name, os.path.getsize(path))
