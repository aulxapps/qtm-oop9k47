#!/usr/bin/env python3
"""Artwork batch 5: the round pictures (no characters) for Number Construction Site and Little Weather Scientist and
the three bins of Little Recycling Centre, as CANDIDATES. Drawn here with Pillow/numpy in the approved palette, reusing
the shapes of the batch 3 covers so cover and game match; no generation service, no downloads, no third-party art, no
text or numbers. Each is one connected subject on flat mint #8ED5A8 (the pipeline cuts it out).
Writes art/review/batch5/<name>.png only. Usage: python3 scripts/compose_art_batch5.py"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch2 as B2
import compose_art_batch3 as B3
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shadow, glow, shape, ell, rr, poly, cloud, SHADE
from compose_art_batch2 import waves, tile, sky_into, mint_canvas, GREEN, LEAF, SAND, SEA
B.OUT = os.path.join(B.ROOT, 'art/review/batch5')

def numcon_digger(): img = mint_canvas(); B3.digger(img, 190, 800, 1.2); B.finish(img, 1024, 1024, 'numcon_digger')
def numcon_block():
    img = mint_canvas(); shape(img, PAL['golden'], lambda d: rr(d, 112, 112, 912, 912, 110), depth=46, shade=0.3, shade_colour=PAL['coral'])     # plain: no letter, number or dots
    shape(img, mix(PAL['golden'], PAL['ivory'], 0.22), lambda d: rr(d, 212, 212, 812, 812, 70), depth=16, light=0.2, shade=0.18, shade_colour=PAL['amber']); B.finish(img, 1024, 1024, 'numcon_block')
B3.LIDS[2] = (156, 198, 80)                                 # the food bin's green, moved well away from the mint backdrop so the cut-out keeps it
def bin_picture(kind, name): img = mint_canvas(); B3.bin_(img, 512, 930, 2.05, kind); B.finish(img, 1024, 1024, name)
def hill(img, snowy=False):
    waves(img, 700, 60, PAL['white'] if snowy else mix(GREEN, PAL['ivory'], 0.15), 0.9, 0.55, shade=0.14 if snowy else 0.0, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))
    waves(img, 840, 20, (236, 244, 252) if snowy else GREEN, 2.6, 0.9, shade=0.0)
def grey_cloud(img, cx, cy, k):
    def puffs(d):
        for dx, dy, r in [(-95, 12, 52), (-40, -18, 68), (30, -30, 78), (95, 0, 58), (0, 22, 70), (-150, 30, 34), (150, 26, 36)]: ell(d, cx + dx * k, cy + dy * k, r * k, r * k * 0.86)
        rr(d, cx - 165 * k, cy + 10 * k, cx + 170 * k, cy + 62 * k, 26 * k)
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.45), puffs, shadow_at=(0, 8, 10, 0.16), depth=16, light=0.35, shade=0.25)                      # lavender rain clouds, never dark grey
def sunny(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.15), mix(PAL['sky'], PAL['ivory'], 0.7)); glow(img, 512, 360, 420, PAL['ivory'], 0.7)
    for a in range(0, 360, 30): shape(img, mix(PAL['golden'], PAL['ivory'], 0.2), lambda d: poly(d, [(512 + 200 * math.cos(math.radians(a - 7)), 360 + 200 * math.sin(math.radians(a - 7))), (512 + 290 * math.cos(math.radians(a)), 360 + 290 * math.sin(math.radians(a))), (512 + 200 * math.cos(math.radians(a + 7)), 360 + 200 * math.sin(math.radians(a + 7)))]), depth=4, shade=0.1)
    shape(img, PAL['golden'], lambda d: ell(d, 512, 360, 180, 180), depth=30, shade=0.25, shade_colour=PAL['amber'])
    eye = mix(SHADE, PAL['purple'], 0.3)                                                                                                             # a big smiling sun
    for ex in (452, 572): shape(img, eye, lambda d: ell(d, ex, 340, 15, 18), depth=2, light=0.5)
    m, d = new_mask(1024, 1024); d.arc(P(462, 350, 562, 440), 20, 160, fill=255, width=10 * S); img.alpha_composite(solid(m, eye, 0.95))
    for ex in (410, 614): shape(img, PAL['peach'], lambda d: ell(d, ex, 392, 24, 15), depth=2, shade=0.0)
    hill(img)
def rainy(img):
    sky_into(img, mix(PAL['lavender'], PAL['ivory'], 0.55), mix(PAL['sky'], PAL['ivory'], 0.7)); hill(img)
    shape(img, mix(SEA, PAL['ivory'], 0.2), lambda d: ell(d, 640, 880, 170, 34), depth=5, light=0.6)                                               # a puddle
    rnd = random.Random(3)
    for k in range(34):
        x, y = rnd.uniform(110, 920), rnd.uniform(430, 820); shape(img, mix(SEA, PAL['ivory'], 0.1), lambda d: (ell(d, x, y, 9, 11), poly(d, [(x - 8, y - 4), (x + 6, y - 30), (x + 8, y - 4)])), depth=2, light=0.5)
    grey_cloud(img, 330, 270, 1.35); grey_cloud(img, 700, 330, 1.15)
def snowy(img):
    sky_into(img, mix(PAL['lavender'], PAL['ivory'], 0.62), mix(PAL['sky'], PAL['ivory'], 0.8)); hill(img, snowy=True)
    for cy, r in ((800, 86), (680, 62), (590, 44)): shape(img, PAL['white'], lambda d: ell(d, 660, cy, r, r), shadow_at=(4, 6, 8, 0.14), depth=14, shade=0.2, shade_colour=mix(PAL['sky'], PAL['lavender'], 0.5))   # a small snowman
    eye = mix(SHADE, PAL['purple'], 0.3)
    for ex in (646, 676): shape(img, eye, lambda d: ell(d, ex, 582, 5, 6), depth=1)
    shape(img, PAL['coral'], lambda d: poly(d, [(660, 590), (704, 600), (660, 606)]), depth=2); shape(img, PAL['turquoise'], lambda d: rr(d, 616, 622, 706, 644, 10), depth=4)
    rnd = random.Random(5)
    for k in range(46):
        x, y, r = rnd.uniform(110, 920), rnd.uniform(120, 760), rnd.uniform(7, 14); m, d = new_mask(1024, 1024); ell(d, x, y, r, r); img.alpha_composite(solid(blur(m, 1), PAL['white'], 0.95))
    grey_cloud(img, 360, 230, 1.2)
def windy(img):
    sky_into(img, mix(PAL['sky'], PAL['ivory'], 0.3), mix(PAL['sky'], PAL['ivory'], 0.78)); hill(img)
    m, d = new_mask(1024, 1024); d.line([P(300, 800), P(316, 640), P(372, 520), P(470, 440)], fill=255, width=34 * S, joint='curve'); shadow(img, m, 4, 6, 6, 0.18); img.alpha_composite(toy(m, PAL['wood'], depth=6))   # a bent little tree
    shape(img, LEAF, lambda d: (ell(d, 560, 400, 170, 96), ell(d, 690, 430, 100, 60), ell(d, 450, 380, 90, 60)), shadow_at=(4, 8, 8, 0.18), depth=18)
    for y, x0, ln in [(250, 160, 420), (330, 520, 330), (560, 520, 380), (640, 180, 260)]:                                                             # wind lines
        m, d = new_mask(1024, 1024); d.arc(P(x0, y - 40, x0 + ln, y + 40), 200, 340, fill=255, width=12 * S); d.arc(P(x0 + ln - 70, y - 62, x0 + ln + 10, y - 2), 320, 170, fill=255, width=12 * S); img.alpha_composite(solid(blur(m, 0.6), PAL['white'], 0.9))
    rnd = random.Random(8)
    for k in range(9):
        x, y, a = rnd.uniform(520, 900), rnd.uniform(470, 760), rnd.uniform(0, 3.1); shape(img, rnd.choice([PAL['golden'], PAL['coral'], LEAF]), lambda d: poly(d, [(x - 26 * math.cos(a), y - 26 * math.sin(a)), (x - 10 * math.sin(a), y + 10 * math.cos(a)), (x + 26 * math.cos(a), y + 26 * math.sin(a)), (x + 10 * math.sin(a), y - 10 * math.cos(a))]), depth=2)
def obj_umbrella(): img = mint_canvas(); B3.umbrella(img, 512, 480, 360); B.finish(img, 1024, 1024, 'obj_umbrella')
def obj_kite(): img = mint_canvas(); B3.kite(img, 512, 270, 190); B.finish(img, 1024, 1024, 'obj_kite')
def obj_sunhat():
    img = mint_canvas(); straw = mix(SAND, PAL['golden'], 0.35)
    shape(img, straw, lambda d: ell(d, 512, 640, 430, 190), depth=26, shade=0.3, shade_colour=PAL['amber']); shape(img, mix(straw, PAL['ivory'], 0.15), lambda d: (ell(d, 512, 470, 250, 230), d.rectangle(P(262, 470, 762, 600), fill=255), ell(d, 512, 600, 250, 80)), depth=24, shade=0.28, shade_colour=PAL['amber'])
    shape(img, PAL['coral'], lambda d: (d.rectangle(P(262, 520, 762, 600), fill=255), ell(d, 512, 600, 250, 80), ell(d, 512, 520, 250, 80, 0)), depth=8)                                              # the ribbon
    shape(img, PAL['coral'], lambda d: (poly(d, [(700, 600), (800, 540), (810, 660)]), poly(d, [(700, 600), (790, 700), (700, 720)]), ell(d, 700, 606, 30, 30)), depth=6); B.finish(img, 1024, 1024, 'obj_sunhat')
def obj_mittens():
    img = mint_canvas()
    m, d = new_mask(1024, 1024); d.arc(P(330, 250, 694, 600), 180, 360, fill=255, width=14 * S); img.alpha_composite(toy(m, PAL['cream'], depth=3))                                                   # the cord that keeps the pair together
    for cx, flip, col in ((330, 1, PAL['lavender']), (694, -1, PAL['lavender'])):
        shape(img, col, lambda d: (rr(d, cx - 150, 380, cx + 150, 800, 140), ell(d, cx + flip * 150, 560, 70, 110)), depth=30, shade=0.3)
        shape(img, PAL['cream'], lambda d: rr(d, cx - 160, 760, cx + 160, 900, 40), depth=12, shade=0.2, shade_colour=PAL['peach'])
        shape(img, PAL['golden'], lambda d: poly(d, [(cx + 60 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.42), 560 + 60 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.42)) for i in range(10)]), depth=4, shade_colour=PAL['coral'])
    B.finish(img, 1024, 1024, 'obj_mittens')

FILES = {'numcon_digger': ('numberConstruction', 'drawn entirely in the script on flat mint (the digger of the batch 3 cover)'), 'numcon_block': ('numberConstruction', 'drawn entirely in the script on flat mint'),
         'weather_sunny': ('weatherScientist', 'drawn entirely in the script as a framed picture on flat mint'), 'weather_rainy': ('weatherScientist', 'drawn entirely in the script as a framed picture on flat mint'),
         'weather_snowy': ('weatherScientist', 'drawn entirely in the script as a framed picture on flat mint'), 'weather_windy': ('weatherScientist', 'drawn entirely in the script as a framed picture on flat mint'),
         'obj_sunhat': ('weatherScientist', 'drawn entirely in the script on flat mint'), 'obj_umbrella': ('weatherScientist', 'drawn entirely in the script on flat mint (the umbrella of the batch 3 cover)'),
         'obj_mittens': ('weatherScientist', 'drawn entirely in the script on flat mint'), 'obj_kite': ('weatherScientist', 'drawn entirely in the script on flat mint (the kite of the batch 3 cover)'),
         'recycling_paper': ('recyclingCentre', 'drawn entirely in the script on flat mint (a bin of the batch 3 cover)'), 'recycling_bottles': ('recyclingCentre', 'drawn entirely in the script on flat mint'), 'recycling_food': ('recyclingCentre', 'drawn entirely in the script on flat mint')}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 30)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 5 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch5.py - mint backdrops are cut out by the app pipeline', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(B.OUT, n + '.png')).convert('RGB'); im.thumbnail((cell - 16, cell - 16)); x, y = 12 + (i % cols) * cell, 40 + (i // cols) * (cell + 30)
        sheet.paste(im, (x, y)); d.text((x, y + cell - 12), n, fill=PAL['purple'])
    sheet.save(os.path.join(B.OUT, 'contact_sheet.png'), optimize=True); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    for k, f in dict(sunny=sunny, rainy=rainy, snowy=snowy, windy=windy).items(): tile('weather_' + k, f)
    B.shadow = B3.shadow = lambda *a, **k: None          # cut-outs stand on flat mint: no shadow may fall on the backdrop
    numcon_digger(); numcon_block()
    obj_sunhat(); obj_umbrella(); obj_mittens(); obj_kite()
    for kind, n in enumerate(('recycling_paper', 'recycling_bottles', 'recycling_food')): bin_picture(kind, n)
    contact_sheet()
