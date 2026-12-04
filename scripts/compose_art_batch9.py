#!/usr/bin/env python3
"""Artwork batch 9: every picture of Shape Engineering Factory as a CANDIDATE: cover, scenery and the six shapes.
The game has no art brief file; the list is art/manifest.json and the scene (LearnGames.swift) draws its own paper
sheet over the middle and its own belt low down, so the scenery keeps both places plain. Drawn here with
Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text; nothing of
the approved Home or Plop is redrawn or used. Shapes are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch9/<name>.png only. Usage: python3 scripts/compose_art_batch9.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch2 import mint_canvas
OUT = os.path.join(B.ROOT, 'art/review/batch9'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); WALL = mix(PAL['sky'], PAL['ivory'], 0.55); FLOOR = mix(PAL['lavender'], PAL['ivory'], 0.5)
COL = dict(circle=PAL['turquoise'], square=PAL['coral'], triangle=BLUE, rectangle=PAL['lavender'], star=PAL['golden'], heart=ROSE)
def outline(kind, cx, cy, r):
    """Mask painter for one shape of half-size r around (cx, cy)."""
    if kind == 'circle': return lambda d: ell(d, cx, cy, r, r)
    if kind == 'square': return lambda d: rr(d, cx - r, cy - r, cx + r, cy + r, r * 0.16)
    if kind == 'rectangle': return lambda d: rr(d, cx - r, cy - r * 0.6, cx + r, cy + r * 0.6, r * 0.14)
    if kind == 'triangle': return lambda d: poly(d, [(cx, cy - r * 0.92), (cx + r, cy + r * 0.82), (cx - r, cy + r * 0.82)])
    if kind == 'star': return lambda d: poly(d, [(cx + (r if i % 2 == 0 else r * 0.5) * math.sin(i * math.pi / 5), cy + r * 0.05 - (r if i % 2 == 0 else r * 0.5) * math.cos(i * math.pi / 5)) for i in range(10)])
    return lambda d: (ell(d, cx - r * 0.48, cy - r * 0.36, r * 0.54, r * 0.54), ell(d, cx + r * 0.48, cy - r * 0.36, r * 0.54, r * 0.54), poly(d, [(cx - r * 0.98, cy - r * 0.14), (cx + r * 0.98, cy - r * 0.14), (cx, cy + r * 0.98)]))
def piece(img, kind, cx, cy, r, drop=True):
    shape(img, COL[kind], outline(kind, cx, cy, r), shadow_at=(0, r * 0.07, r * 0.08, 0.2) if drop else None, depth=max(4, r * 0.14), shade=0.28)
def gear(img, cx, cy, r, colour):
    def draw(d):
        ell(d, cx, cy, r * 0.8, r * 0.8)
        for a in range(0, 360, 45):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); t = r * 0.2
            poly(d, [(cx + c * r * 0.6 - s * t, cy + s * r * 0.6 + c * t), (cx + c * r - s * t * 0.8, cy + s * r + c * t * 0.8), (cx + c * r + s * t * 0.8, cy + s * r - c * t * 0.8), (cx + c * r * 0.6 + s * t, cy + s * r * 0.6 - c * t)])
    shape(img, colour, draw, shadow_at=(0, 6, 8, 0.16), depth=max(4, r * 0.1), shade=0.25); shape(img, mix(colour, PAL['ivory'], 0.6), lambda d: ell(d, cx, cy, r * 0.3, r * 0.3), depth=max(3, r * 0.06), shade=0.2)
def belt(img, w, y0, y1):
    shape(img, mix(PAL['lavender'], PAL['purple'], 0.2), lambda d: rr(d, -40, y0, w + 40, y1, 30), shadow_at=(0, 8, 10, 0.2), depth=12, shade=0.25)
    for x in range(40, w, 118): shape(img, mix(PAL['lavender'], PAL['ivory'], 0.55), lambda d: ell(d, x, (y0 + y1) / 2, 26, 26), depth=6, shade=0.2)
def factory_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.4)), (0.2, WALL), (1000 / h, WALL), (1, WALL)])
    m, d = new_mask(w, h); d.rectangle(P(0, 1040, w, h), fill=255); f = vgrad(w, h, [(0, FLOOR), (1040 / h, FLOOR), (1, mix(FLOOR, PAL['lavender'], 0.15))]); f.putalpha(m); img.alpha_composite(f)   # plain floor: the game draws its belt here
    shape(img, mix(PAL['sky'], PAL['lavender'], 0.35), lambda d: rr(d, -20, 1020, w + 20, 1052, 14), shadow_at=(0, 5, 6, 0.14), depth=6)                                                        # skirting
    gear(img, 150, 350, 96, mix(PAL['golden'], PAL['ivory'], 0.35)); gear(img, 874, 350, 96, mix(PAL['turquoise'], PAL['ivory'], 0.35))                                                          # the middle is left plain for the paper sheet
    B.finish(img, w, h, 'factory_bg')
def cover_factory():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.7, WALL), (1, mix(WALL, PAL['ivory'], 0.4))]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5)
    gear(img, 250, 250, 150, mix(PAL['golden'], PAL['ivory'], 0.3)); gear(img, 430, 400, 96, mix(PAL['turquoise'], PAL['ivory'], 0.3))
    m, d = new_mask(w, h); d.rectangle(P(0, 880, w, h), fill=255); img.alpha_composite(solid(m, FLOOR)); belt(img, w, 790, 880)
    piece(img, 'square', 210, 668, 120); piece(img, 'triangle', 512, 676, 132); piece(img, 'circle', 814, 668, 122)                                                                              # three shapes ride the belt
    piece(img, 'star', 700, 300, 130); piece(img, 'heart', 880, 470, 76)
    for x, y, r in [(560, 130, 16), (930, 200, 12), (110, 520, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_shapeFactory')
def cut(kind):
    img = mint_canvas(); piece(img, kind, 512, 512, 440, drop=False); B.finish(img, 1024, 1024, 'obj_shape_' + kind)
D = 'drawn entirely in the script'
FILES = {'cover_shapeFactory': ('shapeFactory', D + ' (two gears, belt, five shapes)'), 'factory_bg': ('shapeFactory', D + ' (pale wall, two gears, plain floor)')} | {'obj_shape_' + k: ('shapeFactory', D) for k in COL}
def contact_sheet():
    names = list(FILES); cell = 300; sheet = Image.new('RGB', (len(names) * cell + 20, 40 + cell + 160), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 9 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch9.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); sheet.paste(im, (20 + i * cell, 40)); d.text((20 + i * cell, 40 + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; factory_bg(); cover_factory()
    for k in COL: cut(k)
    contact_sheet()
