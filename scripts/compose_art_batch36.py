#!/usr/bin/env python3
"""Artwork batch 36, CANDIDATES: the ten non-character pictures Happy Farm still needs (brief: art/specs/happyFarm-art.md):
the sunny farmyard, a vegetable patch, five button pictures (milk pail with a drop, an open hand, a straw nest, a small
watering can, a smiling sun) and three farm things (a hay bundle, a basket, a seed packet with a picture only). The farm
animals are character art and are not drawn here. Drawn with Pillow/numpy in the approved palette; no generation
service, no downloads, no third-party art, no text, nothing dark or red (the barn is soft coral). Button pictures are
drawn at 1024×1024 (the pipeline needs 1024). Writes art/review/batch36/<name>.png only.
Usage: python3 scripts/compose_art_batch36.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud, hills
from compose_art_batch8 import layer, clipped, face, leaf, stalk, bloom, GREEN, LEAF, SOIL
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD
from compose_art_batch20 import hand_L
from compose_art_batch27 import can_L
OUT = os.path.join(B.ROOT, 'art/review/batch36'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); STRAW = mix(PAL['golden'], PAL['cream'], 0.3); STRAW2 = mix(PAL['golden'], PAL['wood'], 0.35)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

def farm_can_L():
    """Happy Farm's own watering can: turquoise with a little flower (not the castle's lavender can with a star)."""
    L = layer(); c = PAL['turquoise']
    shape(L, c, lambda d: poly(d, [(680, 520), (900, 280), (940, 320), (720, 600)]), depth=20, shade=0.25)
    shape(L, mix(c, PAL['ivory'], 0.4), lambda d: ell(d, 920, 300, 50, 70), depth=12, shade=0.2)
    shape(L, c, lambda d: rr(d, 220, 380, 740, 880, 90), depth=50, shade=0.25)
    m, d = new_mask(1024, 1024); d.arc(P(260, 160, 700, 560), 180, 360, fill=255, width=50 * S); L.alpha_composite(toy(m, mix(c, PAL['purple'], 0.2), depth=12))
    bloom(L, 480, 630, 0.9); return L
def field_L():
    L = layer(); shape(L, SOIL, lambda d: rr(d, 100, 290, 924, 910, 40), depth=40, shade=0.25)                                # one ploughed patch
    for y in (470, 600, 730): shape(L, mix(SOIL, PAL['wood'], 0.35), lambda d: rr(d, 170, y, 854, y + 50, 25), depth=10, light=0.2, shade=0.2)   # furrows
    for y in (450, 580, 710):
        for x in (260, 420, 600, 760): leaf(L, x, y, -60, 110); leaf(L, x, y, 240, 110)                                       # little sprouts
    shape(L, PAL['cream'], lambda d: (rr(d, 90, 280, 934, 320, 18), rr(d, 90, 880, 934, 920, 18), [rr(d, x, 240, x + 50, 950, 20) for x in (90, 340, 634, 884)]), depth=12, shade=0.22, shade_colour=PAL['peach'])   # a low fence, no scarecrow
    return L
def milking_L():
    L = layer(); m, d = new_mask(1024, 1024); d.arc(P(250, 160, 774, 640), 180, 360, fill=255, width=40 * S); L.alpha_composite(toy(m, PAL['golden'], depth=12, **GOLD))   # handle
    shape(L, mix(BLUE, PAL['ivory'], 0.45), lambda d: poly(d, [(220, 400), (804, 400), (740, 920), (284, 920)]), depth=44, shade=0.25, shade_colour=PAL['lavender'])   # the pail
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 400, 292, 64), depth=14, shade=0.15, shade_colour=PAL['lavender'])           # milk to the brim
    shape(L, PAL['ivory'], lambda d: (ell(d, 512, 250, 70, 70), poly(d, [(452, 220), (572, 220), (512, 100)])), depth=16, shade=0.2, shade_colour=PAL['lavender'])   # a drop above
    shape(L, PAL['ivory'], lambda d: rr(d, 498, 300, 526, 400, 14), depth=4, shade=0.1)                                         # joined to the milk
    return L
def nest_L():
    L = layer()
    for x, c in ((420, PAL['cream']), (600, mix(PAL['cream'], PAL['peach'], 0.35))): shape(L, c, lambda d: ell(d, x, 470, 110, 140), depth=30, shade=0.22, shade_colour=PAL['peach'])   # two eggs
    shape(L, STRAW2, lambda d: d.pieslice(P(110, 330, 914, 900), 0, 180, fill=255), depth=40, shade=0.25, shade_colour=PAL['amber'])
    for i in range(9):
        y = 600 + (i % 3) * 70; x0 = 170 + (i % 2) * 60
        m, d = new_mask(1024, 1024); d.arc(P(x0, y - 60, 1024 - x0, y + 80), 10, 170, fill=255, width=22 * S); clipped(L, STRAW, lambda dd: dd.bitmap((0, 0), m), Image.new('L', m.size, 255), depth=4, shade=0.1)
    shape(L, STRAW, lambda d: ell(d, 512, 615, 400, 50), depth=14, shade=0.2, shade_colour=PAL['amber']); return L                # the rim
def sun_L():
    L = layer(); cx = cy = 512; ray = mix(PAL['golden'], PAL['amber'], 0.45)
    for a in range(0, 360, 30): shape(L, ray, lambda d: ell(d, cx + 330 * math.cos(math.radians(a)), cy + 330 * math.sin(math.radians(a)), 66, 66), depth=14, shade=0.2)
    shape(L, ray, lambda d: ell(d, cx, cy, 330, 330), depth=10, shade=0.1)                                                     # joins the rays
    shape(L, PAL['golden'], lambda d: ell(d, cx, cy, 290, 290), depth=44, shade=0.25, shade_colour=PAL['amber']); face(L, cx, cy - 20, 2.6); return L
def hay_L():
    L = layer(); shape(L, STRAW2, lambda d: rr(d, 130, 300, 894, 860, 110), depth=50, shade=0.28, shade_colour=PAL['amber'])
    body, d = new_mask(1024, 1024); rr(d, 130, 300, 894, 860, 110)
    for y in range(360, 840, 70): clipped(L, STRAW, lambda dd: rr(dd, 160, y, 864, y + 18, 9), body, depth=3, shade=0.0)       # straw lines
    for x in (330, 694): shape(L, mix(PAL['lavender'], BLUE, 0.3), lambda d: rr(d, x - 28, 280, x + 28, 880, 20), depth=10, shade=0.2)   # two ties
    return L
def basket_L():
    L = layer(); w = mix(PAL['wood'], PAL['cream'], 0.3)
    m, d = new_mask(1024, 1024); d.arc(P(220, 130, 804, 760), 180, 360, fill=255, width=56 * S); L.alpha_composite(toy(m, PAL['wood'], depth=14, shade=0.25))   # handle
    body, d = new_mask(1024, 1024); poly(d, [(130, 450), (894, 450), (800, 900), (224, 900)]); L.alpha_composite(toy(body, w, depth=48, shade=0.28, shade_colour=PAL['wood']))
    for y in (540, 640, 740, 840): clipped(L, mix(w, PAL['wood'], 0.45), lambda d: rr(d, 100, y, 924, y + 26, 13), body, depth=4, shade=0.1)   # weave
    shape(L, mix(w, PAL['ivory'], 0.25), lambda d: rr(d, 110, 410, 914, 490, 40), depth=16, shade=0.2); return L
def seeds_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: rr(d, 250, 130, 774, 900, 50), depth=40, shade=0.22, shade_colour=PAL['lavender'])   # the packet
    shape(L, mix(PAL['ivory'], PAL['lavender'], 0.3), lambda d: poly(d, [(250, 200), (774, 200), (774, 240), (250, 240)]), depth=4, shade=0.0)   # the folded top
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.4), lambda d: rr(d, 300, 290, 724, 720, 40), depth=10, light=0.4, shade=0.1)      # the picture window
    stalk(L, [(512, 690), (512, 500)], 30); leaf(L, 512, 600, -40, 120); leaf(L, 512, 600, 220, 120); bloom(L, 512, 450, 0.75)
    for x in (400, 512, 624): shape(L, mix(PAL['wood'], PAL['cream'], 0.3), lambda d: ell(d, x, 800, 36, 24), depth=6, shade=0.2)   # three seeds below the picture
    return L

def farm_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.2, mix(PAL['sky'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    cloud(img, 200, 90, 0.8); cloud(img, 820, 120, 0.6)
    hills(img, w, 520, 190, seed=5, layers=2)
    barn = mix(PAL['coral'], PAL['peach'], 0.45)
    shape(img, barn, lambda d: (rr(d, 640, 150, 900, 290, 12), poly(d, [(620, 160), (770, 70), (920, 160)])), depth=14, shade=0.2)   # a soft coral barn
    shape(img, PAL['ivory'], lambda d: (rr(d, 730, 200, 810, 290, 8)), depth=6, shade=0.1); shape(img, PAL['cream'], lambda d: poly(d, [(735, 205), (805, 285), (795, 290), (730, 210)]), depth=2, shade=0.0)
    shape(img, PAL['cream'], lambda d: (rr(d, 0, 240, 560, 254, 6), rr(d, 0, 268, 560, 282, 6), [rr(d, x, 222, x + 16, 292, 6) for x in range(20, 560, 70)]), depth=4, shade=0.15, shade_colour=PAL['peach'])   # fence
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['mint'], PAL['golden'], 0.25)))   # plain grassy floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.6))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['wood'], PAL['ivory'], 0.55)))   # plain strip
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'farm_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'farm_field': field_L, 'farm_milking': milking_L, 'farm_hand': lambda: rot(hand_L(), -10), 'farm_nest': nest_L, 'farm_can': farm_can_L,
          'farm_sun': sun_L, 'obj_hay': hay_L, 'obj_basket': basket_L, 'obj_seeds': seeds_L}
BUTTONS = ('farm_milking', 'farm_hand', 'farm_nest', 'farm_can', 'farm_sun')
NOTE = {'farm_hand': ' (the open-hand drawing of batch 20, tilted)'}
FILES = {'farm_bg': ('happyFarm', D + ' (sky, soft coral barn, fence and rolling fields in the top third, plain grassy floor, plain strip)')}
FILES |= {n: ('happyFarm', D + NOTE.get(n, '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 5; cell = 260; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 36 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch36.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    farm_bg(); contact_sheet()
