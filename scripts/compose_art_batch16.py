#!/usr/bin/env python3
"""Artwork batch 16: the non-character pictures of Animal Kingdom (3), Ocean Paradise (5) and Number Island (6) as
CANDIDATES. None of the three has a painted brief; the lists are art/manifest.json and the scenes (FunGames.swift,
LearnGames.swift) draw their own waterfall, pool, sand, weeds and boat, so the sceneries keep the play areas plain.
The animals of all three games are characters and are NOT drawn; the covers leave them out. Drawn here with
Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text or numbers.
Things are single subjects on flat mint #8ED5A8 with no shadow. The open chest stays inside the closed chest's box, on the same base.
Writes art/review/batch16/<name>.png only. Usage: python3 scripts/compose_art_batch16.py"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch15 as B15
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves, GREEN, LEAF, SAND
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut, MEADOW
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch16'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); BERRY = (232, 84, 92)
WATER = (160, 214, 244); DEEP = (140, 204, 242); ROCK = mix(mix(PAL['lavender'], SAND, 0.5), PAL['ivory'], 0.35); TIMBER = mix(PAL['wood'], PAL['coral'], 0.25)

# ---------- things ----------
DARKLEAF = (62, 132, 84)
def bush_L():
    """Deep greens only, with hardly any highlight: a paler green at the outline is too close to the mint backdrop and would be cut away."""
    L = layer()
    for x, y, r, c in ((280, 640, 200, DARKLEAF), (744, 640, 200, DARKLEAF), (512, 700, 250, DARKLEAF), (370, 440, 190, LEAF), (654, 440, 190, LEAF), (512, 340, 180, LEAF), (512, 560, 240, LEAF)):
        shape(L, c, lambda d: ell(d, x, y, r, r * 0.9), depth=r * 0.2, light=0.1, shade=0.3, shade_colour=mix(DARKLEAF, B.SHADE, 0.25))
    shape(L, DARKLEAF, lambda d: rr(d, 150, 760, 874, 900, 70), depth=30, light=0.1, shade=0.3, shade_colour=mix(DARKLEAF, B.SHADE, 0.25))
    for x, y in ((340, 520), (610, 390), (690, 640), (450, 720)): shape(L, BERRY, lambda d: ell(d, x, y, 36, 36), depth=8, shade=0.25)
    return L
def chest_body(L):
    shape(L, TIMBER, lambda d: rr(d, 130, 520, 894, 930, 50), depth=40, shade=0.28)
    for x in (170, 792): shape(L, PAL['golden'], lambda d: rr(d, x, 520, x + 62, 930, 20), depth=10, **GOLD)
    shape(L, mix(TIMBER, PAL['wood'], 0.5), lambda d: (rr(d, 262, 640, 760, 664, 10), rr(d, 262, 780, 760, 804, 10)), depth=4, light=0.1, shade=0.15)                 # plank lines
def lid(L, golden_lock=True):
    shape(L, TIMBER, lambda d: (d.pieslice(P(110, 250, 914, 810), 180, 360, fill=255), rr(d, 110, 500, 914, 560, 20)), depth=40, shade=0.28)
    for x in (170, 792): shape(L, PAL['golden'], lambda d: rr(d, x, 290, x + 62, 560, 20), depth=10, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 100, 500, 924, 566, 24), depth=12, **GOLD)
def chest_L():
    L = layer(); chest_body(L); lid(L); shape(L, PAL['golden'], lambda d: rr(d, 452, 500, 572, 650, 30), depth=14, **GOLD); shape(L, mix(TIMBER, B.SHADE, 0.3), lambda d: ell(d, 512, 580, 20, 26), depth=3); return L
def chest_open_L():
    """The same chest in the same box (the pipeline cuts `_open` pictures with the closed picture's box): the lid stands
    open behind, seen from inside, never higher than the closed lid, and the chest is full of gold."""
    L = layer(); shape(L, mix(TIMBER, PAL['wood'], 0.6), lambda d: (d.pieslice(P(140, 262, 884, 700), 180, 360, fill=255), rr(d, 140, 470, 884, 560, 20)), depth=30, light=0.25, shade=0.25)   # the inside of the lid
    for x in (190, 772): shape(L, PAL['golden'], lambda d: rr(d, x, 300, x + 62, 560, 20), depth=10, **GOLD)
    shape(L, mix(TIMBER, B.SHADE, 0.25), lambda d: rr(d, 150, 440, 874, 620, 40), depth=16, light=0.1)                                                               # the dark inside
    for x, y, r in ((300, 500, 80), (430, 440, 96), (580, 450, 100), (720, 500, 80), (500, 520, 90), (650, 540, 70), (370, 540, 70)): shape(L, PAL['golden'], lambda d: ell(d, x, y, r, r * 0.78), depth=r * 0.2, **GOLD)   # a heap of gold
    shape(L, PAL['ivory'], lambda d: poly(d, star_pts(560, 400, 64)), depth=8, shade=0.15, shade_colour=PAL['golden']); chest_body(L); shape(L, PAL['golden'], lambda d: rr(d, 100, 500, 924, 566, 24), depth=12, **GOLD); return L
def fishfood_L():
    L = layer(); shape(L, PAL['turquoise'], lambda d: rr(d, 250, 300, 774, 940, 70), depth=50); shape(L, PAL['coral'], lambda d: rr(d, 220, 150, 804, 340, 60), depth=30)
    for x in (392, 512, 632): shape(L, mix(PAL['coral'], B.SHADE, 0.3), lambda d: ell(d, x, 200, 24, 24), depth=4, light=0.1)                                         # shaker holes
    shape(L, PAL['cream'], lambda d: rr(d, 310, 470, 714, 820, 50), depth=14, shade=0.2, shade_colour=PAL['peach'])
    for i, (x, y) in enumerate(((400, 560), (520, 620), (620, 540), (450, 720), (590, 730), (380, 650))): shape(L, (PAL['golden'], ROSE, PAL['lavender'])[i % 3], lambda d: ell(d, x, y, 34, 28), depth=8, shade=0.2)   # coloured flakes on the label, no words
    return L
def boat_L():
    L = layer(); shape(L, PAL['wood'], lambda d: rr(d, 480, 110, 530, 720, 20), depth=12)
    shape(L, PAL['cream'], lambda d: poly(d, [(530, 150), (530, 640), (880, 640)]), depth=24, shade=0.22, shade_colour=PAL['peach']); shape(L, PAL['lavender'], lambda d: poly(d, [(480, 260), (480, 640), (200, 640)]), depth=22)
    shape(L, ROSE, lambda d: poly(d, [(530, 110), (700, 160), (530, 210)]), depth=10)                                                                                  # a flag
    shape(L, PAL['coral'], lambda d: poly(d, [(90, 660), (934, 660), (790, 920), (234, 920)]), depth=44); shape(L, PAL['cream'], lambda d: rr(d, 70, 630, 954, 710, 34), depth=14, shade=0.22, shade_colour=PAL['peach']); return L
def banana_L():
    L = layer(); m, d = new_mask(1024, 1024); ell(d, 512, 380, 450, 440); ell(d, 512, 150, 500, 400, 0); d.rectangle(P(0, 0, 1024, 330), fill=0)                       # a plump smile-shaped banana
    L.alpha_composite(toy(m, (255, 214, 92), depth=44, shade=0.26, shade_colour=PAL['amber']))
    shape(L, PAL['wood'], lambda d: (rr(d, 60, 300, 150, 400, 26), ell(d, 936, 372, 34, 34)), depth=8); return L
def strawberry_L():
    L = layer(); body, d = new_mask(1024, 1024); ell(d, 370, 420, 250, 230); ell(d, 654, 420, 250, 230); poly(d, [(130, 470), (894, 470), (512, 940)]); ell(d, 512, 560, 330, 300)
    L.alpha_composite(toy(body, BERRY, depth=60, shade=0.28))
    for x, y in ((330, 420), (512, 380), (694, 420), (400, 570), (624, 570), (512, 700), (300, 560), (724, 560), (440, 780), (584, 780)): clipped(L, PAL['cream'], lambda d: ell(d, x, y, 18, 26), body, depth=4, shade=0.2, shade_colour=PAL['golden'])
    for a in (-60, -20, 20, 60): 
        p = layer(); shape(p, LEAF, lambda d: ell(d, 512, 180, 64, 120), depth=14, shade=0.22); L.alpha_composite(p.rotate(a, resample=Image.BICUBIC, center=P(512, 260)))
    shape(L, mix(LEAF, PAL['wood'], 0.4), lambda d: rr(d, 484, 76, 540, 200, 22), depth=8); return L
def watermelon_L():
    L = layer(); wedge = lambda r: (lambda d: d.pieslice(P(512 - r, 180 - r, 512 + r, 180 + r), 52, 128, fill=255))
    shape(L, LEAF, wedge(760), depth=30, shade=0.25); shape(L, mix(PAL['cream'], GREEN, 0.25), wedge(706), depth=10, shade=0.1); shape(L, ROSE, wedge(670), depth=34, shade=0.2)
    for x, y in ((512, 420), (440, 560), (584, 560), (380, 700), (512, 700), (644, 700)): shape(L, INK, lambda d: ell(d, x, y, 18, 30), depth=3)
    return L

# ---------- sceneries and covers ----------
def meadow(img, w, h, y, c=MEADOW):
    m, d = new_mask(w, h); d.rectangle(P(0, y, w, h), fill=255); img.alpha_composite(solid(m, c))
def kingdom_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.4)), (0.2, mix(mix(PAL['sky'], MEADOW, 0.3), PAL['ivory'], 0.6)), (1, PAL['ivory'])])
    waves(img, 370, 14, mix(MEADOW, PAL['ivory'], 0.35), 0.4, 0.8, depth=8); waves(img, 420, 10, MEADOW, 1.9, 1.0, depth=8, light=0.15); meadow(img, w, h, 450)
    shape(img, ROCK, lambda d: rr(d, 600, 250, 1100, 1120, 90), shadow_at=(0, 8, 12, 0.16), depth=30, shade=0.2); shape(img, mix(ROCK, PAL['ivory'], 0.3), lambda d: rr(d, 570, 230, 1100, 310, 40), depth=12, shade=0.15)   # the cliff the game hangs its waterfall on
    for x, y, deg, n, c in ((-10, 250, -18, 320, LEAF), (-10, 290, 14, 270, GREEN), (-10, 210, -44, 240, GREEN)): B15.frond(img, x, y, deg, n, mix(c, PAL['ivory'], 0.2))
    B.finish(img, w, h, 'kingdom_bg')
def cover_kingdom(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.55, mix(mix(PAL['sky'], MEADOW, 0.3), PAL['ivory'], 0.6)), (1, PAL['ivory'])]); B.glow(img, 300, 250, 480, PAL['ivory'], 0.55)
    shape(img, PAL['golden'], lambda d: ell(d, 250, 210, 80, 80), shadow_at=(0, 6, 10, 0.14), depth=16, **GOLD)
    waves(img, 500, 16, mix(MEADOW, PAL['ivory'], 0.3), 0.4, 0.8, depth=10); waves(img, 570, 12, MEADOW, 1.9, 1.0, depth=10)
    shape(img, ROCK, lambda d: rr(d, 560, 190, 940, 800, 80), shadow_at=(0, 8, 12, 0.18), depth=30, shade=0.2); shape(img, WATER, lambda d: rr(d, 680, 200, 820, 800, 50), depth=16, light=0.5, shade=0.15, shade_colour=DEEP)   # the waterfall
    shape(img, WATER, lambda d: ell(d, 720, 850, 250, 80), depth=14, light=0.5, shade=0.15, shade_colour=DEEP); shape(img, PAL['ivory'], lambda d: (ell(d, 700, 800, 60, 36), ell(d, 790, 806, 54, 32), ell(d, 745, 780, 50, 34)), depth=8, shade=0.1)   # pool and foam
    stamp(img, T['obj_bush'], 250, 720, 420); stamp(img, T['obj_bush'], 470, 800, 280)                                                                               # two bushes: the animals that hide in them are characters, left out
    for x, y, deg, n, c in ((60, 110, 24, 300, LEAF), (60, 80, -10, 250, GREEN)): B15.frond(img, x, y, deg, n, c)
    for x, y, r in [(520, 110, 16), (930, 130, 12), (440, 380, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_animalKingdom')
def coral(img, x, base, k, c):
    shape(img, c, lambda d: (rr(d, x - 22 * k, base - 200 * k, x + 22 * k, base, 20 * k), rr(d, x - 90 * k, base - 130 * k, x - 50 * k, base - 20 * k, 18 * k), rr(d, x + 50 * k, base - 160 * k, x + 90 * k, base - 40 * k, 18 * k),
                             rr(d, x - 90 * k, base - 60 * k, x + 90 * k, base - 20 * k, 18 * k), ell(d, x, base - 200 * k, 30 * k, 30 * k), ell(d, x - 70 * k, base - 130 * k, 26 * k, 26 * k), ell(d, x + 70 * k, base - 160 * k, 26 * k, 26 * k)), depth=max(4, 10 * k), shade=0.2)
def rays(img, w, h):
    m, d = new_mask(w, h)
    for x0, x1 in ((120, 40), (420, 380), (700, 760), (930, 1040)): poly(d, [(x0, -10), (x0 + 110, -10), (x1 + 170, 290), (x1, 290)])
    fade = vgrad(w, h, [(0, (255,) * 3), (290 / h, (0,) * 3), (1, (0,) * 3)]).convert('L'); img.alpha_composite(solid(ImageChops.multiply(blur(m, 6), fade), PAL['ivory'], 0.35))
def ocean_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(WATER, PAL['ivory'], 0.45)), (290 / h, WATER), (1150 / h, WATER), (1, DEEP)]); rays(img, w, h)                 # light from above, then one calm blue: the game adds sand, weeds and bubbles
    coral(img, 70, 1500, 1.1, mix(ROSE, WATER, 0.35)); coral(img, 960, 1500, 1.3, mix(PAL['lavender'], WATER, 0.3)); B.finish(img, w, h, 'ocean_bg')
def cover_ocean(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(WATER, PAL['ivory'], 0.45)), (0.4, WATER), (1, DEEP)]); rays(img, w, 1536 * 2 // 3); B.glow(img, 520, 620, 420, PAL['ivory'], 0.45)
    shape(img, mix(SAND, PAL['ivory'], 0.25), lambda d: ell(d, 512, 1010, 760, 220), depth=30, shade=0.12)
    coral(img, 150, 860, 1.5, ROSE); coral(img, 880, 850, 1.3, PAL['lavender'])
    for x, hgt, c in ((300, 260, LEAF), (350, 200, GREEN), (760, 230, LEAF)): shape(img, c, lambda d: poly(d, [(x - 26, 870), (x - 10, 870 - hgt * 0.5), (x - 30, 870 - hgt), (x + 22, 870 - hgt * 0.55), (x + 30, 870)]), depth=8, shade=0.2)   # seaweed
    stamp(img, T['obj_treasure_chest_open'], 540, 690, 460); stamp(img, T['obj_fish_food'], 180, 900, 150)
    for x, y, r in ((700, 300, 34), (760, 210, 22), (660, 150, 16), (280, 420, 26), (240, 330, 16), (880, 480, 20)): shape(img, mix(WATER, PAL['ivory'], 0.6), lambda d: ell(d, x, y, r, r), depth=r * 0.3, light=0.7, shade=0.15, shade_colour=DEEP)   # bubbles
    for x, y, r in [(470, 130, 14), (930, 330, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_oceanParadise')
def palm(img, x, base, k):
    shape(img, PAL['wood'], lambda d: poly(d, [(x - 20 * k, base), (x + 20 * k, base), (x + 46 * k, base - 260 * k), (x + 16 * k, base - 260 * k)]), depth=max(3, 8 * k))
    for deg, n in ((200, 150), (160, 150), (340, 150), (20, 150), (250, 120), (290, 120)): B15.frond(img, x + 32 * k, base - 262 * k, deg, n * k, LEAF if deg % 40 == 0 else GREEN)
def island_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.25, mix(PAL['sky'], PAL['ivory'], 0.78)), (1, PAL['ivory'])]); cloud(img, 250, 130, 0.5, 0.9); cloud(img, 780, 220, 0.4, 0.85)
    shape(img, mix(SAND, PAL['ivory'], 0.3), lambda d: ell(d, 800, 500, 150, 40), depth=10, shade=0.12); palm(img, 800, 480, 0.55)                                    # a far-off islet
    meadow(img, w, h, 500, WATER); edge, d = new_mask(w, h); d.rectangle(P(0, 496, w, 506), fill=255); img.alpha_composite(solid(blur(edge, 2), PAL['ivory'], 0.7))    # one calm sea: the game adds its own island and boat
    B.finish(img, w, h, 'island_bg')
def cover_island(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.5, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 700, 260, 520, PAL['ivory'], 0.55); cloud(img, 240, 150, 0.6, 0.95)
    meadow(img, w, h, 520, WATER); shape(img, mix(SAND, PAL['ivory'], 0.2), lambda d: ell(d, 400, 960, 560, 300), depth=30, shade=0.12); palm(img, 250, 720, 1.25)
    stamp(img, T['obj_boat'], 790, 470, 300)
    for cx, n in ((230, 'obj_banana'), (430, 'obj_strawberry'), (630, 'obj_watermelon')): stamp(img, T[n], cx, 850, 170)                                               # one, two, three things to count: no numerals
    for x, y, r in [(520, 110, 16), (930, 330, 12), (90, 420, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_numberIsland')

D = 'drawn entirely in the script'
THINGS = {'obj_bush': bush_L, 'obj_treasure_chest': chest_L, 'obj_treasure_chest_open': chest_open_L, 'obj_fish_food': fishfood_L, 'obj_boat': boat_L, 'obj_banana': banana_L, 'obj_strawberry': strawberry_L, 'obj_watermelon': watermelon_L}
GAME = {'obj_bush': 'animalKingdom', 'obj_treasure_chest': 'oceanParadise', 'obj_treasure_chest_open': 'oceanParadise', 'obj_fish_food': 'oceanParadise'}
FILES = {'cover_animalKingdom': ('animalKingdom', D + ' (cliff, waterfall, pool, two bushes, sun; the animals are left out)'), 'kingdom_bg': ('animalKingdom', D + ' (sky, plain meadow, a plain cliff for the waterfall, leaf fronds)'),
         'cover_oceanParadise': ('oceanParadise', D + ' (open treasure chest, corals, seaweed, bubbles, fish food; the sea animals are left out)'), 'ocean_bg': ('oceanParadise', D + ' (light rays, one calm blue, corals in the bottom corners)'),
         'cover_numberIsland': ('numberIsland', D + ' (island, palm, boat, three fruits to count; no numerals; the animals are left out)'), 'island_bg': ('numberIsland', D + ' (sky, far-off islet, one calm sea)')}
FILES |= {n: (GAME.get(n, 'numberIsland'), D + (' (the same chest on the same base)' if n.endswith('_open') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 2 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 16 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch16.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    kingdom_bg(); cover_kingdom(T); ocean_bg(); cover_ocean(T); island_bg(); cover_island(T); contact_sheet()
