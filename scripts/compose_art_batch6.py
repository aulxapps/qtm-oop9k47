#!/usr/bin/env python3
"""Artwork batch 6: the ten things to sort in Little Recycling Centre, as CANDIDATES. Drawn here with Pillow/numpy in
the approved palette; no generation service, no downloads, no third-party art, no text. Each is one connected subject
on flat mint #8ED5A8 with no shadow on the backdrop and no colour close to mint (the pipeline cuts it out). Clean and
friendly: nothing dirty-looking. Writes art/review/batch6/<name>.png only. Usage: python3 scripts/compose_art_batch6.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch2 as B2
from compose_art_batch1 import PAL, S, P, mix, blur, new_mask, solid, toy, shape, ell, rr, poly, SHADE
from compose_art_batch2 import mint_canvas, SAND
B.OUT = os.path.join(B.ROOT, 'art/review/batch6')
GLASS = (150, 204, 240); YGREEN = (164, 200, 78); CARD = mix(PAL['wood'], PAL['cream'], 0.25)
def done(img, name): B.finish(img, 1024, 1024, name)
def rot(layer, angle, centre): return layer.rotate(angle, resample=Image.BICUBIC, center=P(*centre))
def newspaper():
    img = mint_canvas(); L = Image.new('RGBA', img.size)
    shape(L, mix(PAL['cream'], PAL['lavender'], 0.12), lambda d: rr(d, 210, 250, 850, 810, 30), depth=10, shade=0.2, shade_colour=PAL['lavender'])   # the folded back half
    shape(L, PAL['ivory'], lambda d: rr(d, 170, 210, 810, 770, 30), depth=12, shade=0.22, shade_colour=PAL['lavender'])
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, 220, 270, 470, 470, 16), depth=5)                                                    # a picture block and plain bars: no words
    bars = [(510, 280, 760), (510, 340, 720), (510, 400, 760), (220, 520, 760), (220, 580, 700), (220, 640, 760), (220, 700, 560)]
    for x0, y, x1 in bars: shape(L, mix(PAL['lavender'], PAL['ivory'], 0.2), lambda d: rr(d, x0, y, x1, y + 26, 10), depth=2, shade=0.1)
    img.alpha_composite(rot(L, 8, (512, 512))); done(img, 'obj_newspaper')
def bottle():
    img = mint_canvas(); shape(img, GLASS, lambda d: (rr(d, 352, 380, 672, 940, 90), rr(d, 446, 150, 578, 470, 40)), depth=30, light=0.55, shade=0.3)
    shape(img, mix(GLASS, PAL['ivory'], 0.55), lambda d: rr(d, 400, 470, 446, 860, 22), depth=4, light=0.3, shade=0.0)                                  # the shine of glass
    shape(img, PAL['golden'], lambda d: rr(d, 432, 100, 592, 190, 24), depth=8, shade_colour=PAL['coral']); done(img, 'obj_bottle')
def peel():
    img = mint_canvas(); y = (255, 214, 92)
    def flap(a, L=330, wdt=120):
        r = math.radians(a); cx, cy = 512, 470; ex, ey = cx + L * math.cos(r), cy + L * math.sin(r); nx, ny = -math.sin(r) * wdt, math.cos(r) * wdt
        return [(cx + nx * 0.6, cy + ny * 0.6), (cx + L * 0.55 * math.cos(r) + nx, cy + L * 0.55 * math.sin(r) + ny), (ex, ey), (cx + L * 0.55 * math.cos(r) - nx, cy + L * 0.55 * math.sin(r) - ny), (cx - nx * 0.6, cy - ny * 0.6)]
    for a in (40, 140, 90):
        shape(img, y, lambda d: (poly(d, flap(a)), ell(d, 512 + 330 * math.cos(math.radians(a)), 470 + 330 * math.sin(math.radians(a)), 44, 44)), depth=18, shade=0.26, shade_colour=PAL['amber'])
        shape(img, mix(y, PAL['ivory'], 0.55), lambda d: poly(d, flap(a, 250, 60)), depth=6, light=0.1, shade=0.12)                                      # the pale inside of the peel
    shape(img, y, lambda d: ell(d, 512, 430, 130, 110), depth=20, shade=0.25, shade_colour=PAL['amber']); shape(img, PAL['wood'], lambda d: rr(d, 484, 250, 540, 360, 20), depth=6); done(img, 'obj_peel')
def box():
    img = mint_canvas()
    shape(img, mix(CARD, PAL['wood'], 0.3), lambda d: poly(d, [(210, 400), (512, 300), (814, 400), (512, 500)]), depth=8, light=0.1, shade=0.2)       # the open top
    shape(img, CARD, lambda d: poly(d, [(210, 400), (512, 500), (512, 900), (210, 780)]), depth=14, shade=0.2); shape(img, mix(CARD, PAL['wood'], 0.25), lambda d: poly(d, [(512, 500), (814, 400), (814, 780), (512, 900)]), depth=14, shade=0.25)
    shape(img, mix(CARD, PAL['ivory'], 0.2), lambda d: poly(d, [(210, 400), (512, 300), (430, 190), (130, 290)]), depth=8, shade=0.18); shape(img, mix(CARD, PAL['ivory'], 0.2), lambda d: poly(d, [(512, 300), (814, 400), (900, 300), (600, 200)]), depth=8, shade=0.18)   # flaps
    shape(img, mix(PAL['cream'], PAL['ivory'], 0.3), lambda d: poly(d, [(340, 520), (392, 540), (392, 800), (340, 780)]), depth=3, shade=0.1); done(img, 'obj_box')                                    # a strip of tape
def jar():
    img = mint_canvas(); shape(img, GLASS, lambda d: (rr(d, 262, 330, 762, 930, 110), rr(d, 322, 250, 702, 400, 40)), depth=34, light=0.55, shade=0.28)
    shape(img, mix(GLASS, PAL['ivory'], 0.55), lambda d: rr(d, 320, 430, 372, 820, 26), depth=4, light=0.3, shade=0.0)
    shape(img, PAL['golden'], lambda d: rr(d, 290, 140, 734, 280, 40), depth=14, shade_colour=PAL['coral'])
    for y in (184, 222): shape(img, mix(PAL['golden'], PAL['amber'], 0.6), lambda d: rr(d, 300, y, 724, y + 12, 6), depth=2, light=0.1)
    done(img, 'obj_jar')
def core():
    img = mint_canvas(); shape(img, mix(PAL['cream'], PAL['ivory'], 0.3), lambda d: poly(d, [(380, 330), (644, 330), (580, 512), (644, 700), (380, 700), (444, 512)]), depth=16, shade=0.2, shade_colour=PAL['peach'])
    shape(img, (236, 120, 110), lambda d: (ell(d, 512, 310, 220, 110), ell(d, 512, 730, 230, 120)), depth=22, shade=0.28, shade_colour=PAL['coral'])   # what is left of the skin, top and bottom
    for sx in (480, 544): shape(img, PAL['wood'], lambda d: ell(d, sx, 512, 12, 22), depth=3)                                                           # two pips
    shape(img, PAL['wood'], lambda d: poly(d, [(498, 230), (530, 100), (566, 110), (534, 236)]), depth=6); shape(img, YGREEN, lambda d: poly(d, [(548, 150), (640, 80), (720, 110), (650, 190)]), depth=7); done(img, 'obj_core')
def envelope():
    img = mint_canvas(); L = Image.new('RGBA', img.size)
    shape(L, PAL['cream'], lambda d: rr(d, 150, 300, 874, 770, 34), depth=16, shade=0.22, shade_colour=PAL['peach'])
    shape(L, mix(PAL['cream'], PAL['ivory'], 0.55), lambda d: poly(d, [(170, 320), (854, 320), (512, 590)]), depth=8, light=0.2, shade=0.2, shade_colour=PAL['peach'])   # the flap
    m, d = new_mask(1024, 1024); d.line([P(170, 750), P(430, 540)], fill=255, width=6 * S); d.line([P(854, 750), P(594, 540)], fill=255, width=6 * S); L.alpha_composite(solid(blur(m, 0.6), PAL['peach'], 0.7))
    shape(L, PAL['coral'], lambda d: (ell(d, 484, 566, 34, 34), ell(d, 540, 566, 34, 34), poly(d, [(454, 580), (570, 580), (512, 650)])), depth=7); img.alpha_composite(rot(L, -6, (512, 530))); done(img, 'obj_envelope')   # a heart seal
def can():
    img = mint_canvas(); silver = mix(PAL['lavender'], PAL['ivory'], 0.62)
    shape(img, silver, lambda d: (ell(d, 512, 250, 220, 70), ell(d, 512, 860, 220, 70), d.rectangle(P(292, 250, 732, 860), fill=255)), depth=30, light=0.5, shade=0.3)
    shape(img, PAL['coral'], lambda d: (d.rectangle(P(292, 330, 732, 790), fill=255), ell(d, 512, 790, 220, 60), ell(d, 512, 330, 220, 60, 0)), depth=24, shade=0.28)
    shape(img, PAL['ivory'], lambda d: ell(d, 512, 560, 96, 96), depth=8, shade=0.15); shape(img, PAL['golden'], lambda d: poly(d, [(512 + r * math.cos(math.radians(-90 + i * 36)), 560 + r * math.sin(math.radians(-90 + i * 36))) for i, r in zip(range(10), [70, 30] * 5)]), depth=4, shade_colour=PAL['coral'])   # a star, not a brand
    shape(img, mix(silver, PAL['ivory'], 0.4), lambda d: ell(d, 512, 250, 190, 52), depth=6, light=0.2, shade=0.25); shape(img, silver, lambda d: rr(d, 480, 222, 590, 262, 18), depth=4); done(img, 'obj_can')
def leaves():
    img = mint_canvas()
    def leaf(cx, cy, L, wdt, ang, col):
        a = math.radians(ang); pts = [(cx + math.cos(a) * L * (t - 0.5) - math.sin(a) * wdt * math.sin(t * math.pi) * s, cy + math.sin(a) * L * (t - 0.5) + math.cos(a) * wdt * math.sin(t * math.pi) * s) for s in (1, -1) for t in ([i / 14 for i in range(15)] if s == 1 else [i / 14 for i in range(14, -1, -1)])]
        shape(img, col, lambda d: poly(d, pts), depth=10, shade=0.25, shade_colour=mix(col, PAL['coral'], 0.5))
        m, d = new_mask(1024, 1024); d.line([P(cx - math.cos(a) * L * 0.46, cy - math.sin(a) * L * 0.46), P(cx + math.cos(a) * L * 0.46, cy + math.sin(a) * L * 0.46)], fill=255, width=6 * S); img.alpha_composite(solid(blur(m, 0.6), mix(col, PAL['ivory'], 0.5), 0.8))
    for cx, cy, L, wdt, ang, col in [(380, 640, 520, 130, 20, PAL['golden']), (650, 650, 500, 124, -24, PAL['amber']), (512, 520, 520, 136, 80, YGREEN), (400, 470, 440, 112, -40, PAL['coral']), (640, 470, 430, 110, 36, (236, 196, 84)), (512, 700, 460, 120, 4, mix(PAL['amber'], PAL['coral'], 0.5))]: leaf(cx, cy, L, wdt, ang, col)
    done(img, 'obj_leaves')
def eggshell():
    img = mint_canvas(); shell = mix(PAL['cream'], PAL['ivory'], 0.45)
    def half(cx, cy, r, ang):
        L = Image.new('RGBA', img.size)
        def draw(d):
            d.pieslice(P(cx - r, cy - r * 1.15, cx + r, cy + r * 1.15), 0, 180, fill=255); n = 7; step = 2 * r / n
            poly(d, [(cx - r, cy)] + [(cx - r + step * (i + 0.5), cy - 70) if True else None for i in range(n) for _ in (0,)][:0] + sum([[(cx - r + step * i, cy), (cx - r + step * (i + 0.5), cy - 64)] for i in range(n)], []) + [(cx + r, cy)])
        shape(L, shell, draw, depth=22, shade=0.24, shade_colour=PAL['peach']); return rot(L, ang, (cx, cy))
    img.alpha_composite(half(400, 560, 230, 14)); img.alpha_composite(half(640, 610, 200, -18)); done(img, 'obj_eggshell')

FILES = {n: ('recyclingCentre', 'drawn entirely in the script on flat mint') for n in ('obj_newspaper', 'obj_bottle', 'obj_peel', 'obj_box', 'obj_jar', 'obj_core', 'obj_envelope', 'obj_can', 'obj_leaves', 'obj_eggshell')}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 30)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 6 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch6.py - mint backdrops are cut out by the app pipeline', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(B.OUT, n + '.png')).convert('RGB'); im.thumbnail((cell - 16, cell - 16)); x, y = 12 + (i % cols) * cell, 40 + (i // cols) * (cell + 30); sheet.paste(im, (x, y)); d.text((x, y + cell - 12), n, fill=PAL['purple'])
    sheet.save(os.path.join(B.OUT, 'contact_sheet.png'), optimize=True); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    for f in (newspaper, bottle, peel, box, jar, core, envelope, can, leaves, eggshell, contact_sheet): f()
