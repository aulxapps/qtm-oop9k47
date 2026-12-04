#!/usr/bin/env python3
"""Artwork batch 23, CANDIDATES: all twelve missing pictures of Snow Wonderland (brief:
art/specs/snowWonderland-art.md). Drawn here with Pillow/numpy in the approved palette; no generation service, no
downloads, no third-party art, no text. The snowman is the bare one of the brief (dot eyes and a smile in soft
purple, never coal black; no nose, hat or scarf); the mittens of snow_push are a pair of mittens, no arms or body.
The four button pictures are drawn at 1024×1024 (the pipeline needs 1024), not 512. Things are single subjects on
flat mint #8ED5A8 with no shadow. Writes art/review/batch23/<name>.png only.
Usage: python3 scripts/compose_art_batch23.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD
OUT = os.path.join(B.ROOT, 'art/review/batch23'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); ICE = mix(BLUE, PAL['lavender'], 0.4); SNOW = dict(shade=0.3, shade_colour=mix(ICE, PAL['ivory'], 0.25))
FIELD = mix(PAL['sky'], PAL['ivory'], 0.5); FIELD2 = mix(mix(PAL['sky'], PAL['lavender'], 0.4), PAL['ivory'], 0.45); PLUM = mix(PAL['purple'], B.SHADE, 0.35); TIMBER = mix(PAL['wood'], PAL['coral'], 0.25); CARROT = (244, 150, 70)
def snow(L, draw, depth=30): shape(L, PAL['ivory'], draw, depth=depth, **SNOW)
def snowman_L():
    L = layer(); snow(L, lambda d: ell(d, 512, 730, 245, 212), 60); snow(L, lambda d: ell(d, 512, 462, 190, 168), 50); snow(L, lambda d: ell(d, 512, 240, 140, 128), 40)   # three snowballs
    for x in (462, 562): shape(L, INK, lambda d: ell(d, x, 216, 17, 19), depth=3, light=0.6)
    for i in range(5): a = math.radians(30 + i * 30); shape(L, INK, lambda d: ell(d, 512 + 62 * math.cos(a), 256 + 44 * math.sin(a), 9, 9), depth=2)                    # a dotted smile; no nose, hat or scarf
    return L
def sledge_L():
    L = layer(); snow(L, lambda d: poly(d, [(60, 620), (500, 560), (960, 860), (960, 950), (60, 950)]), 40)                                                         # the top of a gentle slope
    m, d = new_mask(1024, 1024); d.line([P(170, 560), P(560, 520)], fill=255, width=44 * S); d.arc(P(480, 330, 720, 560), -60, 80, fill=255, width=44 * S); L.alpha_composite(toy(m, ROSE, depth=12))   # the runner, curled up at the front
    for x in (220, 330, 440): shape(L, TIMBER, lambda d: rr(d, x, 400, x + 40, 540, 16), depth=10)
    shape(L, mix(PAL['wood'], PAL['cream'], 0.25), lambda d: poly(d, [(150, 400), (600, 350), (620, 420), (160, 470)]), depth=20, shade=0.25); return L             # the seat: empty
def igloo_L():
    L = layer(); dome, d = new_mask(1024, 1024); d.pieslice(P(82, 190, 942, 1590), 180, 360, fill=255); L.alpha_composite(toy(dome, PAL['ivory'], depth=60, **SNOW))
    for i, y in enumerate(range(330, 890, 110)):
        clipped(L, mix(ICE, PAL['ivory'], 0.45), lambda d: d.rectangle(P(60, y, 964, y + 10), fill=255), dome, depth=2, light=0.0, shade=0.0)
        for x in range(90 + (i % 2) * 80, 964, 160): clipped(L, mix(ICE, PAL['ivory'], 0.45), lambda d: d.rectangle(P(x, y, x + 10, y + 110), fill=255), dome, depth=2, light=0.0, shade=0.0)   # snow blocks
    snow(L, lambda d: B.arch(d, 362, 560, 662, 890), 30); shape(L, mix(ICE, B.SHADE, 0.3), lambda d: B.arch(d, 412, 620, 612, 890), depth=14, light=0.15); snow(L, lambda d: rr(d, 60, 860, 964, 950, 44), 20); return L   # a round doorway
def snowball_L():
    L = layer(); snow(L, lambda d: (ell(d, 250, 830, 150, 90), ell(d, 130, 870, 90, 60)), 24); snow(L, lambda d: ell(d, 560, 530, 390, 390), 80)                    # the ball and the trail it leaves
    for a, r in ((200, 250), (240, 300), (280, 250)): 
        m, d = new_mask(1024, 1024); d.arc(P(560 - r, 530 - r, 560 + r, 530 + r), a, a + 44, fill=255, width=26 * S); L.alpha_composite(solid(blur(m, 0.8), mix(ICE, PAL['ivory'], 0.4), 0.9))   # "rolling" marks on the snow
    return L
def cloud_L():
    L = layer(); c = mix(PAL['lavender'], PAL['ivory'], 0.5)
    for x, y in ((320, 760), (512, 820), (704, 760)): snow(L, lambda d: ell(d, x, y, 60, 60), 14)                                                                   # three snowflakes still touching the cloud
    for x, y in ((320, 660), (512, 700), (704, 660)): snow(L, lambda d: rr(d, x - 22, y - 60, x + 22, y + 60, 20), 8)
    shape(L, c, lambda d: (ell(d, 300, 470, 220, 180), ell(d, 520, 340, 270, 240), ell(d, 740, 460, 210, 190), rr(d, 110, 440, 920, 660, 110)), depth=60, shade=0.25); return L
def mitten(L, cx, sx):
    shape(L, PAL['coral'], lambda d: (rr(d, cx - 150, 220, cx + 150, 700, 150), ell(d, cx - sx * 170, 520, 80, 110)), depth=50); shape(L, PAL['cream'], lambda d: rr(d, cx - 170, 640, cx + 170, 860, 60), depth=30, shade=0.22, shade_colour=PAL['peach'])
    for y in (700, 770): shape(L, mix(PAL['cream'], PAL['peach'], 0.5), lambda d: rr(d, cx - 150, y, cx + 150, y + 16, 8), depth=2, shade=0.0)
def push_L(): L = layer(); mitten(L, 350, 1); mitten(L, 674, -1); return L                                                                                           # a pair of mittens side by side, cuffs touching: no arms or body
def snowblock_L():
    L = layer(); snow(L, lambda d: poly(d, [(110, 420), (760, 420), (914, 280), (264, 280)]), 14); shape(L, mix(ICE, PAL['ivory'], 0.55), lambda d: poly(d, [(760, 420), (914, 280), (914, 760), (760, 900)]), depth=14, light=0.2, shade=0.2)
    snow(L, lambda d: rr(d, 110, 410, 770, 900, 30), 40); return L
def hat_L():
    L = layer(); shape(L, PLUM, lambda d: rr(d, 60, 760, 964, 900, 70), depth=30); shape(L, PLUM, lambda d: poly(d, [(250, 800), (774, 800), (800, 160), (224, 160)]), depth=50); shape(L, mix(PLUM, PAL['ivory'], 0.25), lambda d: ell(d, 512, 160, 288, 70), depth=14, shade=0.2)
    shape(L, ROSE, lambda d: rr(d, 232, 640, 792, 770, 30), depth=16); return L                                                                                    # a top hat in deep plum (never black) with a coral band
def scarf_L():
    L = layer()
    for x, low in ((300, 930), (560, 820)):
        tail, d = new_mask(1024, 1024); rr(d, x, 400, x + 200, low, 40); L.alpha_composite(toy(tail, ROSE, depth=30))
        for y in range(470, low, 130): clipped(L, PAL['cream'], lambda d: d.rectangle(P(x - 10, y, x + 210, y + 60), fill=255), tail, depth=8, shade=0.2, shade_colour=PAL['peach'])
        for i in range(4): shape(L, ROSE, lambda d: rr(d, x + 8 + i * 50, low - 20, x + 40 + i * 50, low + 44, 14), depth=6)                                           # fringe
    loop, d = new_mask(1024, 1024); rr(d, 130, 170, 894, 470, 150); L.alpha_composite(toy(loop, ROSE, depth=50))
    for x in range(200, 880, 170): clipped(L, PAL['cream'], lambda d: poly(d, [(x, 150), (x + 70, 150), (x + 30, 490), (x - 40, 490)]), loop, depth=8, shade=0.2, shade_colour=PAL['peach'])
    return L
def lantern_L():
    L = layer(); m, d = new_mask(1024, 1024); d.arc(P(372, 50, 652, 300), 180, 360, fill=255, width=40 * S); L.alpha_composite(toy(m, PAL['golden'], depth=10, **GOLD))
    shape(L, PAL['golden'], lambda d: (rr(d, 300, 200, 724, 300, 40), rr(d, 260, 830, 764, 950, 50)), depth=20, **GOLD); shape(L, mix(PAL['golden'], PAL['ivory'], 0.6), lambda d: rr(d, 300, 280, 724, 860, 50), depth=40, light=0.5, shade=0.2, shade_colour=PAL['amber'])   # warm glass, not see-through
    for x in (300, 480, 664): shape(L, PAL['golden'], lambda d: rr(d, x, 280, x + 60, 860, 24), depth=10, **GOLD)
    return L
def snowy_tree(img, x, base, r): shape(img, PAL['ivory'], lambda d: (ell(d, x, base - r * 0.9, r, r * 0.9), ell(d, x - r * 0.6, base - r * 0.4, r * 0.7, r * 0.6), ell(d, x + r * 0.6, base - r * 0.4, r * 0.7, r * 0.6)), depth=r * 0.2, **SNOW)
def flakes(img, pts):
    m, d = new_mask(img.size[0] // S, img.size[1] // S)
    for x, y, r in pts: ell(d, x, y, r, r)
    img.alpha_composite(solid(blur(m, 0.8), PAL['ivory'], 0.95))
def snow_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    shape(img, mix(FIELD2, PAL['ivory'], 0.4), lambda d: (ell(d, 250, 330, 420, 130), ell(d, 800, 340, 460, 150)), depth=20, shade=0.1)                                 # far hills
    for x, r in ((110, 90), (300, 60), (760, 70), (930, 96)): snowy_tree(img, x, 300, r)
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, FIELD)); edge, d = new_mask(w, h); d.rectangle(P(0, 290, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))   # the open snowfield, plain
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, FIELD2)); edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'snow_bg')
def cover_snow(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.2)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.6)), (1, PAL['ivory'])]); B.glow(img, 512, 360, 620, PAL['ivory'], 0.5)
    for x, r in ((120, 110), (900, 120), (720, 70)): snowy_tree(img, x, 600, r)
    m, d = new_mask(w, h); d.rectangle(P(0, 590, w, h), fill=255); img.alpha_composite(solid(m, FIELD)); stamp(img, T['snow_sledge'], 760, 760, 420); stamp(img, T['snow_snowman'], 360, 520, 700)
    shape(img, CARROT, lambda d: poly(d, [(362, 334), (362, 364), (286, 352)]), depth=5, shade=0.2, shade_colour=PAL['coral'])                                       # a carrot nose for the cover
    flakes(img, [(120, 150, 12), (300, 90, 9), (520, 200, 10), (700, 110, 12), (880, 260, 9), (620, 380, 8), (180, 400, 9), (940, 480, 10), (60, 560, 8), (800, 60, 8)])   # soft snow falling
    B.finish(img, w, h, 'cover_snowWonderland')
D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'snow_snowman': snowman_L, 'snow_sledge': sledge_L, 'snow_igloo': igloo_L, 'snow_snowball': snowball_L, 'snow_cloud': cloud_L, 'snow_push': push_L, 'snow_block': snowblock_L, 'obj_hat': hat_L, 'obj_scarf': scarf_L, 'obj_lantern': lantern_L}
FILES = {'cover_snowWonderland': ('snowWonderland', D + ' (snowman with a carrot nose, sledge, snowy trees, falling snow)'), 'snow_bg': ('snowWonderland', D + ' (pale sky, far hills, rounded snowy trees, plain snowfield, plain strip)')}
FILES |= {n: ('snowWonderland', D + (BIG if n in ('snow_snowball', 'snow_cloud', 'snow_push', 'snow_block') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 23 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch23.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    snow_bg(); cover_snow(T); contact_sheet()
