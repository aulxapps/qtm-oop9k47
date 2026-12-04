#!/usr/bin/env python3
"""Artwork batch 22, CANDIDATES: the five non-character pictures of My Little Dragon (brief:
art/specs/myLittleDragon-art.md; the six dragon poses are the game's character and are NOT drawn, and the cover
leaves the dragon out) and all twelve missing pictures of Little Supermarket (brief:
art/specs/littleSupermarket-art.md). Drawn here with Pillow/numpy in the approved palette; the covers also place
approved, already bundled art, read only: obj_apple (both) and the approved Panda pose panda_wave (supermarket). No
generation service, no downloads, no third-party art, no text, labels, prices or logos. dragon_box, market_basket
and the two button pictures are drawn at 1024×1024 (the pipeline needs 1024), not the sizes of the briefs. Things
are single subjects on flat mint #8ED5A8 with no shadow.
Writes art/review/batch22/<name>.png only. Usage: python3 scripts/compose_art_batch22.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch8 as B8
import compose_art_batch11 as B11
import compose_art_batch16 as B16
import compose_art_batch17 as B17
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch22'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); BERRY = (232, 84, 92); ORANGE = (250, 160, 66); CRUST = (222, 160, 96); DARKLEAF = B16.DARKLEAF
WHITE = dict(shade=0.28, shade_colour=PAL['lavender']); DEN = mix(mix(PAL['cream'], PAL['lavender'], 0.3), PAL['ivory'], 0.3); FLOORC = mix(PAL['cream'], PAL['peach'], 0.18); RUG = mix(ROSE, PAL['ivory'], 0.55)
MINTY = mix(PAL['mint'], PAL['ivory'], 0.5); SHELF = mix(PAL['lavender'], PAL['ivory'], 0.55)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def smaller(f, size=900):
    def g(): L = layer(); stamp(L, f(), 512, 512, size, drop=False); return L
    return g
def leafy(L, x, y, rx, ry, deg=0):
    p = layer(); shape(p, DARKLEAF, lambda d: ell(d, x, y, rx, ry), depth=max(4, ry * 0.3), light=0.1); L.alpha_composite(p.rotate(deg, resample=Image.BICUBIC, center=P(x, y)))

# ---------- My Little Dragon ----------
def box_L():
    L = layer(); shape(L, mix(PAL['turquoise'], B.SHADE, 0.2), lambda d: poly(d, [(150, 420), (874, 420), (820, 190), (204, 190)]), depth=24, light=0.2)                # the open lid, standing behind
    shape(L, mix(PAL['turquoise'], B.SHADE, 0.35), lambda d: rr(d, 150, 380, 874, 560, 30), depth=14, light=0.1); shape(L, PAL['turquoise'], lambda d: rr(d, 110, 470, 914, 930, 60), depth=50)   # empty inside, then the front
    shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.4), lambda d: rr(d, 90, 440, 934, 530, 40), depth=14, shade=0.2)
    for x in (110, 814): shape(L, PAL['golden'], lambda d: (rr(d, x, 830, x + 100, 930, 30), rr(d, x, 470, x + 100, 560, 30)), depth=10, **GOLD)                         # gold corners
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 720, 90)), depth=12, **GOLD); return L
def moon_L():
    L = layer(); m, d = new_mask(1024, 1024); ell(d, 470, 540, 400, 400); ell(d, 470 + 236, 540 - 96, 300, 300, 0); L.alpha_composite(toy(m, PAL['cream'], depth=50, shade=0.3, shade_colour=PAL['golden']))
    B8.face(L, 250, 560, 1.2); shape(L, PAL['golden'], lambda d: poly(d, star_pts(760, 330, 150)), depth=20, **GOLD); return L                                           # a smiling crescent and one star resting on it
def block_L(): return B11.block_L(mix(PAL['wood'], PAL['cream'], 0.25))
def heart(img, cx, cy, r, c=ROSE): shape(img, c, lambda d: (ell(d, cx - r * 0.48, cy - r * 0.36, r * 0.54, r * 0.54), ell(d, cx + r * 0.48, cy - r * 0.36, r * 0.54, r * 0.54), poly(d, [(cx - r * 0.98, cy - r * 0.14), (cx + r * 0.98, cy - r * 0.14), (cx, cy + r * 0.98)])), shadow_at=(0, 5, 6, 0.16), depth=max(4, r * 0.16))
def round_window(img, cx, cy, r):
    shape(img, PAL['wood'], lambda d: ell(d, cx, cy, r, r), shadow_at=(0, 8, 10, 0.18), depth=14); m, d = new_mask(img.size[0] // S, img.size[1] // S); ell(d, cx, cy, r * 0.8, r * 0.8)
    pane = vgrad(img.size[0] // S, img.size[1] // S, [(0, mix(PAL['sky'], PAL['ivory'], 0.45)), (1, PAL['ivory'])]); pane.putalpha(m); img.alpha_composite(pane)
def dragon_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(DEN, PAL['ivory'], 0.3)), (300 / h, DEN), (1, DEN)]); round_window(img, 512, 170, 120)
    m, d = new_mask(w, h); d.rectangle(P(0, 880, w, h), fill=255); img.alpha_composite(solid(m, FLOORC)); shape(img, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, -20, 862, w + 20, 896, 14), shadow_at=(0, 4, 6, 0.12), depth=6, shade=0.15)   # skirting
    shape(img, RUG, lambda d: rr(d, 70, 900, 954, 1250, 150), shadow_at=(0, 5, 8, 0.12), depth=4, light=0.0, shade=0.0); B.finish(img, w, h, 'dragon_bg')                # the soft rug, plain
def cover_dragon(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(DEN, PAL['ivory'], 0.35)), (0.6, DEN), (1, DEN)]); B.glow(img, 512, 380, 620, PAL['ivory'], 0.55); round_window(img, 230, 220, 130)
    m, d = new_mask(w, h); d.rectangle(P(0, 700, w, h), fill=255); img.alpha_composite(solid(m, FLOORC)); shape(img, RUG, lambda d: ell(d, 512, 880, 470, 130), depth=8, shade=0.12)
    stamp(img, T['dragon_box'], 560, 560, 520); stamp(img, B17.ball_L(), 230, 800, 230); B.place(img, B.cut_out('Objects/obj_apple.png', 200), 840, 900); heart(img, 600, 190, 70)   # the dragon itself is the game's character and is left out
    for x, y, r in [(820, 250, 14), (420, 120, 12), (110, 480, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_myLittleDragon')

# ---------- Little Supermarket ----------
def basket_L():
    L = layer(); body, d = new_mask(1024, 1024); poly(d, [(90, 420), (934, 420), (850, 930), (174, 930)]); L.alpha_composite(toy(body, PAL['turquoise'], depth=50))
    for x in range(180, 900, 110): clipped(L, mix(PAL['turquoise'], B.SHADE, 0.22), lambda d: rr(d, x, 520, x + 46, 860, 22), body, depth=6, light=0.1, shade=0.1)        # slots
    shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.4), lambda d: rr(d, 60, 380, 964, 480, 46), depth=18, shade=0.2)
    m, d = new_mask(1024, 1024); d.arc(P(250, 330, 774, 760), 15, 165, fill=255, width=46 * S); L.alpha_composite(toy(m, PAL['cream'], depth=12, shade=0.22, shade_colour=PAL['peach'])); return L   # the handle, folded down
def till_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: rr(d, 130, 480, 894, 930, 70), depth=50); shape(L, PAL['lavender'], lambda d: poly(d, [(210, 500), (814, 500), (740, 200), (284, 200)]), depth=40)
    shape(L, mix(BLUE, PAL['ivory'], 0.6), lambda d: poly(d, [(320, 440), (704, 440), (660, 260), (364, 260)]), depth=10, light=0.4, shade=0.15, shade_colour=BLUE)       # a blank screen
    shape(L, PAL['golden'], lambda d: ell(d, 512, 640, 110, 110), depth=30, **GOLD); shape(L, mix(PAL['lavender'], B.SHADE, 0.2), lambda d: rr(d, 190, 800, 834, 880, 30), depth=10, light=0.15); shape(L, PAL['cream'], lambda d: rr(d, 452, 822, 572, 858, 16), depth=5, shade=0.2, shade_colour=PAL['peach']); return L
def orange_L():
    L = layer(); shape(L, ORANGE, lambda d: ell(d, 512, 560, 400, 390), depth=70, shade=0.25, shade_colour=PAL['coral']); shape(L, mix(ORANGE, PAL['coral'], 0.6), lambda d: ell(d, 512, 220, 40, 24), depth=4, light=0.0); leafy(L, 620, 170, 130, 60, -20); return L
def grapes_L():
    L = layer(); g = mix(PAL['lavender'], PAL['purple'], 0.35); shape(L, PAL['wood'], lambda d: rr(d, 484, 60, 540, 260, 24), depth=10); leafy(L, 660, 170, 150, 80, -15)
    for row, n in enumerate((4, 3, 3, 2, 1)):
        for i in range(n): x = 512 + (i - (n - 1) / 2) * 190; y = 320 + row * 140; shape(L, g, lambda d: ell(d, x, y, 112, 112), depth=26, light=0.45, shade=0.3)
    return L
def bread_L():
    L = layer(); body, d = new_mask(1024, 1024); rr(d, 90, 400, 934, 860, 150); ell(d, 512, 430, 400, 230); L.alpha_composite(toy(body, CRUST, depth=60, shade=0.26, shade_colour=mix(PAL['wood'], PAL['coral'], 0.4)))
    for x in (300, 470, 640): clipped(L, PAL['cream'], lambda d: poly(d, [(x, 300), (x + 90, 300), (x + 170, 520), (x + 80, 520)]), body, depth=8, shade=0.2, shade_colour=PAL['peach'])   # three scores
    return L
def milk_L():
    L = layer(); shape(L, BLUE, lambda d: rr(d, 402, 60, 622, 210, 40), depth=20, light=0.5, shade=0.22); body, d = new_mask(1024, 1024); rr(d, 300, 330, 724, 950, 90); poly(d, [(300, 420), (724, 420), (612, 180), (412, 180)])
    L.alpha_composite(toy(body, PAL['ivory'], depth=50, **WHITE)); clipped(L, BLUE, lambda d: d.rectangle(P(250, 560, 780, 780), fill=255), body, depth=14, light=0.4, shade=0.2); clipped(L, PAL['ivory'], lambda d: ell(d, 512, 670, 90, 76), body, depth=8, **WHITE); return L   # a plain band, no words
def honey_L():
    L = layer(); dip = layer(); shape(dip, PAL['wood'], lambda d: rr(d, 486, 40, 538, 500, 22), depth=12); shape(dip, mix(PAL['wood'], PAL['golden'], 0.4), lambda d: ell(d, 512, 110, 76, 96), depth=20)
    for y in (70, 110, 150): shape(dip, PAL['wood'], lambda d: rr(d, 440, y, 584, y + 12, 6), depth=2, light=0.1)
    L.alpha_composite(dip.rotate(-26, resample=Image.BICUBIC, center=P(512, 480)))                                                                                   # the dipper resting in the pot
    shape(L, PAL['golden'], lambda d: ell(d, 512, 660, 370, 300), depth=70, **GOLD); shape(L, PAL['amber'], lambda d: rr(d, 250, 370, 774, 480, 50), depth=20, shade=0.25, shade_colour=PAL['coral'])
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: (rr(d, 300, 440, 420, 620, 56), rr(d, 560, 440, 660, 560, 48)), depth=12, shade=0.2, shade_colour=PAL['amber']); return L   # two soft drips
def tomato_L():
    L = layer(); shape(L, BERRY, lambda d: ell(d, 512, 580, 420, 370), depth=70, shade=0.28); shape(L, mix(BERRY, PAL['ivory'], 0.5), lambda d: ell(d, 350, 440, 70, 50), depth=10, shade=0.0)
    for a in range(0, 360, 72): leafy(L, 512 + 110 * math.cos(math.radians(a)), 250 + 60 * math.sin(math.radians(a)), 110, 44, -a)
    shape(L, DARKLEAF, lambda d: rr(d, 484, 130, 540, 260, 24), depth=8, light=0.1); return L
def corn_L():
    L = layer(); cob, d = new_mask(1024, 1024); rr(d, 330, 70, 694, 900, 180); L.alpha_composite(toy(cob, (255, 214, 92), depth=60, shade=0.26, shade_colour=PAL['amber']))
    for r in range(11):
        for c in range(4): clipped(L, mix((255, 214, 92), PAL['amber'], 0.45), lambda d: ell(d, 390 + c * 82 + (r % 2) * 20, 130 + r * 68, 30, 24), cob, depth=5, light=0.3, shade=0.15)   # kernels
    for sx in (-1, 1): p = layer(); shape(p, DARKLEAF, lambda d: poly(d, [(512 + sx * 60, 940), (512 + sx * 260, 880), (512 + sx * 300, 420), (512 + sx * 170, 600)]), depth=24, light=0.1); L.alpha_composite(p)
    shape(L, DARKLEAF, lambda d: ell(d, 512, 900, 200, 70), depth=20, light=0.1); return L
def cheese_L():
    L = layer(); c = (255, 208, 96); shape(L, mix(c, PAL['amber'], 0.45), lambda d: poly(d, [(110, 620), (914, 400), (914, 800), (110, 900)]), depth=30, shade=0.25, shade_colour=PAL['coral']); shape(L, c, lambda d: poly(d, [(110, 620), (914, 400), (560, 250)]), depth=24, **GOLD)   # a wedge
    for x, y, r in ((420, 720, 60), (640, 640, 44), (780, 720, 54), (260, 760, 40), (560, 800, 30)): shape(L, mix(c, PAL['coral'], 0.5), lambda d: ell(d, x, y, r, r * 0.8), depth=8, light=0.0, shade=0.3, shade_colour=PAL['coral'])
    return L
def market_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['cream'], PAL['ivory'], 0.35)), (430 / h, mix(PAL['cream'], PAL['peach'], 0.38)), (1, mix(PAL['cream'], PAL['peach'], 0.38))])   # a warm cream wall, deep enough for white cards to show on it
    shape(img, mix(PAL['wood'], PAL['cream'], 0.35), lambda d: rr(d, 50, 430, 974, 1020, 30), shadow_at=(0, 8, 12, 0.16), depth=14, shade=0.2); m, d = new_mask(w, h); rr(d, 84, 462, 940, 990, 16); img.alpha_composite(solid(m, SHELF))   # the shelf unit, its back plain
    for y in (716, 958): shape(img, mix(PAL['wood'], PAL['cream'], 0.3), lambda d: rr(d, 84, y, 940, y + 34, 10), shadow_at=(0, 5, 6, 0.14), depth=7)                    # two plain shelves: nothing on them
    m, d = new_mask(w, h); d.rectangle(P(0, 1150, w, h), fill=255); img.alpha_composite(solid(m, MINTY)); lines, d = new_mask(w, h)
    for y in range(1150, h, 128): d.rectangle(P(0, y, w, y + 4), fill=255)
    for j, y in enumerate(range(1150, h, 128)):
        for x in range((j % 2) * 128, w, 256): d.rectangle(P(x, y, x + 4, y + 128), fill=255)
    img.alpha_composite(solid(blur(lines, 0.6), PAL['cream'], 0.8)); B.finish(img, w, h, 'market_bg')                                                                # mint floor with cream lines
def cover_market(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['cream'], PAL['ivory'], 0.35)), (0.6, mix(PAL['cream'], PAL['peach'], 0.15)), (1, PAL['ivory'])]); B.glow(img, 512, 380, 620, PAL['ivory'], 0.55)
    for i, x in enumerate(range(-20, w + 40, 130)): shape(img, (ROSE, PAL['cream'])[i % 2], lambda d: (d.rectangle(P(x, 0, x + 130, 110), fill=255), ell(d, x + 65, 110, 65, 44)), depth=10, shade=0.18)   # a striped awning
    B.place(img, B.cut_out('Characters/panda_wave.png', 520), 330, 800)                                                                                             # the approved Panda, read only, behind the counter
    B.wood_front(img, 720, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 690, w + 20, 750, 20), shadow_at=(0, 8, 10, 0.2), depth=10)
    for n, x, y, s in (('obj_bread', 640, 560, 170), ('obj_orange', 760, 520, 150), ('obj_grapes', 860, 560, 160)): stamp(img, T[n], x, y, s, drop=False)
    stamp(img, T['market_basket'], 750, 640, 360)
    for x, y, r in [(560, 250, 14), (900, 300, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_littleSupermarket')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source: the pipeline needs 1024)'
THINGS = {'dragon_box': box_L, 'dragon_moon': moon_L, 'obj_block': block_L, 'market_basket': basket_L, 'market_till': till_L, 'obj_orange': orange_L, 'obj_grapes': smaller(grapes_L, 940), 'obj_bread': bread_L, 'obj_milk': milk_L,
          'obj_honey': honey_L, 'obj_tomato': tomato_L, 'obj_corn': corn_L, 'obj_cheese': cheese_L}
DRAGON = ('dragon_box', 'dragon_moon', 'obj_block')
FILES = {'cover_myLittleDragon': ('myLittleDragon', 'drawn in the script (den, rug, open toy box, ball, heart) plus the approved cut-out obj_apple; the dragon is left out'), 'dragon_bg': ('myLittleDragon', D + ' (wall, round window, plain rug, plain floor)'),
         'cover_littleSupermarket': ('littleSupermarket', 'drawn in the script (awning, counter, basket of fruit and bread) plus the approved Panda pose panda_wave'), 'market_bg': ('littleSupermarket', D + ' (cream wall, empty shelf unit, mint floor)')}
FILES |= {n: ('myLittleDragon' if n in DRAGON else 'littleSupermarket', D + (BIG if n in ('dragon_box', 'dragon_moon', 'market_basket', 'market_till') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 3 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 22 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch22.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    dragon_bg(); cover_dragon(T); market_bg(); cover_market(T); contact_sheet()
