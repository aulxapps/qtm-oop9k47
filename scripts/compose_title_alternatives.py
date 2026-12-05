#!/usr/bin/env python3
"""Two original OOPSY — Oops! I'm Learning! title/wordmark ALTERNATIVES for the approved Home (owner review only).
They match the approved home_title.png exactly in canvas (1179x591 RGBA, transparent around the plaque), position
(the Home places the title in HomeLayout's "title" rect at 555,37 1179x591) and style family (a soft cream plaque, big
chunky toy-shaded letters, gold stars), so the approved layout and characters stay untouched. The approved
home_title.png is NOT replaced, read or modified. No fonts or third-party art: the OOPSY letters are built from thick
rounded strokes; the tagline uses DejaVu Sans Bold (free licence, already on the machine) with a soft rounded outline.
 - title_oopsy_A: the familiar cream cloud, OOPSY in purple, the tagline in warm coral on a golden ribbon.
 - title_oopsy_B: a rounded cream-and-sky pill, OOPSY with each letter in its own soft colour, tagline in purple.
No strong red, nothing near-black. Writes art/review/optional/title/ only.
Usage: python3 scripts/compose_title_alternatives.py"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, mix, toy, sparkle
OUT = os.path.join(B.ROOT, 'art/review/optional/title'); W, H = 1179, 591
PURPLE = mix(PAL['purple'], PAL['lavender'], 0.25); CORAL = mix(PAL['coral'], PAL['peach'], 0.25); FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
P = lambda *v: tuple(round(x * S) for x in v)
def mask(): m = Image.new('L', (W * S, H * S), 0); return m, ImageDraw.Draw(m)
def stroke(d, pts, w):
    d.line([P(*p) for p in pts], fill=255, width=round(w * S), joint='curve')
    for x, y in (pts[0], pts[-1]): d.ellipse(P(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
def arc_pts(cx, cy, rx, ry, a0, a1, n=40): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def letter(ch, x, y, h, w):
    """One chunky letter as a mask, its box (x, y) top-left, height h, stroke width w."""
    m, d = mask(); r = h / 2 - w / 2; cx = x + h * 0.42; cy = y + h / 2
    if ch == 'O': stroke(d, arc_pts(cx, cy, h * 0.42 - w / 2, r, 0, 360, 72), w)
    elif ch == 'P':
        sx = x + w / 2; stroke(d, [(sx, y + w / 2), (sx, y + h - w / 2)], w)
        stroke(d, [(sx, y + w / 2)] + arc_pts(sx + h * 0.2, y + h * 0.29, h * 0.24, h * 0.29 - w / 2, -90, 90, 30) + [(sx, y + h * 0.58 - w / 2)], w)
    elif ch == 'S':
        ry = (h - w) / 4; top = y + w / 2 + ry; bot = top + 2 * ry; rx = h * 0.3 - w / 4
        stroke(d, arc_pts(cx, top, rx, ry, -25, -270, 40) + arc_pts(cx, bot, rx, ry, -90, 155, 40), w)
    elif ch == 'Y':
        mx = x + h * 0.4; stroke(d, [(x + w / 2, y + w / 2), (mx, y + h * 0.5)], w); stroke(d, [(x + h * 0.8 - w / 2, y + w / 2), (mx, y + h * 0.5)], w); stroke(d, [(mx, y + h * 0.5), (mx, y + h - w / 2)], w)
    return m
ADV = {'O': 0.92, 'P': 0.66, 'S': 0.72, 'Y': 0.84}
def word(img, text, cx, top, h, w, colours, gap=0.1):
    total = sum(ADV[c] * h for c in text) + gap * h * (len(text) - 1); x = cx - total / 2
    for i, ch in enumerate(text):
        m = letter(ch, x, top, h, w); c = colours[i % len(colours)]
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda v: int(v * 0.25)))
        img.alpha_composite(sh, (0, round(8 * S)))                                                       # soft drop shadow, not black
        img.alpha_composite(toy(m, c, depth=16, light=0.5, shade=0.3)); x += ADV[ch] * h + gap * h
def tagline(img, text, cx, cy, size, colour, outline=PAL['ivory']):
    f = ImageFont.truetype(FONT, round(size * S)); m, d = mask(); b = d.textbbox((0, 0), text, font=f)
    pos = (round(cx * S - (b[2] - b[0]) / 2 - b[0]), round(cy * S - (b[3] - b[1]) / 2 - b[1]))
    o, od = mask(); od.text(pos, text, font=f, fill=255, stroke_width=round(size * 0.12 * S)); img.alpha_composite(toy(o, outline, depth=4, light=0.3, shade=0.1))
    d.text(pos, text, font=f, fill=255); img.alpha_composite(toy(m, colour, depth=6, light=0.35, shade=0.25))
def cloud_plaque(img, colour):
    m, d = mask()
    for x, y, r in ((300, 220, 170), (520, 160, 190), (760, 170, 180), (930, 260, 150), (230, 380, 150), (590, 400, 200), (900, 410, 150)): d.ellipse(P(x - r, y - r, x + r, y + r), fill=255)
    d.rounded_rectangle(P(130, 200, 1050, 520), radius=150 * S, fill=255)
    img.alpha_composite(toy(m, colour, depth=26, light=0.35, shade=0.22, shade_colour=PAL['lavender']))
def pill_plaque(img):
    m, d = mask(); d.rounded_rectangle(P(70, 70, 1110, 520), radius=210 * S, fill=255); img.alpha_composite(toy(m, mix(PAL['cream'], PAL['ivory'], 0.4), depth=26, light=0.35, shade=0.2, shade_colour=PAL['lavender']))
    m, d = mask(); d.rounded_rectangle(P(110, 105, 1070, 485), radius=180 * S, fill=0, outline=255, width=14 * S); img.alpha_composite(toy(m, mix(PAL['sky'], PAL['ivory'], 0.35), depth=4, shade=0.1))
def ribbon(img, cx, cy, w, h, colour):
    m, d = mask(); d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h / 2 * S, fill=255); img.alpha_composite(toy(m, colour, depth=10, light=0.4, shade=0.2))
def finish(img, name):
    os.makedirs(OUT, exist_ok=True); img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + '.png'), optimize=True); print('wrote', name, f'{W}x{H} RGBA')
def title_A():
    img = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); cloud_plaque(img, mix(PAL['cream'], PAL['ivory'], 0.5))
    word(img, 'OOPSY', 590, 135, 190, 52, [PURPLE])
    ribbon(img, 590, 430, 640, 92, mix(PAL['golden'], PAL['cream'], 0.35)); tagline(img, 'Oops! I’m Learning!', 590, 430, 50, CORAL)
    for x, y, r in ((150, 170, 30), (1040, 150, 26), (120, 420, 22), (1080, 440, 28)): sparkle(img, x, y, r)
    finish(img, 'title_oopsy_A')
def title_B():
    img = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); pill_plaque(img)
    word(img, 'OOPSY', 590, 135, 185, 50, [PURPLE, mix(PAL['turquoise'], PAL['sky'], 0.3), PAL['golden'], CORAL, mix(PAL['lavender'], PAL['purple'], 0.2)])
    tagline(img, 'Oops! I’m Learning!', 590, 420, 54, PURPLE)
    for x, y, r in ((120, 120, 28), (1060, 110, 30), (1080, 470, 24), (100, 470, 22)): sparkle(img, x, y, r)
    finish(img, 'title_oopsy_B')
if __name__ == '__main__':
    title_A(); title_B()
