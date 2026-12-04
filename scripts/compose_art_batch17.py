#!/usr/bin/env python3
"""Artwork batch 17: the ten missing pictures of Musical Water Park (brief: art/specs/musicalWaterPark-art.md) as
CANDIDATES. Drawn here with Pillow/numpy in the approved palette; no generation service, no downloads, no
third-party art, no text. The duck asked for on the cover is an unapproved character candidate and is left out.
The three button pictures are drawn at 1024×1024 (the pipeline needs 1024), not the 512 of the brief. Things are
single subjects on flat mint #8ED5A8 with no shadow. Writes art/review/batch17/<name>.png only.
Usage: python3 scripts/compose_art_batch17.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch12 as B12
import compose_art_batch16 as B16
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD
OUT = os.path.join(B.ROOT, 'art/review/batch17'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); PALEBLUE = mix(BLUE, PAL['ivory'], 0.45)
TILE = mix(PAL['sky'], PAL['ivory'], 0.5); PATH = mix(PAL['lavender'], PAL['ivory'], 0.5); STONE = PAL['cream']
def water(L, draw, depth=20, c=BLUE): shape(L, c, draw, depth=depth, light=0.5, shade=0.2, shade_colour=(84, 156, 222))
def stone(L, draw, depth=24): shape(L, STONE, draw, depth=depth, shade=0.22, shade_colour=PAL['peach'])
def note(L, x, y, k, c=PAL['golden']):
    """One chunky music note whose head is centred on (x, y)."""
    shape(L, c, lambda d: (ell(d, x, y, 62 * k, 48 * k), rr(d, x + 34 * k, y - 190 * k, x + 66 * k, y + 6 * k, 14 * k), poly(d, [(x + 40 * k, y - 190 * k), (x + 150 * k, y - 150 * k), (x + 150 * k, y - 90 * k), (x + 40 * k, y - 130 * k)])), depth=max(4, 12 * k), **GOLD)
def fountain_L():
    L = layer()
    for x, top in ((232, 430), (372, 310), (512, 170), (652, 270), (792, 390)):                                          # five jets of different heights, like organ pipes
        water(L, lambda d: rr(d, x - 48, top, x + 48, 760, 46), 18); water(L, lambda d: ell(d, x, top + 10, 70, 56), 14, PALEBLUE)
    stone(L, lambda d: rr(d, 110, 720, 914, 940, 90), 40); water(L, lambda d: ell(d, 512, 730, 380, 62), 12); stone(L, lambda d: rr(d, 80, 690, 944, 760, 34), 12)
    for x in (232, 372, 512, 652, 792): water(L, lambda d: rr(d, x - 48, 640, x + 48, 740, 30), 10)
    return L
def waterslide_L():
    L = layer(); top = [(430 + 420 * t, 250 + 520 * t + 46 * math.sin(t * math.pi * 3)) for t in [i / 30 for i in range(31)]]
    stone(L, lambda d: ell(d, 720, 880, 250, 78), 20); water(L, lambda d: ell(d, 720, 868, 200, 50), 10)                  # the splash pool
    shape(L, ROSE, lambda d: poly(d, top + [(x, y + 120) for x, y in reversed(top)]), depth=24); water(L, lambda d: poly(d, top + [(x, y + 40) for x, y in reversed(top)]), 8, PALEBLUE)   # a curly chute with water running in it: nobody on it
    shape(L, PAL['golden'], lambda d: (rr(d, 210, 150, 244, 270, 12), rr(d, 436, 150, 470, 270, 12)), depth=8, **GOLD); shape(L, PAL['turquoise'], lambda d: poly(d, [(170, 170), (510, 170), (340, 56)]), depth=16)
    shape(L, PAL['lavender'], lambda d: poly(d, [(70, 960), (70, 780), (120, 780), (120, 620), (170, 620), (170, 440), (210, 440), (210, 260), (480, 260), (480, 960)]), depth=24)
    stone(L, lambda d: rr(d, 190, 240, 500, 296, 24), 10); return L
def pool_L():
    L = layer(); shape(L, ROSE, lambda d: ell(d, 512, 660, 460, 250), depth=50); shape(L, mix(ROSE, PAL['ivory'], 0.5), lambda d: ell(d, 512, 610, 430, 196), depth=14, shade=0.2)   # a soft pool wall
    water(L, lambda d: ell(d, 512, 620, 372, 150), 16); water(L, lambda d: rr(d, 476, 330, 548, 640, 34), 12); water(L, lambda d: ell(d, 512, 330, 150, 70), 16, PALEBLUE)             # a small fountain in the middle: empty pool
    stone(L, lambda d: ell(d, 512, 640, 70, 28), 8); return L
def drop_L():
    L = layer(); water(L, lambda d: (ell(d, 512, 600, 330, 340), poly(d, [(512, 70), (800, 440), (224, 440)])), 60); note(L, 470, 690, 1.5, PAL['ivory']); return L
def jet_L():
    L = layer(); note(L, 250, 400, 1.15); note(L, 700, 520, 1.0)
    water(L, lambda d: rr(d, 446, 300, 578, 860, 60), 24); water(L, lambda d: ell(d, 512, 290, 230, 130), 30, PALEBLUE); stone(L, lambda d: rr(d, 330, 800, 694, 950, 60), 30); return L
def ball_L():
    L = layer(); disc, d = new_mask(1024, 1024); ell(d, 512, 512, 440, 440); L.alpha_composite(toy(disc, PAL['ivory'], depth=70, shade=0.25, shade_colour=PAL['lavender']))
    for i, c in enumerate((ROSE, PAL['golden'], BLUE)): clipped(L, c, lambda d: d.pieslice(P(-100, -60, 1124, 1164), 30 + i * 120, 90 + i * 120, fill=255), disc, depth=40, shade=0.25)
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 552, 90, 80), depth=14, shade=0.2, shade_colour=PAL['lavender']); return L
def ring_L():
    L = layer(); ring, d = new_mask(1024, 1024); ell(d, 512, 512, 450, 360); ell(d, 512, 470, 210, 130, 0); L.alpha_composite(toy(ring, PAL['ivory'], depth=50, shade=0.25, shade_colour=PAL['lavender']))
    for a in range(0, 360, 60): clipped(L, ROSE, lambda d: d.pieslice(P(-200, -200, 1224, 1224), a, a + 30, fill=255), ring, depth=30, shade=0.25)
    return L
def potted_palm(img, x, base, k):
    B16.palm(img, x, base - 70 * k, k); shape(img, PAL['coral'], lambda d: poly(d, [(x - 60 * k, base - 90 * k), (x + 60 * k, base - 90 * k), (x + 44 * k, base), (x - 44 * k, base)]), shadow_at=(0, 5, 6, 0.16), depth=max(3, 10 * k))
def waterpark_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (190 / h, mix(PAL['sky'], PAL['ivory'], 0.7)), (1, PAL['ivory'])]); cloud(img, 520, 90, 0.45, 0.9)
    m, d = new_mask(w, h); d.rectangle(P(0, 290, w, h), fill=255); img.alpha_composite(solid(m, TILE))                                                               # the open tiled floor, kept plain
    shape(img, STONE, lambda d: d.rectangle(P(-10, 196, w + 10, 292), fill=255), depth=10, shade=0.2, shade_colour=PAL['peach']); shape(img, PAL['coral'], lambda d: rr(d, -20, 176, w + 20, 214, 16), shadow_at=(0, 5, 6, 0.14), depth=7)   # the low wall
    potted_palm(img, 110, 300, 0.6); potted_palm(img, 914, 300, 0.6)
    for i, x in enumerate(range(0, w, 64)): shape(img, (mix(PAL['turquoise'], PAL['ivory'], 0.5), mix(PAL['golden'], PAL['ivory'], 0.5), mix(PAL['lavender'], PAL['ivory'], 0.4), mix(ROSE, PAL['ivory'], 0.5))[i % 4], lambda d: rr(d, x + 4, 962, x + 60, 1002, 8), depth=4, shade=0.15)   # one row of pastel tiles
    m, d = new_mask(w, h); d.rectangle(P(0, 1006, w, h), fill=255); img.alpha_composite(solid(m, PATH)); B.finish(img, w, h, 'waterpark_bg')
def cover_waterpark(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.5, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 330, 600, PAL['ivory'], 0.5); cloud(img, 230, 140, 0.55, 0.95)
    m, d = new_mask(w, h); d.rectangle(P(0, 640, w, h), fill=255); img.alpha_composite(solid(m, TILE)); shape(img, STONE, lambda d: d.rectangle(P(-10, 560, w + 10, 650), fill=255), depth=10, shade=0.2, shade_colour=PAL['peach']); shape(img, PAL['coral'], lambda d: rr(d, -20, 540, w + 20, 580, 16), depth=7)
    potted_palm(img, 130, 700, 0.9); potted_palm(img, 900, 700, 0.9); stamp(img, T['waterpark_fountain'], 512, 560, 640)
    for x, y, k in ((300, 250, 0.42), (720, 200, 0.5), (600, 110, 0.36), (420, 130, 0.36)):                                                                          # notes in the spray; the duck of the brief is left out
        L = Image.new('RGBA', img.size); note(L, x, y, k); B.shadow(img, L.getchannel('A'), 0, 5, 6, 0.18); img.alpha_composite(L)
    stamp(img, T['obj_ball'], 200, 880, 150); stamp(img, T['obj_floatring'], 830, 890, 190)
    for x, y, r in [(880, 120, 14), (110, 380, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_musicalWaterPark')
D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'waterpark_fountain': fountain_L, 'waterpark_slide': waterslide_L, 'waterpark_pool': pool_L, 'waterpark_drop': drop_L, 'waterpark_go': lambda: B12.button_L(BLUE, PAL['golden'], PAL['ivory']), 'waterpark_jet': jet_L, 'obj_ball': ball_L, 'obj_floatring': ring_L}
FILES = {'cover_musicalWaterPark': ('musicalWaterPark', D + ' (fountain with five jets, notes, potted palms, ball, float ring; the duck is left out)'), 'waterpark_bg': ('musicalWaterPark', D + ' (sky, low wall, potted palms, plain tiled floor, one row of tiles, plain path)')}
FILES |= {n: ('musicalWaterPark', D + (BIG if n in ('waterpark_drop', 'waterpark_go', 'waterpark_jet') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 17 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch17.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    waterpark_bg(); cover_waterpark(T); contact_sheet()
