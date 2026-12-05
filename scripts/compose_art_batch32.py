#!/usr/bin/env python3
"""Artwork batch 32, CANDIDATES: the twelve pictures Space Station still needs (brief: art/specs/spaceStation-art.md);
its boots, star and flag already exist. Drawn here with Pillow/numpy in the approved palette; no generation service, no
downloads, no third-party art, no text, no numbers (the countdown is three shrinking dots). Space is soft lilac, never
black. Turquoise is pushed towards blue so it never melts into the mint backdrop; every cut-out is one connected piece
(the Earth rises from behind the moon's horizon, the dots sit on one pill). The five button pictures are drawn at
1024×1024 (the pipeline needs 1024), not 512. Writes art/review/batch32/<name>.png only.
Usage: python3 scripts/compose_art_batch32.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch32'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); TEAL = mix(PAL['turquoise'], BLUE, 0.45); MOON = mix(PAL['lavender'], PAL['ivory'], 0.45)
SPACE = mix(PAL['lavender'], PAL['ivory'], 0.35); PANEL = mix(BLUE, PAL['purple'], 0.25)

# ---------- things ----------
def rocket(L, cx=512, base=800, k=1.0, door=True):
    shape(L, ROSE, lambda d: (poly(d, [(cx - 150 * k, base - 120 * k), (cx - 250 * k, base), (cx - 150 * k, base)]), poly(d, [(cx + 150 * k, base - 120 * k), (cx + 250 * k, base), (cx + 150 * k, base)])), depth=20 * k)   # fins
    body, d = new_mask(1024, 1024); rr(d, cx - 150 * k, base - 520 * k, cx + 150 * k, base, 140 * k); L.alpha_composite(toy(body, TEAL, depth=50 * k))
    shape(L, ROSE, lambda d: (poly(d, [(cx, base - 700 * k), (cx + 150 * k, base - 440 * k), (cx - 150 * k, base - 440 * k)]), ell(d, cx, base - 450 * k, 150 * k, 50 * k)), depth=30 * k)   # coral nose
    shape(L, PAL['ivory'], lambda d: ell(d, cx, base - 360 * k, 64 * k, 64 * k), depth=14 * k, shade=0.2, shade_colour=PAL['lavender'])   # porthole
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: ell(d, cx, base - 360 * k, 44 * k, 44 * k), depth=8 * k, light=0.5)
    if door:
        shape(L, mix(PAL['purple'], PAL['lavender'], 0.5), lambda d: rr(d, cx - 60 * k, base - 230 * k, cx + 60 * k, base - 20 * k, 40 * k), depth=10 * k, light=0.1)   # the open doorway
        shape(L, mix(TEAL, PAL['ivory'], 0.3), lambda d: poly(d, [(cx + 60 * k, base - 230 * k), (cx + 120 * k, base - 250 * k), (cx + 120 * k, base - 40 * k), (cx + 60 * k, base - 20 * k)]), depth=8 * k)   # the door, swung open
def rocket_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: rr(d, 200, 790, 824, 900, 40), depth=30)                                  # the launch pad
    shape(L, PAL['golden'], lambda d: (rr(d, 260, 900, 300, 940, 10), rr(d, 724, 900, 764, 940, 10)), depth=8, **GOLD); rocket(L, base=800, k=1.0); return L
def orbit_L():
    L = layer()
    for x0 in (60, 704):                                                                                                         # two solar wings
        shape(L, PANEL, lambda d: rr(d, x0, 400, x0 + 260, 620, 24), depth=20, light=0.4)
        for i in range(1, 4): shape(L, mix(PANEL, PAL['ivory'], 0.3), lambda d: rr(d, x0 + i * 65 - 4, 400, x0 + i * 65 + 4, 620, 3), depth=2, shade=0.0)
    shape(L, PAL['golden'], lambda d: rr(d, 300, 490, 724, 530, 14), depth=10, **GOLD)                                        # the struts
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 510, 210, 210), depth=50, shade=0.25, shade_colour=PAL['lavender'])           # the round station
    shape(L, PAL['golden'], lambda d: (ell(d, 512, 300, 100, 60)), depth=16, **GOLD); shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, 512, 300, 60, 34), depth=8, **GOLD)   # the docking ring on top
    for x in (440, 584): shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: ell(d, x, 520, 40, 40), depth=8, light=0.5)   # two friendly windows
    shape(L, ROSE, lambda d: rr(d, 452, 620, 572, 650, 14), depth=6); return L
def moon_L():
    L = layer(); shape(L, mix(BLUE, PAL['ivory'], 0.15), lambda d: ell(d, 700, 380, 170, 170), depth=30, light=0.4)           # the Earth, rising behind the moon's edge
    shape(L, PAL['peach'], lambda d: (ell(d, 650, 320, 60, 40), ell(d, 760, 410, 50, 34)), depth=6, shade=0.1)
    shape(L, MOON, lambda d: (ell(d, 512, 700, 430, 220), rr(d, 82, 640, 942, 840, 60)), depth=50, shade=0.25, shade_colour=PAL['lavender'])   # the moon patch
    for x, y, r in ((300, 660, 70), (560, 740, 90), (780, 640, 55), (420, 800, 40)): shape(L, mix(MOON, PAL['purple'], 0.18), lambda d: ell(d, x, y, r, r * 0.45), depth=10, light=0.1, shade=0.2)
    return L
def countdown_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: rr(d, 110, 380, 914, 644, 132), depth=40)                                # one pill holding the dots
    for x, r in ((260, 110), (520, 80), (730, 52)): shape(L, PAL['golden'], lambda d: ell(d, x, 512, r, r), depth=r * 0.25, **GOLD)
    return L
def launch_L():
    L = layer(); rocket(L, cx=512, base=700, k=0.9, door=False)
    shape(L, PAL['golden'], lambda d: (ell(d, 512, 790, 150, 110), ell(d, 420, 830, 90, 70), ell(d, 604, 830, 90, 70)), depth=30, **GOLD)   # the flame puff, joined to the rocket
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: ell(d, 512, 790, 80, 60), depth=10, shade=0.1); return L
def dock_L():
    L = layer()
    for cx, c in ((380, PAL['lavender']), (644, mix(BLUE, PAL['ivory'], 0.2))):
        m, d = new_mask(1024, 1024); ell(d, cx, 512, 260, 260); ell(d, cx, 512, 95, 95, fill=0); L.alpha_composite(toy(m, c, depth=30))   # two chunky rings, overlapping
    return L
def float_L():
    L = layer(); w = PAL['ivory']
    shape(L, w, lambda d: (rr(d, 300, 330, 720, 760, 160), rr(d, 230, 500, 380, 700, 75)), depth=50, shade=0.25, shade_colour=PAL['lavender'])   # a puffy glove with its thumb
    for x in (390, 500, 610): shape(L, mix(w, PAL['lavender'], 0.25), lambda d: rr(d, x - 6, 360, x + 6, 520, 6), depth=2, shade=0.0)   # finger seams
    shape(L, PAL['golden'], lambda d: rr(d, 290, 740, 730, 860, 40), depth=24, **GOLD)                                        # the cuff
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(740, 330, 80)), depth=8, **GOLD); return rot(L, -12)                  # a little star touching the glove
def hop_L():
    L = layer(); c = mix(PAL['lavender'], PAL['purple'], 0.15)
    m, d = new_mask(1024, 1024); d.arc(P(292, 560, 732, 890), 25, 155, fill=255, width=86 * S); L.alpha_composite(toy(m, mix(BLUE, PAL['ivory'], 0.25), depth=14))   # a springy bounce curve under the heel
    shape(L, c, lambda d: (rr(d, 352, 150, 672, 560, 160), rr(d, 392, 420, 632, 720, 110), ell(d, 512, 700, 140, 150)), depth=40)   # one chunky boot print, toe to heel, no thin waist
    for y in (260, 370, 480, 650): shape(L, mix(c, PAL['ivory'], 0.35), lambda d: rr(d, 420, y, 604, y + 30, 14), depth=4, shade=0.0)   # tread lines
    return L
def helmet_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: ell(d, 512, 470, 340, 340), depth=60, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, mix(BLUE, PAL['purple'], 0.15), lambda d: ell(d, 512, 480, 230, 190), depth=24, light=0.55, shade=0.15)           # the visor
    shape(L, PAL['ivory'], lambda d: ell(d, 430, 420, 60, 34), depth=4, shade=0.0)
    shape(L, PAL['golden'], lambda d: rr(d, 220, 760, 804, 860, 46), depth=24, **GOLD); return L                              # the neck ring
def battery_L():
    L = layer(); shape(L, PAL['golden'], lambda d: rr(d, 440, 130, 584, 220, 26), depth=16, **GOLD)                           # terminal
    shape(L, PAL['lavender'], lambda d: rr(d, 300, 190, 724, 900, 90), depth=50)
    shape(L, PAL['golden'], lambda d: rr(d, 300, 640, 724, 900, 90), depth=30, **GOLD)                                        # a full charge band
    shape(L, PAL['ivory'], lambda d: poly(d, [(540, 300), (420, 500), (500, 500), (470, 620), (610, 420), (530, 420)]), depth=8, shade=0.15, shade_colour=PAL['lavender'])   # a bolt, no text
    return L
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

# ---------- scenery and cover ----------
def stars(img, pts):
    for x, y, r in pts: shape(img, PAL['ivory'], lambda d: poly(d, star_pts(x, y, r)), depth=2, shade=0.0)
def station_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['purple'], 0.15)), (0.2, SPACE), (1, PAL['ivory'])])
    stars(img, [(80, 60, 10), (240, 140, 7), (420, 50, 9), (590, 200, 7), (900, 90, 11), (980, 240, 7), (150, 250, 8), (700, 40, 6)])
    shape(img, PAL['peach'], lambda d: ell(d, 780, 170, 70, 70), depth=14, light=0.35)                                         # a ringed planet far away
    m, d = new_mask(w, h); d.arc(P(670, 140, 890, 200), 160, 380, fill=255, width=10 * S); img.alpha_composite(toy(m, PAL['golden'], depth=3, **GOLD))
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(SPACE, PAL['ivory'], 0.55)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.62)))   # plain strip
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'station_bg')
def cover_station(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['lavender'], PAL['purple'], 0.15)), (1, mix(PAL['lavender'], PAL['ivory'], 0.55))]); B.glow(img, 520, 480, 560, PAL['ivory'], 0.45)
    shape(img, MOON, lambda d: ell(d, 760, 260, 150, 150), depth=30, shade=0.2, shade_colour=PAL['lavender'])                    # the moon behind
    for x, y, r in ((700, 220, 30), (810, 300, 24)): shape(img, mix(MOON, PAL['purple'], 0.18), lambda d: ell(d, x, y, r, r), depth=6, light=0.1)
    stamp(img, T['station_orbit'], 640, 470, 460); stamp(img, rot(T['station_launch'], 35), 330, 640, 460)
    stars(img, [(120, 120, 14), (300, 90, 10), (940, 520, 12), (180, 860, 10), (880, 860, 12)])
    B.finish(img, w, h, 'cover_spaceStation')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'station_rocket': rocket_L, 'station_orbit': orbit_L, 'station_moon': moon_L, 'station_countdown': countdown_L, 'station_launch': launch_L,
          'station_dock': dock_L, 'station_float': float_L, 'station_hop': hop_L, 'obj_spacehelmet': helmet_L, 'obj_battery': battery_L}
BUTTONS = ('station_countdown', 'station_launch', 'station_dock', 'station_float', 'station_hop')
GAME = {n: 'spaceStation' for n in THINGS}
FILES = {'cover_spaceStation': ('spaceStation', D + ' (a toy rocket flying towards the station, the moon behind, soft lilac space)'),
         'station_bg': ('spaceStation', D + ' (soft lilac space, stars, a ringed planet in the top third, plain floor, plain strip)')}
FILES |= {n: (GAME[n], D + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 280; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 32 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch32.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    station_bg(); cover_station(T); contact_sheet()
