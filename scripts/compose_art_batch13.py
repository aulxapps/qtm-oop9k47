#!/usr/bin/env python3
"""Artwork batch 13: the six tool pictures of Ultimate Car Wash as CANDIDATES (brief: section B2 of
art/specs/alphabet-village-and-car-wash-remaining-art.md: one bold object, thick shapes, no thin parts, centred,
about 78% of the frame). Drawn here with Pillow/numpy in the approved palette; no generation service, no downloads,
no third-party art, no text. Single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch13/<name>.png only. Usage: python3 scripts/compose_art_batch13.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, new_mask, solid, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import star_pts, GOLD
OUT = os.path.join(B.ROOT, 'art/review/batch13'); BLUE = (112, 184, 240); ROSE = (236, 120, 110)
def tilt(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def soap_L():
    L = layer(); shape(L, PAL['coral'], lambda d: (rr(d, 300, 150, 470, 230, 34), rr(d, 400, 130, 624, 250, 44)), depth=16); shape(L, PAL['cream'], lambda d: rr(d, 452, 230, 572, 400, 30), depth=14, shade=0.22, shade_colour=PAL['peach'])
    body, d = new_mask(1024, 1024); rr(d, 270, 360, 754, 930, 110); L.alpha_composite(toy(body, BLUE, depth=50, light=0.5, shade=0.3)); shape(L, PAL['ivory'], lambda d: rr(d, 340, 520, 684, 820, 60), depth=14, shade=0.2, shade_colour=PAL['lavender'])
    for x, y, r in ((450, 640, 70), (570, 720, 52), (560, 590, 36)): shape(L, mix(BLUE, PAL['ivory'], 0.5), lambda d: ell(d, x, y, r, r), depth=r * 0.25, light=0.6, shade=0.15)   # a few bubbles
    return tilt(L, 7)
def sponge_L():
    L = layer(); body, d = new_mask(1024, 1024); rr(d, 112, 232, 912, 792, 130); L.alpha_composite(toy(body, PAL['golden'], depth=60, **GOLD))
    for sx in (-1, 1):                                                                                                # flat-on and symmetrical: it is also the scrubber under the finger
        for dx, y, r in ((250, 380, 44), (120, 520, 36), (270, 640, 40), (90, 340, 26), (150, 700, 24)): shape(L, mix(PAL['golden'], PAL['amber'], 0.7), lambda d: ell(d, 512 + sx * dx, y, r, r * 0.8), depth=6, light=0.0, shade=0.3, shade_colour=PAL['coral'])
    shape(L, mix(PAL['golden'], PAL['amber'], 0.7), lambda d: ell(d, 512, 512, 40, 32), depth=6, light=0.0, shade=0.3, shade_colour=PAL['coral']); return L
def nozzle_L():
    L = layer(); shape(L, PAL['cream'], lambda d: rr(d, 250, 800, 500, 930, 40), depth=16, shade=0.22, shade_colour=PAL['peach']); shape(L, PAL['turquoise'], lambda d: poly(d, [(290, 470), (480, 470), (460, 850), (270, 850)]), depth=30)
    shape(L, PAL['coral'], lambda d: rr(d, 470, 500, 580, 700, 40), depth=14); shape(L, PAL['turquoise'], lambda d: rr(d, 200, 290, 780, 520, 100), depth=44)
    shape(L, PAL['golden'], lambda d: poly(d, [(740, 290), (930, 220), (930, 590), (740, 520)]), depth=24, **GOLD); shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: rr(d, 896, 230, 944, 580, 20), depth=8, shade=0.2); return L
def blower_L():
    L = layer(); shape(L, mix(ROSE, PAL['purple'], 0.12), lambda d: poly(d, [(360, 520), (580, 520), (540, 940), (360, 940)]), depth=30); shape(L, PAL['cream'], lambda d: poly(d, [(680, 250), (940, 290), (940, 520), (680, 560)]), depth=24, shade=0.22, shade_colour=PAL['peach'])
    shape(L, ROSE, lambda d: ell(d, 470, 400, 330, 280), depth=60); shape(L, PAL['lavender'], lambda d: ell(d, 300, 400, 120, 150), depth=20); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.5), lambda d: ell(d, 300, 400, 60, 80), depth=8, shade=0.2)
    shape(L, PAL['golden'], lambda d: rr(d, 410, 640, 500, 760, 36), depth=10, **GOLD); return L
def cloth_L():
    L = layer(); sq, d = new_mask(1024, 1024); rr(d, 150, 180, 874, 880, 70); L.alpha_composite(toy(sq, PAL['lavender'], depth=40))
    clipped(L, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: poly(d, [(480, 180), (900, 180), (900, 600)]), sq, depth=18, shade=0.25)                    # the folded-over corner
    clipped(L, mix(PAL['lavender'], PAL['purple'], 0.18), lambda d: d.line([P(460, 170), P(890, 620)], fill=255, width=16 * S), sq, depth=4, light=0.0, shade=0.1)
    shape(L, PAL['golden'], lambda d: poly(d, [(380 + (150 if i % 2 == 0 else 52) * math.sin(i * math.pi / 4), 600 - (150 if i % 2 == 0 else 52) * math.cos(i * math.pi / 4)) for i in range(8)]), depth=12, **GOLD)   # a sparkle
    return tilt(L, -8)
def paintbucket_L():
    L = layer(); br = layer(); shape(br, PAL['golden'], lambda d: rr(d, 462, 40, 562, 420, 46), depth=20, **GOLD); shape(br, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 440, 360, 584, 470, 22), depth=12, shade=0.25)
    L.alpha_composite(br.rotate(-24, resample=Image.BICUBIC, center=P(512, 470)))                                                                              # the brush rests in the bucket
    shape(L, BLUE, lambda d: poly(d, [(170, 440), (854, 440), (760, 950), (264, 950)]), depth=46); shape(L, mix(BLUE, PAL['ivory'], 0.45), lambda d: ell(d, 512, 440, 372, 110), depth=16, shade=0.2)
    shape(L, PAL['cream'], lambda d: ell(d, 512, 446, 310, 78), depth=10, shade=0.2, shade_colour=PAL['peach']); shape(L, mix(BLUE, PAL['ivory'], 0.25), lambda d: rr(d, 250, 640, 774, 700, 26), depth=8, shade=0.15); return L
THINGS = {'obj_soap_bottle': soap_L, 'obj_sponge': sponge_L, 'obj_hose_nozzle': nozzle_L, 'obj_blower': blower_L, 'obj_polish_cloth': cloth_L, 'obj_paint_bucket': paintbucket_L}
FILES = {n: ('carWash', 'drawn entirely in the script') for n in THINGS}
def contact_sheet():
    names = list(FILES); cell = 300; sheet = Image.new('RGB', (len(names) * cell + 20, 40 + cell + 30), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 13 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch13.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell)); sheet.paste(im, (20 + i * cell, 40)); d.text((20 + i * cell, 40 + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT
    for n, f in THINGS.items(): cut(f(), n)
    contact_sheet()
