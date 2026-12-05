#!/usr/bin/env python3
"""Artwork batch 42, CANDIDATES: the eight non-character pictures Little Road Safety Town still needs (brief:
art/specs/roadSafetyTown-art.md): the toy-town scene, the pedestrian light showing the green walking person, a zebra
crossing, a gap between two parked cars, a bike helmet, a seatbelt clicking in, a soft cap and a bright vest. The
child and grown-up scenes are character art for the owner's art contributor; this script also writes the SAME light
showing the red standing person as a reference for road_redlight (art/handoff/reference_pedlight.png, not bundled).
Drawn with Pillow/numpy in the approved palette: no black, the "red" person is a soft coral; no text, no moving cars.
Writes art/review/batch42/<name>.png only.
Usage: python3 scripts/compose_art_batch42.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut, mint_canvas
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch42'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); ROSE = (236, 120, 110); WALK = (96, 190, 120); ROAD = mix(PAL['lavender'], PAL['ivory'], 0.15); STRIPE = PAL['ivory']

def person(L, cx, cy, k, c, walking):
    shape(L, c, lambda d: ell(d, cx, cy - 90 * k, 34 * k, 34 * k), depth=4, shade=0.1)                       # head
    shape(L, c, lambda d: rr(d, cx - 30 * k, cy - 50 * k, cx + 30 * k, cy + 40 * k, 16 * k), depth=4, shade=0.1)   # body
    if walking: shape(L, c, lambda d: (poly(d, [(cx - 20 * k, cy + 30 * k), (cx + 4 * k, cy + 30 * k), (cx - 30 * k, cy + 110 * k), (cx - 54 * k, cy + 104 * k)]), poly(d, [(cx - 4 * k, cy + 30 * k), (cx + 20 * k, cy + 30 * k), (cx + 56 * k, cy + 104 * k), (cx + 32 * k, cy + 110 * k)])), depth=3, shade=0.1)
    else: shape(L, c, lambda d: (rr(d, cx - 26 * k, cy + 30 * k, cx - 6 * k, cy + 112 * k, 9 * k), rr(d, cx + 6 * k, cy + 30 * k, cx + 26 * k, cy + 112 * k, 9 * k)), depth=3, shade=0.1)
def pedlight_L(green):
    L = layer(); shape(L, PAL['lavender'], lambda d: (rr(d, 482, 560, 542, 900, 24), rr(d, 400, 880, 624, 940, 26)), depth=16, shade=0.25)   # pole and foot
    shape(L, PAL['golden'], lambda d: rr(d, 352, 90, 672, 600, 60), depth=44, **GOLD)                         # the box
    for y, lit, col, walking in ((215, not green, ROSE, False), (470, green, WALK, True)):
        shape(L, mix(PAL['lavender'], PAL['purple'], 0.35) if lit else mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: ell(d, 512, y, 118, 118), depth=10, light=0.2, shade=0.15)
        person(L, 512, y + 6, 0.8, col if lit else mix(col, PAL['ivory'], 0.6), walking)
    return L
def zebra_L():
    L = layer(); body, d = new_mask(1024, 1024); rr(d, 90, 220, 934, 820, 60); L.alpha_composite(toy(body, ROAD, depth=30, shade=0.2))
    for x in range(150, 900, 140): clipped(L, STRIPE, lambda d: rr(d, x, 260, x + 90, 780, 14), body, depth=6, shade=0.1, shade_colour=PAL['lavender'])
    return L
def car(L, x, c):
    shape(L, c, lambda d: (rr(d, x - 170, 470, x + 170, 640, 60), rr(d, x - 100, 380, x + 100, 500, 60)), depth=40, shade=0.25)
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: rr(d, x - 74, 400, x + 74, 480, 26), depth=6, light=0.5)
    for wx in (x - 100, x + 100): shape(L, PAL['lavender'], lambda d: ell(d, wx, 650, 54, 54), depth=14, shade=0.25)
def gap_L():
    L = layer(); shape(L, ROAD, lambda d: rr(d, 60, 560, 964, 760, 50), depth=24, shade=0.2)                     # the road, joining both cars
    car(L, 230, mix(PAL['coral'], PAL['peach'], 0.4)); car(L, 794, mix(BLUE, PAL['ivory'], 0.25))
    return L
def helmet_L():
    L = layer(); c = PAL['turquoise']
    shape(L, c, lambda d: (d.pieslice(P(170, 240, 854, 900), 180, 360, fill=255), rr(d, 150, 540, 874, 620, 36)), depth=50, shade=0.25)
    for x in (330, 450, 574, 694): shape(L, mix(c, PAL['ivory'], 0.45), lambda d: rr(d, x - 22, 320, x + 22, 470, 20), depth=4, shade=0.1)   # vents
    m, d = new_mask(1024, 1024); d.line([P(330, 590), P(380, 760), P(512, 830), P(644, 760), P(694, 590)], fill=255, width=40 * S, joint='curve'); L.alpha_composite(toy(m, PAL['lavender'], depth=10))   # strap, fixed to the rim
    shape(L, PAL['golden'], lambda d: rr(d, 470, 806, 554, 856, 16), depth=6, **GOLD); return L
def seatbelt_L():
    L = layer(); shape(L, mix(BLUE, PAL['ivory'], 0.3), lambda d: poly(d, [(120, 160), (220, 120), (560, 520), (470, 590)]), depth=20, shade=0.2)   # the strap
    shape(L, PAL['golden'], lambda d: rr(d, 430, 480, 640, 640, 40), depth=24, **GOLD)                         # the tongue going in
    shape(L, PAL['lavender'], lambda d: rr(d, 560, 470, 900, 760, 60), depth=40, shade=0.25)                    # the buckle
    shape(L, mix(PAL['coral'], PAL['peach'], 0.4), lambda d: rr(d, 760, 560, 860, 680, 26), depth=10, shade=0.2)   # button
    for x, y, r in ((760, 360, 60), (880, 420, 36)): shape(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, r)), depth=6, **GOLD)
    shape(L, PAL['golden'], lambda d: (rr(d, 750, 400, 770, 480, 8), rr(d, 860, 440, 880, 480, 8)), depth=2, **GOLD); return L   # "click" sparkles, joined
def cap_L():
    L = layer(); c = PAL['peach']
    shape(L, c, lambda d: d.pieslice(P(220, 260, 804, 840), 180, 360, fill=255), depth=46, shade=0.25, shade_colour=PAL['coral'])
    shape(L, mix(c, PAL['coral'], 0.3), lambda d: poly(d, [(700, 520), (930, 560), (930, 610), (680, 600)]), depth=18, shade=0.2)   # the soft brim
    shape(L, mix(c, PAL['ivory'], 0.4), lambda d: ell(d, 512, 270, 34, 24), depth=6, shade=0.1)
    shape(L, mix(c, PAL['coral'], 0.15), lambda d: rr(d, 220, 520, 804, 600, 30), depth=12, shade=0.2); return L
def vest_L():
    L = layer(); c = mix(PAL['golden'], PAL['amber'], 0.35)
    shape(L, c, lambda d: poly(d, [(240, 160), (420, 160), (512, 360), (604, 160), (784, 160), (860, 330), (800, 900), (224, 900), (164, 330)]), depth=40, shade=0.25, shade_colour=PAL['amber'])
    body, d = new_mask(1024, 1024); poly(d, [(240, 160), (420, 160), (512, 360), (604, 160), (784, 160), (860, 330), (800, 900), (224, 900), (164, 330)])
    for y in (560, 720): clipped(L, PAL['ivory'], lambda d: rr(d, 140, y, 884, y + 60, 20), body, depth=8, light=0.6, shade=0.1)   # shiny stripes
    shape(L, mix(c, PAL['amber'], 0.3), lambda d: rr(d, 500, 360, 524, 900, 10), depth=3, shade=0.0); return L
def road_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.25, mix(PAL['sky'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    cloud(img, 200, 80, 0.7); cloud(img, 820, 60, 0.6)
    for x, c, top in ((90, PAL['peach'], 150), (300, PAL['lavender'], 120), (520, mix(PAL['turquoise'], PAL['ivory'], 0.3), 160), (740, PAL['cream'], 130), (940, mix(BLUE, PAL['ivory'], 0.4), 150)):
        shape(img, c, lambda d: (rr(d, x - 95, top, x + 95, 300, 10), poly(d, [(x - 105, top + 6), (x, top - 60), (x + 105, top + 6)])), depth=10, shade=0.15)   # little shops
        shape(img, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: rr(d, x - 50, top + 40, x + 50, top + 100, 10), depth=4, light=0.4)
        shape(img, mix(c, PAL['coral'], 0.25), lambda d: rr(d, x - 22, 240, x + 22, 300, 8), depth=3, shade=0.1)
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.55)))   # plain footpath
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), mix(PAL['lavender'], PAL['ivory'], 0.4), 0.9))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['peach'], PAL['ivory'], 0.55)))   # pavement
    for x in range(0, w, 128):
        for y in range(1000, h, 128): shape(img, mix(PAL['peach'], PAL['ivory'], 0.5), lambda d: rr(d, x + 4, y + 4, x + 124, y + 124, 10), depth=1, shade=0.0, light=0.04)   # very soft paving squares
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'road_bg')

THINGS = {'road_greenlight': lambda: pedlight_L(True), 'road_zebra': zebra_L, 'road_road': gap_L, 'road_helmet': helmet_L, 'road_seatbelt': seatbelt_L, 'road_cap': cap_L, 'road_bright': vest_L}
D = 'drawn entirely in the script'
FILES = {'road_bg': ('roadSafetyTown', D + ' (little shops and sky in the top band, plain footpath, softly paved strip)')}
FILES |= {n: ('roadSafetyTown', D + (' (the same light as art/handoff/reference_pedlight.png)' if n == 'road_greenlight' else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 4; cell = 260; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 42 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch42.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; ref = pedlight_L(False); B.shadow = real
    for n, L in T.items(): cut(L, n)
    img = mint_canvas(); img.alpha_composite(ref); img.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(os.path.join(B.ROOT, 'art/handoff/reference_pedlight.png'), optimize=True)
    road_bg(); contact_sheet()
