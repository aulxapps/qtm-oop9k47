#!/usr/bin/env python3
"""Artwork batch 18: all eleven missing pictures of Ocean Lab (brief: art/specs/oceanLab-art.md) and ten of the
eleven missing pictures of Potty Adventure (brief: art/specs/pottyAdventure-art.md) as CANDIDATES. NOT drawn:
`potty_sit`, which the brief describes as a child figure while the same brief says no child is shown (left for the
owner to decide). The duck and crab asked for on the Ocean Lab cover are characters and are left out. Drawn here
with Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text. Button
pictures are drawn at 1024×1024 (the pipeline needs 1024), not 512. Things are single subjects on flat mint
#8ED5A8 with no shadow. The two answer tanks are the same tank; only the ring moves.
Writes art/review/batch18/<name>.png only. Usage: python3 scripts/compose_art_batch18.py"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch8 as B8
import compose_art_batch16 as B16
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle
from compose_art_batch2 import LEAF, SAND
from compose_art_batch8 import layer, clipped, INK
from compose_art_batch10 import stamp, cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch18'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); WATER = (150, 206, 244); GLASS = mix(BLUE, PAL['ivory'], 0.72)
STEEL = mix(PAL['lavender'], PAL['ivory'], 0.4); PEBBLE = (176, 164, 190); WHITE = dict(shade=0.28, shade_colour=PAL['lavender']); AQUA = mix(mix(PAL['sky'], PAL['turquoise'], 0.25), PAL['ivory'], 0.6)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

# ---------- Ocean Lab ----------
def ring(L, cx, cy):
    m, d = new_mask(1024, 1024); ell(d, cx, cy, 150, 66); ell(d, cx, cy - 6, 78, 26, 0); L.alpha_composite(toy(m, PAL['golden'], depth=16, **GOLD))
def tank_L(state=None):
    """A glass tank of water. state 'float': the golden ring rides on the surface; 'sink': it rests on the bottom."""
    L = layer(); shape(L, GLASS, lambda d: rr(d, 120, 190, 904, 900, 60), depth=30, light=0.5, shade=0.18, shade_colour=BLUE)
    body, d = new_mask(1024, 1024); rr(d, 150, 220, 874, 872, 40)
    surf = [(x, 372 + 12 * math.sin(x / 60)) for x in range(140, 890, 10)]; clipped(L, WATER, lambda d: poly(d, surf + [(890, 880), (140, 880)]), body, depth=20, light=0.4, shade=0.2, shade_colour=BLUE)
    clipped(L, mix(WATER, PAL['ivory'], 0.55), lambda d: poly(d, surf + [(x, y + 16) for x, y in reversed(surf)]), body, depth=4, light=0.2, shade=0.0)             # a wavy surface line, no arrows
    if state == 'float': ring(L, 512, 372)
    if state == 'sink':
        ring(L, 512, 806)
        for x, y, r in ((470, 640), (540, 540), (500, 460)) and ((470, 640, 26), (540, 540, 20), (500, 460, 14)): shape(L, mix(WATER, PAL['ivory'], 0.7), lambda d: ell(d, x, y, r, r), depth=r * 0.3, light=0.6, shade=0.1)   # a few bubbles rising
    shape(L, mix(GLASS, PAL['ivory'], 0.6), lambda d: rr(d, 184, 420, 214, 760, 14), depth=4, light=0.3, shade=0.0); shape(L, STEEL, lambda d: rr(d, 96, 860, 928, 944, 36), depth=16, shade=0.25); shape(L, STEEL, lambda d: rr(d, 96, 160, 928, 226, 30), depth=12, shade=0.25); return L
def rock_L():
    L = layer(); shape(L, PEBBLE, lambda d: (ell(d, 470, 560, 380, 290), ell(d, 640, 480, 290, 250), ell(d, 330, 640, 240, 200)), depth=70, shade=0.3)
    shape(L, mix(PEBBLE, PAL['ivory'], 0.35), lambda d: (ell(d, 400, 430, 90, 40), ell(d, 640, 380, 60, 26)), depth=8, shade=0.0); return L
def leaf_L():
    L = layer(); body, d = new_mask(1024, 1024); poly(d, [(512 + 330 * math.sin(t) * (1 - 0.25 * math.cos(t)), 500 - 400 * math.cos(t)) for t in [i * math.pi / 60 for i in range(120)]])
    L.alpha_composite(toy(body, LEAF, depth=40, light=0.1, shade=0.3, shade_colour=B16.DARKLEAF)); shape(L, B16.DARKLEAF, lambda d: rr(d, 492, 150, 532, 960, 18), depth=6, light=0.1)                # deep greens only
    for y, s in ((330, 1), (470, 1), (610, 1)):
        for sx in (-1, 1): clipped(L, B16.DARKLEAF, lambda d: d.line([P(512, y + 60), P(512 + sx * 230, y - 50)], fill=255, width=22 * S), body, depth=4, light=0.1)
    return rot(L, -24)
def key_L():
    L = layer(); shape(L, PAL['golden'], lambda d: (rr(d, 440, 452, 930, 572, 50), rr(d, 700, 540, 790, 720, 30), rr(d, 830, 540, 920, 680, 30)), depth=26, **GOLD)
    shape(L, PAL['golden'], lambda d: ell(d, 310, 512, 230, 230), depth=50, **GOLD); shape(L, PAL['amber'], lambda d: ell(d, 290, 512, 90, 90), depth=14, light=0.1, shade=0.3, shade_colour=PAL['coral']); return rot(L, 30)
def coin_L():
    L = layer(); shape(L, PAL['amber'], lambda d: ell(d, 512, 512, 440, 440), depth=40, shade=0.25, shade_colour=PAL['coral']); shape(L, PAL['golden'], lambda d: ell(d, 512, 512, 370, 370), depth=30, **GOLD)
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.45), lambda d: poly(d, star_pts(512, 524, 220)), depth=16, shade=0.2, shade_colour=PAL['amber']); return L                                             # a star, no numerals
def spoon_L():
    L = layer(); shape(L, STEEL, lambda d: (rr(d, 452, 380, 572, 960, 56), ell(d, 512, 280, 210, 240)), depth=40, shade=0.28); shape(L, mix(STEEL, PAL['ivory'], 0.55), lambda d: ell(d, 512, 270, 140, 170), depth=20, light=0.2, shade=0.3, shade_colour=STEEL); return rot(L, -32)
def feather_L():
    L = layer(); body, d = new_mask(1024, 1024); poly(d, [(512 + 250 * math.sin(t) * (1 + 0.2 * math.cos(t)), 470 - 400 * math.cos(t)) for t in [i * math.pi / 60 for i in range(120)]])
    L.alpha_composite(toy(body, mix(PAL['lavender'], PAL['ivory'], 0.2), depth=40, shade=0.25)); clipped(L, BLUE, lambda d: ell(d, 512, 220, 300, 200), body, depth=30, shade=0.2); clipped(L, ROSE, lambda d: ell(d, 512, 110, 240, 110), body, depth=20, shade=0.2)
    shape(L, PAL['cream'], lambda d: rr(d, 494, 120, 530, 980, 16), depth=6, shade=0.2, shade_colour=PAL['peach']); return rot(L, 28)
def anchor_L():
    L = layer(); c = mix(PAL['lavender'], PAL['purple'], 0.3); m, d = new_mask(1024, 1024); d.arc(P(170, 330, 854, 930), 12, 168, fill=255, width=120 * S)
    poly(d, [(110, 560), (300, 600), (170, 760)]); poly(d, [(914, 560), (724, 600), (854, 760)]); rr(d, 452, 250, 572, 930, 50); rr(d, 290, 340, 734, 440, 46); L.alpha_composite(toy(m, c, depth=30))
    shape(L, c, lambda d: ell(d, 512, 190, 130, 130), depth=30); shape(L, mix(c, PAL['ivory'], 0.5), lambda d: ell(d, 512, 190, 56, 56), depth=10, shade=0.2); return L
def shell(img, x, y, k, c):
    shape(img, c, lambda d: (d.pieslice(P(x - 60 * k, y - 80 * k, x + 60 * k, y + 40 * k), 180, 360, fill=255), rr(d, x - 22 * k, y - 26 * k, x + 22 * k, y, 6 * k)), depth=max(3, 8 * k), shade=0.2)
def oceanlab_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(AQUA, PAL['ivory'], 0.3)), (0.25, AQUA), (1, AQUA)])
    shape(img, STEEL, lambda d: ell(d, 220, 300, 150, 150), shadow_at=(0, 8, 10, 0.18), depth=16, shade=0.25); m, d = new_mask(w, h); ell(d, 220, 300, 112, 112); pane = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.5)), (300 / h, mix(PAL['sky'], PAL['ivory'], 0.7)), (305 / h, WATER), (1, WATER)]); pane.putalpha(m); img.alpha_composite(pane)   # a porthole: sky and sea
    shape(img, mix(PAL['wood'], PAL['cream'], 0.3), lambda d: rr(d, 560, 330, 980, 366, 14), shadow_at=(0, 6, 8, 0.16), depth=8)                                                                         # a shelf of shells
    shell(img, 650, 330, 1.0, mix(ROSE, PAL['ivory'], 0.4)); shell(img, 790, 330, 0.8, mix(PAL['lavender'], PAL['ivory'], 0.3)); shape(img, mix(PAL['golden'], PAL['ivory'], 0.3), lambda d: poly(d, star_pts(900, 286, 46)), depth=6, shade=0.2)
    B.wood_front(img, 900, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 874, w + 20, 930, 20), shadow_at=(0, 8, 10, 0.2), depth=10); B.finish(img, w, h, 'oceanlab_bg')
def cover_oceanlab(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(AQUA, PAL['ivory'], 0.4)), (0.6, AQUA), (1, mix(AQUA, PAL['ivory'], 0.3))]); B.glow(img, 512, 380, 600, PAL['ivory'], 0.5)
    B.wood_front(img, 800, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 772, w + 20, 830, 20), shadow_at=(0, 8, 10, 0.2), depth=10)
    stamp(img, tank_L(), 512, 470, 700); stamp(img, T['obj_rock'], 600, 690, 130, drop=False); stamp(img, B16.boat_L(), 430, 290, 210, drop=False)                 # a boat floats, a pebble has sunk; the duck and crab are left out
    shell(img, 130, 800, 1.0, mix(ROSE, PAL['ivory'], 0.3)); shape(img, PAL['golden'], lambda d: poly(d, star_pts(900, 760, 60)), shadow_at=(0, 5, 6, 0.16), depth=8, **GOLD)
    for x, y, r in [(140, 150, 14), (900, 130, 12), (940, 480, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_oceanLab')

# ---------- Potty Adventure ----------
def smile_star(L, cx, cy, r):
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(cx, cy, r)), depth=r * 0.14, **GOLD); B8.face(L, cx, cy - r * 0.08, r / 190)
def potty_L():
    L = layer(); shape(L, PAL['turquoise'], lambda d: rr(d, 290, 150, 734, 560, 130), depth=40); shape(L, PAL['turquoise'], lambda d: (rr(d, 170, 440, 854, 910, 190), rr(d, 240, 840, 784, 940, 50)), depth=56)
    shape(L, mix(PAL['turquoise'], PAL['ivory'], 0.45), lambda d: ell(d, 512, 470, 372, 120), depth=16, shade=0.2); shape(L, mix(PAL['turquoise'], B.SHADE, 0.25), lambda d: ell(d, 512, 478, 280, 72), depth=12, light=0.1)
    smile_star(L, 512, 730, 130); return L
def toilet_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: rr(d, 250, 80, 774, 420, 60), depth=40, **WHITE); shape(L, PAL['golden'], lambda d: ell(d, 512, 150, 44, 44), depth=10, **GOLD)                          # cistern and its button
    shape(L, mix(PAL['ivory'], PAL['lavender'], 0.12), lambda d: ell(d, 512, 420, 250, 250), depth=30, **WHITE)                                                                                          # the lid, up
    shape(L, PAL['ivory'], lambda d: poly(d, [(330, 700), (694, 700), (640, 960), (384, 960)]), depth=40, **WHITE); shape(L, PAL['ivory'], lambda d: ell(d, 512, 650, 330, 200), depth=50, **WHITE)
    shape(L, ROSE, lambda d: ell(d, 512, 610, 300, 160), depth=26); shape(L, mix(WATER, PAL['ivory'], 0.3), lambda d: ell(d, 512, 606, 180, 80), depth=14, light=0.2, shade=0.2, shade_colour=BLUE); return L   # a child seat on the bowl
def wait_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: (ell(d, 330, 580, 230, 190), ell(d, 520, 450, 270, 250), ell(d, 720, 570, 220, 200), rr(d, 150, 560, 900, 780, 110)), depth=60, **WHITE)
    for x in (360, 512, 664): shape(L, PAL['lavender'], lambda d: ell(d, x, 610, 44, 44), depth=10); 
    return L
def flush_L():
    L = layer(); shape(L, PAL['cream'], lambda d: ell(d, 512, 512, 450, 450), depth=40, shade=0.25, shade_colour=PAL['peach']); disc, d = new_mask(1024, 1024); ell(d, 512, 512, 360, 360); L.alpha_composite(toy(disc, BLUE, depth=50, light=0.5, shade=0.25))
    m, d = new_mask(1024, 1024)
    for r, a0 in ((250, 200), (170, 20), (90, 200)): d.arc(P(512 - r, 512 - r, 512 + r, 512 + r), a0, a0 + 230, fill=255, width=46 * S)
    L.alpha_composite(toy(ImageChops.multiply(m, disc), PAL['ivory'], depth=8, shade=0.15, shade_colour=BLUE)); return L                                                                                 # a water swirl
def paper_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: rr(d, 560, 420, 900, 950, 30), depth=24, **WHITE)                                                                                                      # the loose sheet hanging down
    for y in (620, 780): shape(L, mix(PAL['lavender'], PAL['ivory'], 0.5), lambda d: rr(d, 580, y, 880, y + 10, 4), depth=2, light=0.0, shade=0.0)
    shape(L, PAL['ivory'], lambda d: (rr(d, 320, 130, 720, 690, 60), ell(d, 720, 410, 180, 280)), depth=50, **WHITE); shape(L, mix(PAL['ivory'], PAL['lavender'], 0.2), lambda d: ell(d, 320, 410, 190, 280), depth=30, **WHITE)
    shape(L, mix(PAL['wood'], PAL['cream'], 0.45), lambda d: ell(d, 320, 410, 80, 120), depth=14, shade=0.25); return L
def soap_L():
    L = layer(); bar = layer(); shape(bar, (255, 176, 190), lambda d: rr(d, 130, 330, 894, 800, 150), depth=70, shade=0.26, shade_colour=ROSE); shape(bar, mix((255, 176, 190), PAL['ivory'], 0.35), lambda d: rr(d, 290, 470, 734, 660, 90), depth=14, shade=0.2, shade_colour=ROSE)
    L.alpha_composite(rot(bar, 10))
    for x, y, r in ((300, 300, 100), (430, 240, 76), (760, 330, 86), (660, 250, 56)): shape(L, mix(BLUE, PAL['ivory'], 0.6), lambda d: ell(d, x, y, r, r), depth=r * 0.25, light=0.6, shade=0.15, shade_colour=BLUE)   # bubbles sitting on the bar
    return L
def towel_L():
    L = layer(); body, d = new_mask(1024, 1024); rr(d, 190, 110, 834, 930, 50); L.alpha_composite(toy(body, BLUE, depth=50, light=0.4, shade=0.25))
    for y in (640, 730, 820): clipped(L, PAL['ivory'], lambda d: d.rectangle(P(150, y, 880, y + 40), fill=255), body, depth=6, shade=0.15, shade_colour=PAL['lavender'])
    clipped(L, mix(BLUE, PAL['ivory'], 0.35), lambda d: d.rectangle(P(150, 90, 880, 250), fill=255), body, depth=14, shade=0.2); shape(L, PAL['golden'], lambda d: rr(d, 440, 60, 584, 150, 30), depth=10, **GOLD); return L   # the fold over a rail, a hanging loop
def stool_L():
    L = layer(); wood = mix(PAL['wood'], PAL['cream'], 0.3); shape(L, wood, lambda d: rr(d, 110, 610, 914, 940, 50), depth=40, shade=0.25); shape(L, wood, lambda d: rr(d, 260, 300, 764, 660, 50), depth=40, shade=0.25)   # a solid two-step stool
    shape(L, PAL['coral'], lambda d: rr(d, 80, 570, 944, 660, 40), depth=16); shape(L, PAL['coral'], lambda d: rr(d, 230, 260, 794, 350, 40), depth=16); return L
def potty_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(AQUA, PAL['ivory'], 0.25)), (0.2, AQUA), (1, AQUA)]); lines, d = new_mask(w, h)
    for y in range(0, 290, 96): d.rectangle(P(0, y, w, y + 4), fill=255)
    for x in range(0, w, 128): d.rectangle(P(x, 0, x + 4, 290), fill=255)
    img.alpha_composite(solid(blur(lines, 0.8), PAL['ivory'], 0.7))                                                                                                 # wall tiles in the top third
    shape(img, PAL['ivory'], lambda d: rr(d, 690, 60, 940, 250, 26), shadow_at=(0, 6, 8, 0.14), depth=10, **WHITE); m, d = new_mask(w, h); rr(d, 714, 84, 916, 226, 14); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.55)))   # a small window
    m, d = new_mask(w, h); d.rectangle(P(0, 290, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['cream'], PAL['peach'], 0.18))); edge, d = new_mask(w, h); d.rectangle(P(0, 286, w, 296), fill=255); img.alpha_composite(solid(blur(edge, 2), PAL['ivory'], 0.8))   # floor
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: rr(d, 50, 310, 974, 950, 70), shadow_at=(0, 6, 8, 0.12), depth=3, light=0.0, shade=0.0)             # the bath mat, flat and plain
    B.wood_front(img, 1000, h); shape(img, mix(PAL['wood'], PAL['cream'], 0.2), lambda d: rr(d, -20, 976, w + 20, 1030, 20), shadow_at=(0, 6, 8, 0.18), depth=10); B.finish(img, w, h, 'potty_bg')
def cover_potty(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(AQUA, PAL['ivory'], 0.35)), (0.6, AQUA), (1, AQUA)]); B.glow(img, 512, 330, 600, PAL['ivory'], 0.5); lines, d = new_mask(w, h)
    for y in range(40, 600, 140): d.rectangle(P(0, y, w, y + 4), fill=255)
    for x in range(60, w, 180): d.rectangle(P(x, 0, x + 4, 620), fill=255)
    img.alpha_composite(solid(blur(lines, 0.8), PAL['ivory'], 0.6)); m, d = new_mask(w, h); d.rectangle(P(0, 620, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['cream'], PAL['peach'], 0.18)))
    shape(img, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: ell(d, 512, 880, 460, 110), depth=10, shade=0.15); stamp(img, T['potty_little'], 440, 600, 520); stamp(img, T['obj_paper'], 830, 760, 240)
    shape(img, PAL['golden'], lambda d: poly(d, star_pts(440, 190, 110)), shadow_at=(0, 6, 8, 0.18), depth=16, **GOLD)                                               # a gold star above the potty
    for x, y, r in [(700, 140, 14), (160, 260, 12), (900, 420, 11)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_pottyAdventure')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'oceanlab_float': lambda: tank_L('float'), 'oceanlab_sink': lambda: tank_L('sink'), 'obj_rock': rock_L, 'obj_leaf': leaf_L, 'obj_key': key_L, 'obj_coin': coin_L, 'obj_spoon': spoon_L, 'obj_feather': feather_L, 'obj_anchor': anchor_L,
          'potty_little': potty_L, 'potty_big': toilet_L, 'potty_wait': wait_L, 'potty_flush': flush_L, 'obj_paper': paper_L, 'obj_soap': soap_L, 'obj_towel': towel_L, 'obj_stool': stool_L}
OCEAN = ('oceanlab_float', 'oceanlab_sink', 'obj_rock', 'obj_leaf', 'obj_key', 'obj_coin', 'obj_spoon', 'obj_feather', 'obj_anchor')
FILES = {'cover_oceanLab': ('oceanLab', D + ' (tank with a floating boat and a sunken pebble, shell, star; the duck and crab are left out)'), 'oceanlab_bg': ('oceanLab', D + ' (porthole, shelf of shells, plain wall, wooden bench)'),
         'cover_pottyAdventure': ('pottyAdventure', D + ' (little potty, gold star, paper roll, tiles, mat)'), 'potty_bg': ('pottyAdventure', D + ' (wall tiles, small window, plain bath mat, cabinet front)')}
FILES |= {n: ('oceanLab' if n in OCEAN else 'pottyAdventure', D + (BIG if n in ('potty_wait', 'potty_flush') else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 3 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 18 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch18.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    oceanlab_bg(); cover_oceanlab(T); potty_bg(); cover_potty(T); contact_sheet()
