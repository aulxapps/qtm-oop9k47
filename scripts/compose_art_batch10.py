#!/usr/bin/env python3
"""Artwork batch 10: every picture of Writing Garden and Colour Lab as CANDIDATES: cover, scenery and the things.
Neither game has a painted brief; the lists are art/manifest.json and the scenes (LearnGames.swift) draw the big
letter, the flasks and the bowl themselves, so the scenery keeps those places plain. Drawn here with Pillow/numpy
in the approved palette; no generation service, no downloads, no third-party art, no text or letters; nothing of
the approved Home or Plop is redrawn or used. Things are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch10/<name>.png only. Usage: python3 scripts/compose_art_batch10.py"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch8 as B8
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import mint_canvas, waves, GREEN, LEAF
from compose_art_batch8 import layer, clipped, face, bloom, leaf, stalk, INK
OUT = os.path.join(B.ROOT, 'art/review/batch10')
BLUE = (112, 184, 240); ROSE = (236, 120, 110); GLASS = (150, 204, 240); MEADOW = mix(GREEN, PAL['ivory'], 0.45); LAB = mix(PAL['lavender'], PAL['ivory'], 0.62)
def cut(L, name): img = mint_canvas(); img.alpha_composite(L); B.finish(img, 1024, 1024, name)
def stamp(img, L, cx, cy, size, drop=True):
    """Places a 1024-unit drawing, scaled to `size` units, centred on (cx, cy)."""
    small = L.resize((round(size * S), round(size * S)), Image.LANCZOS); full = Image.new('RGBA', img.size); full.alpha_composite(small, (round((cx - size / 2) * S), round((cy - size / 2) * S)))
    if drop: B.shadow(img, full.getchannel('A'), 0, size * 0.02, size * 0.025, 0.2)
    img.alpha_composite(full)

# ---------- the things ----------
def flower_L():
    L = layer(); stalk(L, [(512, 930), (512, 560)], 70); leaf(L, 512, 800, -25, 300); leaf(L, 512, 800, 205, 300); bloom(L, 512, 380, 1.9); return L
def butterfly_L():
    L = layer(); m, d = new_mask(1024, 1024); d.line([P(480, 200), P(420, 92)], fill=255, width=16 * S); d.line([P(544, 200), P(604, 92)], fill=255, width=16 * S); ell(d, 420, 90, 26, 26); ell(d, 604, 90, 26, 26); L.alpha_composite(toy(m, INK, depth=4, shade=0.1))
    shape(L, PAL['peach'], lambda d: (ell(d, 340, 690, 210, 190), ell(d, 684, 690, 210, 190)), depth=30, shade=0.25, shade_colour=PAL['coral'])
    shape(L, PAL['lavender'], lambda d: (ell(d, 296, 390, 250, 240), ell(d, 728, 390, 250, 240)), depth=36, shade=0.25)
    for x, y, r, c in ((270, 370, 70, PAL['golden']), (754, 370, 70, PAL['golden']), (330, 700, 54, PAL['ivory']), (694, 700, 54, PAL['ivory'])): shape(L, c, lambda d: ell(d, x, y, r, r), depth=10, shade=0.2)
    shape(L, PAL['coral'], lambda d: rr(d, 456, 280, 568, 860, 56), depth=18); shape(L, PAL['peach'], lambda d: ell(d, 512, 250, 96, 96), depth=20, shade_colour=PAL['coral']); face(L, 512, 232, 0.8); return L
def flask_L(liquid=ROSE):
    L = layer(); body, d = new_mask(1024, 1024); ell(d, 512, 640, 320, 320); rr(d, 432, 110, 592, 420, 30); L.alpha_composite(toy(body, GLASS, depth=40, light=0.55, shade=0.28))
    clipped(L, liquid, lambda d: d.rectangle(P(150, 610, 874, 980), fill=255), body, depth=30, shade=0.25); clipped(L, mix(liquid, PAL['ivory'], 0.35), lambda d: ell(d, 512, 610, 318, 44), body, depth=6, shade=0.1)
    for x, y, r in ((420, 760, 30), (560, 820, 22), (610, 720, 16)): shape(L, mix(liquid, PAL['ivory'], 0.6), lambda d: ell(d, x, y, r, r), depth=4, shade=0.1)
    shape(L, mix(GLASS, PAL['ivory'], 0.6), lambda d: rr(d, 290, 480, 330, 700, 20), depth=4, light=0.3, shade=0.0); shape(L, mix(GLASS, PAL['ivory'], 0.3), lambda d: rr(d, 402, 60, 622, 140, 34), depth=10, shade=0.2); return L
def bowl_L():
    L = layer(); shape(L, mix(PAL['turquoise'], PAL['purple'], 0.12), lambda d: rr(d, 372, 880, 652, 956, 30), depth=10)
    shape(L, PAL['turquoise'], lambda d: d.pieslice(P(72, 40, 952, 920), 0, 180, fill=255), depth=50); shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.5), lambda d: ell(d, 512, 480, 440, 120), depth=14, shade=0.2)
    paint = mix(PAL['lavender'], PAL['purple'], 0.25); shape(L, paint, lambda d: ell(d, 512, 484, 380, 86), depth=10, shade=0.2)
    m, d = new_mask(1024, 1024); d.arc(P(300, 440, 640, 520), 200, 520, fill=255, width=14 * S); d.arc(P(430, 462, 700, 520), 180, 420, fill=255, width=12 * S); L.alpha_composite(solid(blur(m, 0.8), mix(paint, PAL['ivory'], 0.6), 0.9)); return L   # a swirl in the paint
def brush_L():
    L = layer(); shape(L, PAL['golden'], lambda d: rr(d, 110, 422, 640, 602, 90), depth=30, shade=0.25, shade_colour=PAL['amber'])
    shape(L, ROSE, lambda d: (ell(d, 790, 512, 140, 125), poly(d, [(800, 398), (930, 512), (800, 626)])), depth=30, shade=0.25)
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 596, 408, 744, 616, 24), depth=14, shade=0.25); return L.rotate(35, resample=Image.BICUBIC, center=P(512, 512))

# ---------- Writing Garden ----------
def garden_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])]); cloud(img, 230, 120, 0.5, 0.9)
    waves(img, 270, 14, mix(MEADOW, PAL['ivory'], 0.35), 1.0, 0.8, depth=8); waves(img, 320, 10, MEADOW, 2.6, 1.0, depth=8, light=0.15)
    m, d = new_mask(w, h); d.rectangle(P(0, 360, w, h), fill=255); img.alpha_composite(solid(m, MEADOW))                 # one calm meadow: the game draws the big letter here
    F = flower_L(); stamp(img, F, 74, 1380, 150); stamp(img, F, 950, 1410, 170); stamp(img, F, 86, 1140, 110); stamp(img, butterfly_L(), 900, 296, 100)
    B.finish(img, w, h, 'garden_bg')
def pencil(img, tx, ty, angle):
    """A chunky toy pencil whose tip rests at (tx, ty)."""
    L = Image.new('RGBA', img.size)
    shape(L, mix(PAL['wood'], PAL['cream'], 0.4), lambda d: poly(d, [(tx, ty), (tx + 84, ty - 48), (tx + 84, ty + 48)]), depth=6, shade=0.2); shape(L, INK, lambda d: poly(d, [(tx, ty), (tx + 30, ty - 17), (tx + 30, ty + 17)]), depth=3)
    shape(L, PAL['golden'], lambda d: rr(d, tx + 78, ty - 48, tx + 370, ty + 48, 10), depth=14, shade=0.25, shade_colour=PAL['amber'])
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, tx + 356, ty - 52, tx + 404, ty + 52, 8), depth=6, shade=0.25); shape(L, ROSE, lambda d: rr(d, tx + 396, ty - 48, tx + 460, ty + 48, 30), depth=12)
    L = L.rotate(angle, resample=Image.BICUBIC, center=P(tx, ty)); B.shadow(img, L.getchannel('A'), 0, 8, 10, 0.2); img.alpha_composite(L)
def cover_garden():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 300, 560, PAL['ivory'], 0.5)
    cloud(img, 700, 140, 0.55, 0.9); waves(img, 520, 16, mix(MEADOW, PAL['ivory'], 0.3), 1.0, 0.8, depth=10); waves(img, 590, 12, MEADOW, 2.6, 1.0, depth=10)
    pts = [(130 + 430 * t, 790 - 110 * math.sin(t * math.pi * 2)) for t in [i / 40 for i in range(41)]]                 # a traced line: one soft wave, flowers growing along it
    m, d = new_mask(w, h); d.line([P(*p) for p in pts], fill=255, width=30 * S, joint='curve'); img.alpha_composite(solid(blur(m, 1), PAL['ivory'], 0.9))
    for i in range(0, 41, 8):
        x, y = pts[i]; B.shadow(img, shape(Image.new('RGBA', img.size), PAL['coral'], lambda d: ell(d, x, y, 56, 56)), 0, 5, 6, 0.18); bloom(img, x, y, 0.34)
    pencil(img, 574, 780, 40); stamp(img, butterfly_L(), 260, 300, 230)
    for x, y, r in [(480, 120, 16), (930, 330, 12), (90, 520, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_writingGarden')

# ---------- Colour Lab ----------
def shelf(img, x0, y, x1): shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, x0, y, x1, y + 38, 16), shadow_at=(0, 8, 10, 0.2), depth=9)
def colourlab_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.45)), (0.3, LAB), (1, LAB)]); shelf(img, 70, 462, 954)                                   # the game stands its four flasks above this shelf
    B.wood_front(img, 900, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 874, w + 20, 930, 20), shadow_at=(0, 8, 10, 0.2), depth=10)     # the bench: the game draws its bowl just above
    B.finish(img, w, h, 'colourlab_bg')
def cover_lab():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['ivory'], 0.4)), (0.6, LAB), (1, mix(LAB, PAL['ivory'], 0.4))]); B.glow(img, 512, 330, 560, PAL['ivory'], 0.5)
    B.wood_front(img, 780, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 752, w + 20, 810, 20), shadow_at=(0, 8, 10, 0.2), depth=10)
    shelf(img, 110, 404, 914)
    for cx, c in ((260, ROSE), (512, PAL['golden']), (764, BLUE)): stamp(img, flask_L(c), cx, 296, 250)                  # red, yellow and blue wait on the shelf
    stamp(img, bowl_L(), 400, 640, 430); stamp(img, brush_L(), 790, 640, 330)
    for x, y, r in [(130, 150, 14), (900, 130, 12), (640, 560, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_colourLab')

D = 'drawn entirely in the script'
FILES = {'cover_writingGarden': ('writingGarden', D + ' (a traced wavy line with flowers, a toy pencil, a butterfly; no letters)'), 'garden_bg': ('writingGarden', D + ' (sky, one calm meadow, flowers at the edges)'),
         'obj_flower': ('writingGarden', D), 'obj_butterfly': ('writingGarden', D), 'cover_colourLab': ('colourLab', D + ' (three flasks on a shelf, mixing bowl, paintbrush, bench)'),
         'colourlab_bg': ('colourLab', D + ' (lab wall, shelf, wooden bench)'), 'obj_flask': ('colourLab', D), 'obj_mixing_bowl': ('colourLab', D), 'obj_paintbrush': ('colourLab', D)}
def contact_sheet():
    names = list(FILES); cell = 300; sheet = Image.new('RGB', (len(names) * cell + 20, 40 + cell + 160), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 10 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch10.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); sheet.paste(im, (20 + i * cell, 40)); d.text((20 + i * cell, 40 + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; garden_bg(); cover_garden(); colourlab_bg(); cover_lab()
    for n, L in (('obj_flower', flower_L()), ('obj_butterfly', butterfly_L()), ('obj_flask', flask_L()), ('obj_mixing_bowl', bowl_L()), ('obj_paintbrush', brush_L())): cut(L, n)
    contact_sheet()
