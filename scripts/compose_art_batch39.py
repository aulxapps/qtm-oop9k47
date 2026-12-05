#!/usr/bin/env python3
"""Artwork batch 39, CANDIDATES: the twenty-two non-character pictures Paint Studio and Toy Workshop still need (briefs:
art/specs/paintStudio-art.md, art/specs/toyWorkshop-art.md): both scenes, the flower painting on the easel, the toy car
and boat on the bench, studio things (four paint pots, glitter, an empty frame), toy parts (buttons card, ribbon, sail)
and nine button pictures. The butterfly and fish paintings, the teddy on the bench and both covers are left to the
owner's art contributor; to keep "the same easel" and "the same bench", this script also writes the empty easel and
empty bench as references (art/handoff/reference_easel.png, art/handoff/reference_bench.png; not bundled).
Drawn with Pillow/numpy in the approved palette; no generation service, no downloads, no third-party art, no text,
nothing dark or red. Button pictures are drawn at 1024×1024. Writes art/review/batch39/<name>.png only.
Usage: python3 scripts/compose_art_batch39.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch8 import layer, clipped, leaf, stalk, GREEN, LEAF
from compose_art_batch10 import cut, mint_canvas
from compose_art_batch12 import GOLD, star_pts
from compose_art_batch35 import hug_L
OUT = os.path.join(B.ROOT, 'art/review/batch39'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); PINK = (246, 150, 170); TIMBER = mix(PAL['wood'], PAL['cream'], 0.2); LIGHT = mix(PAL['wood'], PAL['cream'], 0.5)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))

# ---------- the shared easel and bench ----------
EASEL_CANVAS = (250, 140, 774, 600)
def easel(L):
    for pts in ([(470, 100), (520, 100), (300, 940), (240, 940)], [(504, 100), (554, 100), (784, 940), (724, 940)]): shape(L, TIMBER, lambda d: poly(d, pts), depth=14, shade=0.25)   # two front legs
    shape(L, LIGHT, lambda d: rr(d, 200, 600, 824, 660, 20), depth=16, shade=0.2)                                               # the ledge
    shape(L, PAL['ivory'], lambda d: rr(d, *EASEL_CANVAS, 18), depth=24, shade=0.18, shade_colour=PAL['lavender'])            # the canvas
def flower_painting(L):
    x0, y0, x1, y1 = EASEL_CANVAS; win, d = new_mask(1024, 1024); rr(d, x0 + 20, y0 + 20, x1 - 20, y1 - 20, 10)
    clipped(L, mix(PAL['sky'], PAL['ivory'], 0.55), lambda d: rr(d, x0 + 20, y0 + 20, x1 - 20, y1 - 20, 10), win, depth=2, shade=0.0)
    stalk(L, [(512, 560), (512, 350)], 36); leaf(L, 512, 480, -35, 130); leaf(L, 512, 470, 215, 130)
    for a in range(0, 360, 60): shape(L, PAL['golden'], lambda d: ell(d, 512 + 70 * math.cos(math.radians(a)), 300 + 70 * math.sin(math.radians(a)), 56, 56), depth=8, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.5), lambda d: ell(d, 512, 300, 50, 50), depth=8, shade=0.2)
def bench(L):
    for x in (180, 774): shape(L, TIMBER, lambda d: rr(d, x, 760, x + 70, 940, 20), depth=14, shade=0.25)
    shape(L, LIGHT, lambda d: rr(d, 110, 680, 914, 780, 30), depth=30, shade=0.25)                                              # the bench top
    shape(L, mix(LIGHT, PAL['ivory'], 0.3), lambda d: rr(d, 130, 690, 894, 712, 11), depth=3, shade=0.0)
def car(L):
    c = mix(PAL['coral'], PAL['peach'], 0.3)
    shape(L, c, lambda d: (rr(d, 260, 480, 764, 640, 50), rr(d, 360, 360, 660, 500, 60)), depth=40, shade=0.25, shade_colour=PAL['coral'])
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.35), lambda d: (rr(d, 390, 390, 500, 480, 26), rr(d, 524, 390, 630, 480, 26)), depth=8, light=0.5, shade=0.1)   # windows
    for x in (360, 664): shape(L, TIMBER, lambda d: ell(d, x, 640, 64, 64), depth=16, shade=0.25); shape(L, PAL['golden'], lambda d: ell(d, x, 640, 22, 22), depth=4, **GOLD)
def boat(L):
    c = PAL['turquoise']
    shape(L, LIGHT, lambda d: rr(d, 496, 230, 528, 560, 14), depth=6, shade=0.2)                                                # mast
    shape(L, PAL['ivory'], lambda d: poly(d, [(540, 240), (540, 520), (740, 520)]), depth=12, shade=0.15, shade_colour=PAL['lavender'])   # sail
    shape(L, PINK, lambda d: poly(d, [(528, 230), (620, 260), (528, 290)]), depth=6, shade=0.2)                                  # a little flag
    shape(L, c, lambda d: poly(d, [(250, 540), (774, 540), (690, 690), (334, 690)]), depth=40, shade=0.25)                     # hull, sitting on the bench
    for x in (400, 512, 624): shape(L, mix(c, PAL['ivory'], 0.45), lambda d: ell(d, x, 600, 26, 26), depth=4, shade=0.1)      # portholes (painted dots)
def on(base, thing): 
    def f(): L = layer(); base(L); thing and thing(L); return L
    return f

# ---------- studio and toy things ----------
def pot_L(c):
    def f():
        L = layer(); jar = mix(PAL['ivory'], PAL['lavender'], 0.15)
        shape(L, jar, lambda d: rr(d, 250, 400, 774, 900, 90), depth=50, shade=0.2, shade_colour=PAL['lavender'])                 # the pot
        shape(L, c, lambda d: (ell(d, 512, 400, 262, 70), rr(d, 250, 400, 774, 470, 30), rr(d, 330, 440, 390, 600, 30), rr(d, 600, 440, 660, 560, 30)), depth=20, shade=0.25)   # paint at the top, two drips
        shape(L, c, lambda d: rr(d, 250, 640, 774, 760, 10), depth=10, shade=0.2); return L                                      # a colour band, no words
    return f
def glitter_L():
    L = pot_L(mix(PAL['lavender'], PAL['ivory'], 0.2))()
    for x, y, r in ((420, 300, 60), (600, 260, 80), (520, 380, 40)): shape(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, r)), depth=6, **GOLD)
    shape(L, PAL['golden'], lambda d: rr(d, 300, 320, 724, 410, 40), depth=6, **GOLD); return L                                # sparkles heaped on top, one piece
def frame_L():
    L = layer(); shape(L, PAL['golden'], lambda d: rr(d, 170, 170, 854, 854, 40), depth=40, **GOLD)
    shape(L, mix(PAL['ivory'], PAL['lavender'], 0.1), lambda d: rr(d, 280, 280, 744, 744, 16), depth=14, light=0.2, shade=0.2, shade_colour=PAL['lavender'])   # empty (a plain card, not a hole)
    for x, y in ((170, 170), (854, 170), (170, 854), (854, 854)): shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: ell(d, x, y, 60, 60), depth=10, **GOLD)
    return L
def brush_L(tip=None):
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 380, 90, 644, 560, 120), depth=24, shade=0.25)                               # a chunky handle
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 360, 540, 664, 680, 40), depth=16, shade=0.2)            # ferrule
    shape(L, tip or PINK, lambda d: poly(d, [(360, 670), (664, 670), (650, 830), (512, 940), (374, 830)]), depth=30, shade=0.25, shade_colour=PAL['coral'])   # paint on the tip
    return L
def pencil_L():
    L = layer(); body = PAL['golden']
    shape(L, PINK, lambda d: rr(d, 410, 110, 614, 230, 50), depth=20, shade=0.25)                                               # rubber
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 400, 210, 624, 270, 14), depth=10, shade=0.2)
    shape(L, body, lambda d: rr(d, 410, 260, 614, 700, 20), depth=36, **GOLD)
    for x in (478, 546): shape(L, mix(body, PAL['amber'], 0.3), lambda d: rr(d, x - 8, 270, x + 8, 690, 8), depth=3, shade=0.0)
    shape(L, LIGHT, lambda d: poly(d, [(410, 700), (614, 700), (512, 900)]), depth=20, shade=0.25)                              # wood cone
    shape(L, mix(BLUE, PAL['purple'], 0.2), lambda d: poly(d, [(476, 826), (548, 826), (512, 900)]), depth=6); return rot(L, 35)
def wand_L():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.25), lambda d: rr(d, 470, 420, 554, 940, 42), depth=14, shade=0.2)
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 390, 320)), depth=44, **GOLD)
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.4), lambda d: poly(d, star_pts(512, 400, 120)), depth=8, shade=0.1); return L
def hammer_L():
    L = layer(); shape(L, TIMBER, lambda d: rr(d, 472, 300, 552, 930, 40), depth=16, shade=0.25)
    shape(L, PAL['turquoise'], lambda d: rr(d, 260, 150, 764, 360, 90), depth=40, shade=0.25); return rot(L, -25)
def sandpaper_L():
    L = layer(); shape(L, PAL['peach'], lambda d: rr(d, 170, 560, 854, 720, 30), depth=20, shade=0.2, shade_colour=PAL['coral'])   # the sanding sheet
    for x in range(210, 830, 46):
        for y in (600, 640, 680): shape(L, mix(PAL['peach'], PAL['coral'], 0.35), lambda d: ell(d, x + (y // 40 % 2) * 20, y, 8, 8), depth=1, shade=0.0)
    shape(L, LIGHT, lambda d: rr(d, 200, 330, 824, 590, 60), depth=40, shade=0.25)                                              # the block
    shape(L, TIMBER, lambda d: rr(d, 330, 260, 694, 380, 50), depth=20, shade=0.25); return L                                  # grip
def fluff_L():
    L = layer(); c = PAL['ivory']
    shape(L, c, lambda d: [ell(d, 512 + dx, 512 + dy, r, r * 0.9) for dx, dy, r in ((-210, 60, 170), (-60, -80, 220), (140, -40, 200), (230, 100, 150), (0, 150, 210), (-150, 190, 130))], depth=40, light=0.3, shade=0.3, shade_colour=PAL['lavender'])
    for x, y in ((380, 400), (600, 450), (470, 620)): shape(L, mix(c, PAL['lavender'], 0.35), lambda d: ell(d, x, y, 70, 22), depth=2, shade=0.0)   # soft fibre curls
    return L
def buttons_L():
    L = layer(); shape(L, PAL['ivory'], lambda d: rr(d, 150, 200, 874, 824, 60), depth=30, shade=0.2, shade_colour=PAL['lavender'])   # the card
    for (x, y), c in zip(((340, 380), (684, 380), (340, 650), (684, 650)), (PINK, PAL['turquoise'], PAL['golden'], PAL['lavender'])):
        shape(L, c, lambda d: ell(d, x, y, 120, 120), depth=26, shade=0.25)
        for dx in (-34, 34): shape(L, mix(c, PAL['purple'], 0.3), lambda d: ell(d, x + dx, y, 20, 20), depth=2, shade=0.0)   # painted holes, not cut through
    return L
def ribbon_L():
    L = layer(); c = PINK; k = dict(depth=30, shade=0.25, shade_colour=PAL['coral'])
    shape(L, c, lambda d: (poly(d, [(450, 520), (300, 900), (420, 870), (500, 560)]), poly(d, [(574, 520), (724, 900), (604, 870), (524, 560)])), **k)   # two tails
    shape(L, c, lambda d: (poly(d, [(512, 480), (130, 260), (110, 620)]), poly(d, [(512, 480), (894, 260), (914, 620)])), **k)   # the loops
    shape(L, mix(c, PAL['coral'], 0.3), lambda d: rr(d, 432, 400, 592, 580, 50), depth=24, shade=0.2); return L                # the knot
def sail_L():
    L = layer(); shape(L, LIGHT, lambda d: rr(d, 270, 120, 370, 900, 40), depth=16, shade=0.25)
    shape(L, PAL['ivory'], lambda d: poly(d, [(360, 140), (360, 800), (860, 800)]), depth=30, shade=0.2, shade_colour=PAL['lavender'])
    shape(L, PAL['turquoise'], lambda d: poly(d, [(360, 560), (360, 800), (620, 800)]), depth=12, shade=0.2)                    # a coloured stripe
    shape(L, PINK, lambda d: poly(d, [(352, 120), (480, 160), (352, 200)]), depth=6, shade=0.2); return L

# ---------- scenes ----------
def splash(img, x, y, r, c): shape(img, c, lambda d: [ell(d, x + dx * r, y + dy * r, rr_ * r, rr_ * r * 0.8) for dx, dy, rr_ in ((0, 0, 1), (0.9, 0.3, 0.4), (-0.8, 0.4, 0.35), (0.3, -0.7, 0.3))], depth=2, shade=0.0)
def paint_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.15), lambda d: rr(d, 560, 30, 980, 250, 24), depth=10, light=0.4)                # big window
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: (rr(d, 762, 30, 778, 250, 6), rr(d, 560, 132, 980, 148, 6)), depth=3, shade=0.1); cloud(img, 680, 90, 0.4); cloud(img, 880, 190, 0.3)
    for y in (110, 230): shape(img, mix(PAL['wood'], PAL['ivory'], 0.35), lambda d: rr(d, 40, y, 500, y + 14, 6), depth=4, shade=0.15)
    for i, c in enumerate((PINK, PAL['golden'], BLUE, GREEN, PAL['lavender'], PAL['peach'], PAL['turquoise'], PINK)):
        x = 80 + (i % 4) * 110; y = 110 if i < 4 else 230; shape(img, mix(PAL['ivory'], PAL['lavender'], 0.1), lambda d: rr(d, x - 34, y - 60, x + 34, y, 12), depth=4, shade=0.15)
        shape(img, c, lambda d: rr(d, x - 34, y - 60, x + 34, y - 36, 10), depth=3, shade=0.15)                                    # jars of paint
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['peach'], PAL['ivory'], 0.55)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    for x, c in ((120, mix(PINK, PAL['ivory'], 0.4)), (900, mix(BLUE, PAL['ivory'], 0.45))): splash(img, x, 272, 18, c)          # two tidy splashes at the floor edge
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['lavender'], PAL['ivory'], 0.6)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'paint_bg')
def toyshop_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['peach'], PAL['ivory'], 0.55)), (1, PAL['ivory'])])
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.2), lambda d: ell(d, 830, 150, 110, 110), depth=10, light=0.4)
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: (ell(d, 830, 150, 120, 120), ell(d, 830, 150, 104, 104, fill=0)), depth=6, shade=0.15); cloud(img, 810, 160, 0.4)
    for y in (130, 250): shape(img, mix(PAL['wood'], PAL['ivory'], 0.3), lambda d: rr(d, 40, y, 660, y + 14, 6), depth=4, shade=0.15)
    for x in (100, 330, 560): shape(img, PAL['turquoise'], lambda d: (rr(d, x - 50, 100, x + 50, 130, 10), poly(d, [(x - 4, 50), (x - 4, 98), (x + 40, 98)])), depth=4, shade=0.2)   # little boats
    for x in (210, 440): shape(img, mix(PAL['coral'], PAL['peach'], 0.4), lambda d: (rr(d, x - 50, 92, x + 50, 122, 10), rr(d, x - 26, 72, x + 26, 96, 8)), depth=4, shade=0.2)   # little cars
    for x, c in ((110, PAL['golden']), (250, PAL['lavender']), (400, PINK), (560, PAL['turquoise'])): shape(img, c, lambda d: rr(d, x - 40, 180, x + 40, 250, 12), depth=4, shade=0.2)   # blocks
    m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['wood'], PAL['ivory'], 0.65)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 288, w, 304), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.85))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.6)))
    edge, d = new_mask(w, h); d.rectangle(P(0, 994, w, 1006), fill=255); img.alpha_composite(solid(blur(edge, 3), PAL['ivory'], 0.8))
    B.finish(img, w, h, 'toyshop_bg')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
PAINT = {'paint_flower': on(easel, flower_painting), 'obj_pinkpaint': pot_L(PINK), 'obj_yellowpaint': pot_L(PAL['golden']), 'obj_bluepaint': pot_L(BLUE), 'obj_greenpaint': pot_L(LEAF),
         'obj_glitter': glitter_L, 'obj_frame': frame_L, 'paint_brush': brush_L, 'paint_pencil': pencil_L, 'paint_wand': wand_L}
TOYS = {'toyshop_car': on(bench, car), 'toyshop_boat': on(bench, boat), 'toyshop_brush': lambda: brush_L(PAL['turquoise']), 'toyshop_fluff': fluff_L, 'toyshop_hammer': hammer_L,
        'toyshop_hug': lambda: hug_L(PAL['lavender']), 'toyshop_sandpaper': sandpaper_L, 'obj_buttons': buttons_L, 'obj_ribbon': ribbon_L, 'obj_sail': sail_L}
THINGS = PAINT | TOYS
BUTTONS = ('paint_brush', 'paint_pencil', 'paint_wand', 'toyshop_brush', 'toyshop_fluff', 'toyshop_hammer', 'toyshop_hug', 'toyshop_sandpaper')
NOTE = {'paint_flower': ' (on the shared easel; reference art/handoff/reference_easel.png)', 'toyshop_car': ' (on the shared bench; reference art/handoff/reference_bench.png)', 'toyshop_boat': ' (on the shared bench)',
        'toyshop_brush': ' (the brush with turquoise paint; paint_brush has pink)', 'toyshop_hug': ' (the batch 35 hug with a lavender heart)'}
FILES = {'paint_bg': ('paintStudio', D + ' (big window and shelves of paint jars in the top third, two tidy splashes, plain floor, plain strip)'),
         'toyshop_bg': ('toyWorkshop', D + ' (shelves of finished toys and a round window in the top third, plain floor, plain strip)')}
FILES |= {n: ('paintStudio' if n in PAINT else 'toyWorkshop', D + NOTE.get(n, '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 6; cell = 240; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell + 20, 40 + rows * (cell + 150)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 39 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch39.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 110)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 150); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; refs = {'reference_easel': on(easel, None)(), 'reference_bench': on(bench, None)()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    for n, L in refs.items():
        img = mint_canvas(); img.alpha_composite(L); img.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(os.path.join(B.ROOT, 'art/handoff', n + '.png'), optimize=True); print('wrote reference', n)
    paint_bg(); toyshop_bg(); contact_sheet()
