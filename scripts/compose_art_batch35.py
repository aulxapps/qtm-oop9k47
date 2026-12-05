#!/usr/bin/env python3
"""Artwork batch 35, CANDIDATES: the seven non-character pictures Squishy Monster Land still needs (brief:
art/specs/squishyMonsterLand-art.md): the candy meadow, four button pictures (an open hand, a tickling feather, a bouncy
spring, two arms hugging a heart) and two monster treats (a cookie, a wobbly pudding). The monsters themselves are
character art and are not drawn here. Drawn with Pillow/numpy in the approved palette; no generation service, no
downloads, no third-party art, no text, nothing dark or red. Button pictures are drawn at 1024×1024 (the pipeline needs
1024). Writes art/review/batch35/<name>.png only.
Usage: python3 scripts/compose_art_batch35.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch20 import hand_L
from compose_art_batch18 import feather_L
from compose_art_batch26 import heart_pts
OUT = os.path.join(B.ROOT, 'art/review/batch35'); NO = lambda *a, **k: None
PINK = (246, 150, 170); BUBBLE = mix(PINK, PAL['ivory'], 0.55); BLUE = (112, 184, 240); SKIN = dict(shade=0.24, shade_colour=PAL['coral'])
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

def spring_L(c=None, top=None, base=None):
    L = layer(); c = c or mix(PAL['lavender'], BLUE, 0.35); top = top or PINK; base = base or PAL['golden']
    shape(L, base, lambda d: rr(d, 290, 820, 734, 900, 36), depth=20, shade=0.25, shade_colour=PAL['amber'])          # base plate
    shape(L, mix(c, PAL['purple'], 0.3), lambda d: rr(d, 330, 200, 694, 820, 60), depth=10, light=0.1, shade=0.15)            # the coil's shadowed inside, so no gaps
    for i in range(6):                                                                                                         # the coil, bottom to top, each ring touching the next
        y = 780 - i * 100; shape(L, c, lambda d: ell(d, 512, y, 210, 62), depth=16, light=0.45, shade=0.25); shape(L, mix(c, PAL['purple'], 0.25), lambda d: ell(d, 512, y, 150, 30), depth=6, light=0.15, shade=0.1)   # solid ring, darker inside
        if i < 5: shape(L, c, lambda d: rr(d, 680, y - 110, 726, y + 10, 22), depth=8, shade=0.2)
    shape(L, top, lambda d: rr(d, 290, 150, 734, 230, 36), depth=20, shade=0.25, shade_colour=PAL['coral'])                   # top plate
    return L
def hug_L(heart=None):
    L = layer(); shape(L, heart or PINK, lambda d: poly(d, heart_pts(512, 420, 300)), depth=50, light=0.45, shade=0.3, shade_colour=PAL['coral'])
    shape(L, PAL['ivory'], lambda d: ell(d, 400, 300, 56, 34), depth=4, shade=0.0)
    for sx in (-1, 1):                                                                                                         # two arms coming up from below and folding round the heart
        m, d = new_mask(1024, 1024); d.line([P(512 + sx * 360, 900), P(512 + sx * 330, 640), P(512 + sx * 120, 560)], fill=255, width=130 * S, joint='curve')
        ell(d, 512 + sx * 360, 900, 65, 65); L.alpha_composite(toy(m, PAL['peach'], depth=30, **SKIN))
        shape(L, PAL['peach'], lambda d: ell(d, 512 + sx * 95, 560, 92, 78), depth=24, **SKIN)                                  # the hands, holding the heart
    return L
def cookie_L():
    L = layer(); dough = mix(PAL['golden'], PAL['wood'], 0.35); chip = mix(PAL['wood'], PAL['coral'], 0.35)
    body, d = new_mask(1024, 1024); poly(d, [(512 + (380 + 14 * math.sin(t * 7)) * math.cos(t), 512 + (380 + 14 * math.sin(t * 7)) * math.sin(t)) for t in [i * math.pi / 90 for i in range(180)]])
    L.alpha_composite(toy(body, dough, depth=50, shade=0.28, shade_colour=PAL['amber']))
    for x, y, r in ((380, 380, 50), (600, 330, 42), (690, 560, 52), (470, 620, 46), (330, 560, 36), (560, 480, 34), (520, 760, 38)):
        clipped(L, chip, lambda d: ell(d, x, y, r, r * 0.8), body, depth=10, light=0.3, shade=0.2)
    return L
def pudding_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: ell(d, 512, 830, 400, 80), depth=24)                                       # the plate
    body, d = new_mask(1024, 1024); poly(d, [(250, 810), (300, 420), (724, 420), (774, 810)]); ell(d, 512, 420, 212, 70); ell(d, 512, 810, 262, 50)
    L.alpha_composite(toy(body, PINK, depth=50, light=0.5, shade=0.3, shade_colour=PAL['coral']))
    shape(L, PAL['ivory'], lambda d: (ell(d, 512, 410, 230, 80), ell(d, 330, 470, 50, 70), ell(d, 470, 490, 44, 80), ell(d, 640, 480, 46, 66)), depth=20, shade=0.2, shade_colour=PAL['lavender'])   # cream dripping
    shape(L, mix(PINK, PAL['coral'], 0.4), lambda d: ell(d, 512, 300, 66, 66), depth=16, light=0.5)                            # a berry on top
    shape(L, mix(PINK, PAL['ivory'], 0.5), lambda d: (ell(d, 380, 640, 30, 80)), depth=4, shade=0.0); return L

def monster_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, BUBBLE), (0.18, mix(BUBBLE, PAL['ivory'], 0.5)), (1, PAL['ivory'])])
    cloud(img, 220, 110, 0.9); cloud(img, 800, 70, 0.7)
    for cx, r, c in ((120, 200, mix(PAL['lavender'], PAL['ivory'], 0.35)), (520, 240, mix(PAL['turquoise'], PAL['ivory'], 0.45)), (900, 210, mix(PINK, PAL['ivory'], 0.35))):
        shape(img, c, lambda d: ell(d, cx, 300, r, r * 0.7), depth=30, light=0.5, shade=0.15)                                     # round jelly hills
    for x, y in ((300, 230), (700, 210)): sparkle(img, x, y, 18, PAL['ivory'])
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PINK, PAL['ivory'], 0.62)))   # plain floor
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.62)))   # plain strip
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'monster_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
def monster_hand_L():
    L = hand_L(); shape(L, PINK, lambda d: rr(d, 290, 860, 740, 960, 46), depth=20, shade=0.25, shade_colour=PAL['coral']); return L   # a pink monster-land cuff
def hue(L, deg):
    """The same drawing in other colours (hue turned by deg), alpha untouched."""
    import numpy as np
    a = np.asarray(L).astype(np.float32); rgb = Image.fromarray(a[..., :3].astype(np.uint8)).convert('HSV'); h = np.asarray(rgb).copy()
    h[..., 0] = (h[..., 0].astype(int) + round(deg / 360 * 255)) % 256; out = np.asarray(Image.fromarray(h, 'HSV').convert('RGB'))
    return Image.fromarray(np.dstack([out, a[..., 3].astype(np.uint8)]), 'RGBA')
THINGS = {'monster_hand': monster_hand_L, 'monster_feather': lambda: hue(feather_L(), 70), 'monster_spring': spring_L, 'monster_hug': hug_L, 'obj_cookie': cookie_L, 'obj_pudding': pudding_L}
BUTTONS = ('monster_hand', 'monster_feather', 'monster_spring', 'monster_hug')
FILES = {'monster_bg': ('squishyMonsterLand', D + ' (bubble-gum sky, round jelly hills in the top third, plain floor, plain strip)')}
FILES |= {n: ('squishyMonsterLand', D + (' (reuses the open-hand drawing of batch 20)' if n == 'monster_hand' else ' (reuses the feather drawing of batch 18)' if n == 'monster_feather' else '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 4; cell = 280; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 160)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 35 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch35.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 120)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 160); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    monster_bg(); contact_sheet()
